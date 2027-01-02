"""
The past-crash test: the same wheel code (wheel/run.py, wheel/rules.py, settings.json), run day by day over early
2020 and all of 2022 on real past option quotes. Only the broker is replaced, by HistBroker below; nothing here can
reach a trading account.

  python wheel/crash.py sample   buy two sample days and describe them
  python wheel/crash.py test     buy the days still missing (never more than BUDGET in all), run, write CRASH_TEST.md

Bought data stays in data/cache/crash (not in the public repository); only results are published.
"""
import collections
import copy
import csv
import datetime as dt
import gzip
import json
import math
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paper.extra_data import bs_price      # noqa: E402
from store import CsvStore                 # noqa: E402
from wheel import rules as R               # noqa: E402
from wheel.run import Wheel, num           # noqa: E402

ET, UTC = ZoneInfo("America/New_York"), dt.timezone.utc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "data", "cache", "crash")
BUDGET = 15.00                 # dollars approved by the owner, for all purchases together
START = 96675.0                # account 1's balance when the live test was set up
PERIODS = {
    "early 2020": {"start": dt.date(2020, 1, 2), "end": dt.date(2020, 5, 29), "rate": 0.005,
                   "missing": {"SPCX": "not listed yet", "PLTR": "not listed yet"}},
    "2022": {"start": dt.date(2022, 1, 3), "end": dt.date(2022, 12, 30), "rate": 0.02,
             "missing": {"SPCX": "not listed yet"}}}


# ---------------------------------------------------------------- deltas (the quotes come without them)
def delta_of(price, spot, strike, years, kind, rate):
    """Delta from the middle price: solve for volatility, then Black-Scholes. None if no volatility fits."""
    if not price or years <= 0:
        return None
    lo, hi = 0.01, 5.0
    if not bs_price(spot, strike, years, lo, kind, rate) < price < bs_price(spot, strike, years, hi, kind, rate):
        return None
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if bs_price(spot, strike, years, mid, kind, rate) < price else (lo, mid)
    d1 = (math.log(spot / strike) + (rate + lo * lo / 2) * years) / (lo * math.sqrt(years))
    n = 0.5 * (1 + math.erf(d1 / math.sqrt(2)))
    return n if kind == "call" else n - 1


# ---------------------------------------------------------------- the stand-in broker
class Mem(CsvStore):
    """The CSV store, kept in memory."""
    def __init__(self):
        self._cache = {}

    def _write(self, table):
        pass

    def _all(self, table):
        return self._cache.setdefault(table, [])


class HistBroker:
    """The same calls as wheel/broker.py, answered from the past. `m` holds the market data:
    days [date], spot {day: {sym: price at 10:00}}, raw {sym: {iso day: close}}, adj {sym: [(iso day, close)]},
    divs [(sym, ex-date, rate)], reports {sym: {iso day: pre/post}}, quotes(day) -> {contract: (bid, ask, oi)}."""
    def __init__(self, m, start_cash, rate):
        self.m, self.rate = m, rate
        self.pos, self.cash, self.orders = {n: {} for n in (1, 2, 3)}, {n: start_cash for n in (1, 2, 3)}, {}
        self.last, self.stale, self.unfilled = {}, 0, 0

    def set_day(self, day):
        self.day, self.q = day, self.m["quotes"](day)
        for n, held in self.pos.items():
            for occ in [x for x in held if R.parse_occ(x)]:
                o, qty = R.parse_occ(occ), held[occ]
                if o["expiration"] < day:
                    close = self.m["raw"][o["root"]][o["expiration"].isoformat()]
                    del held[occ]
                    put = o["type"] == "put"
                    if (close < o["strike"]) if put else (close > o["strike"]):      # assigned at expiration
                        shares = (-qty if put else qty) * 100
                        held[o["root"]] = held.get(o["root"], 0) + shares
                        self.cash[n] -= shares * o["strike"]
                        if abs(held[o["root"]]) < 1e-9:
                            del held[o["root"]]
                elif self.fresh(occ):
                    self.last[occ] = self.q[occ]
                else:
                    self.stale += 1

    def fresh(self, occ):
        return occ in self.q and self.q[occ][1] is not None

    # ---- accounts and orders
    def account(self, n):
        v = sum(q * (100 * self.mid(s) if R.parse_occ(s) else self.m["spot"][self.day][s]) for s, q in self.pos[n].items())
        return {"cash": self.cash[n], "equity": self.cash[n] + v, "account_number": "PAST"}

    def mid(self, occ):
        bid, ask, _ = self.q[occ] if self.fresh(occ) else self.last[occ]
        return ((bid or 0) + ask) / 2

    def positions(self, n):
        return dict(self.pos[n])

    def open_orders(self, n):
        return []

    def submit(self, n, body):
        """Options: a sell fills at the bid, a buy at the ask, and only on a quote from this day. Stock: the 10:00 price."""
        sym, buy, px = body["symbol"], body["side"] == "buy", None
        if not R.parse_occ(sym):
            px = self.m["spot"][self.day][sym]
        elif self.fresh(sym):
            px, limit = self.q[sym][1 if buy else 0], float(body["limit_price"])
            if not px or (limit < px - 1e-9 if buy else limit > px + 1e-9):
                px = None
        q = 0 if px is None else float(body["qty"]) if "qty" in body else float(body["notional"]) / px
        self.unfilled += px is None
        self.orders[body["client_order_id"]] = {"id": body["client_order_id"], "status": "filled" if q else "canceled",
                                                "filled_qty": q, "filled_avg_price": px}
        if q:
            sign, held = 1 if buy else -1, self.pos[n]
            held[sym] = held.get(sym, 0) + sign * q
            if abs(held[sym]) < 1e-9:
                del held[sym]
            self.cash[n] -= sign * q * px * (100 if R.parse_occ(sym) else 1)
            if R.parse_occ(sym):
                self.last[sym] = self.q[sym]

    def order(self, n, client_id):
        return self.orders.get(client_id)

    def cancel(self, n, order_id):
        pass

    def fractionable(self, n, sym):
        return True

    # ---- market data: nothing from after this day, except report dates and the exchange calendar
    def sessions(self, a, b):
        return [d for d in self.m["days"] if a <= d <= b]

    def spots(self, syms):
        return {s: self.m["spot"][self.day][s] for s in syms}

    def stock_spread(self, sym):
        return None                # no past stock quotes: the runner then charges 0.05%

    def closes(self, syms, years):
        lo, hi = (self.day - dt.timedelta(days=int(365.25 * years) + 1)).isoformat(), self.day.isoformat()
        return {s: [x for x in self.m["adj"][s] if lo <= x[0] < hi] for s in syms}

    def raw_close(self, sym, day):
        return self.m["raw"][sym].get(day.isoformat()) if day < self.day else None

    def chain(self, name, kind, lo, hi, today, n=1):
        out, spot = [], self.m["spot"][self.day][name]
        for occ, (bid, ask, oi) in self.q.items():
            if not occ.startswith(name):
                continue
            o = R.parse_occ(occ)
            days = (o["expiration"] - today).days
            if o["root"] != name or o["type"] != kind or not lo <= days <= hi:
                continue
            mid = (bid + ask) / 2 if bid and ask and ask >= bid else None
            out.append({"contract": occ, "name": name, "strike": o["strike"], "expiration": o["expiration"], "bid": bid,
                        "ask": ask, "delta": delta_of(mid, spot, o["strike"], days / 365, kind, self.rate),
                        "open_interest": oi})
        return out

    def option_quotes(self, occs):
        out = {}
        for occ in occs:
            row = self.q[occ] if self.fresh(occ) else self.last.get(occ)
            if row:
                o = R.parse_occ(occ)
                out[occ] = {"contract": occ, "name": o["root"], "strike": o["strike"], "expiration": o["expiration"],
                            "bid": row[0], "ask": row[1], "delta": None, "open_interest": row[2]}
        return out

    def earnings(self, sym, today):
        nxt, last = None, None
        for iso, when in sorted(self.m["reports"][sym].items()):
            d = dt.date.fromisoformat(iso)
            if d < today or (d == today and when == "pre"):
                last = d
            else:
                nxt = nxt or d
        return nxt, last

    def dividends(self, syms, a, b):
        return [x for x in self.m["divs"] if x[0] in syms and a <= x[1] <= b]


# ---------------------------------------------------------------- running a period
def settings_for(cfg):
    """The live settings, minus names not listed yet, started at the period's first day."""
    s = copy.deepcopy(R.load_settings())
    s["names"] = {n: v for n, v in s["names"].items() if n not in cfg["missing"]}
    s["start_date"] = cfg["start"].isoformat()
    return s


def run_period(cfg, market, start_cash=START):
    s, db, b = settings_for(cfg), Mem(), HistBroker(market, start_cash, cfg["rate"])
    errors, w = [], None
    for day in [d for d in market["days"] if cfg["start"] <= d <= cfg["end"]]:
        b.set_day(day)
        w = Wheel(db, b, s, day, sleep=lambda x: None)
        w.day()
        errors += [f"{day}: {e}" for e in w.errors]
    return w, b, errors


def summary(label, cfg, w, b, errors):
    eq = collections.defaultdict(list)
    for r in w.db.read("wheel_equity"):
        eq[r["portfolio"]].append((r["day"], num(r["equity"]), num(r["idle"])))
    for v in eq.values():
        v.sort()
    first, end = eq["C"][0][0], eq["C"][-1][0]
    low = min(eq["C"], key=lambda r: r[1])[0]
    missing = ", ".join(f"{n} ({why})" for n, why in cfg["missing"].items())
    L = [f"## {label}", "", f"{first} to {end}, {len(eq['C'])} sessions. Left out: {missing}.", "",
         f"| portfolio | return | biggest drop | worst month | idle cash (average) | on {low}, the S&P fund's low |",
         "|---|---|---|---|---|---|"]
    for p, cfgp in w.s["portfolios"].items():
        m, st = R.metrics(eq[p], num(w.state[f"start_{p}"])), num(w.state[f"start_{p}"])
        what = f"equal dollars of {len(w.s['names'])} names, held" if p == "B" else cfgp["what"]
        L.append(f"| {p}: {what} | {m['return']:+.2%} | {m['max_drop']:.2%} | {m['worst_month']:+.2%} | {m['idle']:.0%} | "
                 f"{dict((d, e) for d, e, _ in eq[p])[low] / st - 1:+.2%} |")
    fills = w.fills["A"]
    opt = [f for f in fills if R.parse_occ(f["symbol"])]
    sold = [f for f in opt if f["kind"] == "trade" and f["qty"] < 0]
    missed = sum(float(f["note"].split()[1]) for f in fills if f["note"].startswith("missed"))
    L += ["", f"A sold {sum(R.parse_occ(f['symbol'])['type'] == 'put' for f in sold)} puts and "
              f"{sum(R.parse_occ(f['symbol'])['type'] == 'call' for f in sold)} calls; "
              f"{sum(f['kind'] == 'assigned' for f in opt)} puts were assigned, {sum(f['kind'] == 'called_away' for f in opt)} "
              f"lots of shares were called away (${missed:,.0f} of upside missed), "
              f"{sum(f['kind'] == 'trade' and f['qty'] > 0 for f in opt)} options were bought back early.", "",
          "| A by stock | profit or loss $ (open positions included) |", "|---|---|"]
    for name in w.s["names"]:
        fs = [f for f in fills if f["underlying"] == name]
        mark = sum(q * (100 * b.mid(x) if R.parse_occ(x) else b.spots([x])[x]) for x, q in R.positions(fs).items())
        L.append(f"| {name} | {sum(f['cash'] for f in fs) + mark:+,.0f} |" if fs else f"| {name} | never traded |")
    why = collections.defaultdict(collections.Counter)
    for d in w.db.read("wheel_decisions"):
        if d["portfolio"] == "A" and d["action"] in ("skip", "hold shares"):
            text = d["why"].split(" (")[0] if d["why"].startswith("no contract") else re.sub(r"^\S+ \(score \S+\): ", "", d["why"])
            detail = re.search(r"checked: ([^;)]*)", d["why"])
            key = "no contract passed every rule" if detail else re.sub(r"\$?[\d,]+\.?\d*%?", "#", text)
            why[d["name"]][key] += 1
    L += ["", "Weeks each name was skipped, and why:", ""]
    L += [f"- {n}: " + "; ".join(f"{k} ({c})" for k, c in v.most_common(4)) for n, v in why.items()]
    L += ["", "<details><summary>Every trade in A</summary>", "", "| day | what | contract or stock | quantity | price |",
          "|---|---|---|---|---|"]
    L += [f"| {f['day']} | {f['kind']} | {f['symbol']} | {f['qty']:+g} | {f['price']:.2f} |" for f in fills]
    L += ["", "</details>", "", f"Data gaps: {b.stale} daily values used an older quote because the contract had none that "
          f"morning; {b.unfilled} orders found no usable quote; {len(w.b.m['no_data'])} sessions had no option data."]
    L += [f"- problem: {e}" for e in errors[:20]]
    return L + [""]


# ---------------------------------------------------------------- past stock prices, from Alpaca (free)
def load_stocks(cfg, names):
    from wheel.broker import DATA, AP, Broker
    syms, b = names + ["SPY"], Broker()
    days = b.sessions(cfg["start"] - dt.timedelta(days=7), cfg["end"] + dt.timedelta(days=60))
    span = [d for d in days if cfg["start"] <= d <= cfg["end"]]

    def bars(frame, adj, start, end):
        out = collections.defaultdict(list)
        for page in AP.get_pages(f"{DATA}/v2/stocks/bars", AP.data_keys(), {
                "symbols": ",".join(syms), "timeframe": frame, "start": start.isoformat(), "end": end.isoformat(),
                "limit": 10000, "adjustment": adj, "feed": "sip"}, "bars"):
            for s, v in page.items():
                out[s] += v
        return out
    after = cfg["end"] + dt.timedelta(days=1)
    raw = bars("1Day", "raw", cfg["start"] - dt.timedelta(days=7), after)
    adj = bars("1Day", "all", cfg["start"] - dt.timedelta(days=1110), after)
    spot = collections.defaultdict(dict)
    for s, v in bars("30Min", "raw", cfg["start"], after).items():
        for x in v:
            t = dt.datetime.fromisoformat(x["t"].replace("Z", "+00:00")).astimezone(ET)
            if (t.hour, t.minute) == (10, 0):
                spot[t.date()][s] = x["o"]
    gaps = [(d, s) for d in span for s in syms if s not in spot[d]]
    if gaps:
        raise SystemExit(f"No 10:00 stock price for {gaps[:5]} ({len(gaps)} in all)")
    with open(os.path.join(ROOT, "wheel", "crash_reports.json")) as f:
        reports = json.load(f)
    return {"days": days, "span": span, "spot": spot, "raw": {s: {x["t"][:10]: x["c"] for x in v} for s, v in raw.items()},
            "adj": {s: [(x["t"][:10], x["c"]) for x in v] for s, v in adj.items()},
            "divs": b.dividends(syms, cfg["start"], cfg["end"]), "reports": reports}


# ---------------------------------------------------------------- past option quotes, from Databento (paid)
def path_of(day):
    return os.path.join(CACHE, f"{day}.csv.gz")


def read_day(day):
    with gzip.open(path_of(day), "rt", newline="") as f:
        return {r[0]: (float(r[1]) if r[1] else None, float(r[2]) if r[2] else None, int(r[3]) if r[3] else None)
                for r in csv.reader(f)}


def retry(fn, tries=5):
    for i in range(tries):
        try:
            return fn()
        except Exception as e:   # noqa: BLE001
            if i == tries - 1 or re.search(r"\b40[0-3]\b|\b422\b", str(e)[:60]):
                raise
            time.sleep(2 ** i)


def query(day, names, schema):
    at = (lambda h, m: dt.datetime.combine(day, dt.time(h, m), ET).astimezone(UTC))
    lo, hi = (at(10, 0), at(10, 1)) if schema == "cbbo-1m" else (day.isoformat(), (day + dt.timedelta(days=1)).isoformat())
    return {"dataset": "OPRA.PILLAR", "schema": schema, "symbols": [f"{n}.OPT" for n in names], "stype_in": "parent",
            "start": lo, "end": hi}


def clean(x):
    return float(x) if x is not None and x == x and 0 <= x < 1e6 else None


def merge(quotes, oi, day):
    """One row per contract expiring within 50 days. quotes: [(symbol, bid, ask)], oi: [(symbol, contracts)]."""
    rows, first = {}, {}
    for sym, n in oi:
        first.setdefault(sym.replace(" ", ""), int(n))       # the first figure of the day, published before the open
    for sym, bid, ask in quotes:
        occ = sym.replace(" ", "")
        o = R.parse_occ(occ)
        if o and 0 <= (o["expiration"] - day).days <= 50:
            rows[occ] = (clean(bid), clean(ask) or None, first.get(occ))
    return rows


def buy_day(cl, day, names):
    import databento as db
    q = retry(lambda: cl.timeseries.get_range(**query(day, names, "cbbo-1m"))).to_df()
    st = retry(lambda: cl.timeseries.get_range(**query(day, names, "statistics"))).to_df()
    info = {"quotes": len(q), "stats": len(st)}
    oi = st[st["stat_type"] == int(db.StatType.OPEN_INTEREST)].sort_index() if len(st) else st
    if len(oi):
        when = oi.index.tz_convert(ET)
        info["oi"] = f"{len(oi)} rows, {when.min():%m-%d %H:%M} to {when.max():%m-%d %H:%M} ET"
        oi = oi[when < dt.datetime.combine(day, dt.time(10, 0), ET)]          # only what was known by 10:00
    rows = merge(zip(q["symbol"], q["bid_px_00"], q["ask_px_00"]) if len(q) else [],
                 zip(oi["symbol"], oi["quantity"]) if len(oi) else [], day)
    os.makedirs(CACHE, exist_ok=True)
    tmp = path_of(day) + ".tmp"
    with gzip.open(tmp, "wt", newline="") as f:
        csv.writer(f).writerows([k, *("" if x is None else x for x in v)] for k, v in sorted(rows.items()))
    os.replace(tmp, path_of(day))
    return info


def spent_so_far():
    p = os.path.join(CACHE, "spent.json")
    return json.load(open(p))["usd"] if os.path.exists(p) else 0.0


def buy(cl, wanted):
    """wanted: [(day, names)]. Prices everything still missing first, and buys only if all of it fits the budget."""
    todo = [(d, n) for d, n in wanted if not os.path.exists(path_of(d))]
    if not todo:
        return 0.0, {}
    with ThreadPoolExecutor(8) as ex:
        costs = list(ex.map(lambda a: retry(lambda: cl.metadata.get_cost(**query(*a))),
                            [(d, n, schema) for d, n in todo for schema in ("cbbo-1m", "statistics")]))
    cost, before = sum(costs), spent_so_far()
    print(f"{len(todo)} sessions to buy: ${cost:.2f}; already spent ${before:.2f}; limit ${BUDGET:.2f}", flush=True)
    if before + cost > BUDGET:
        raise SystemExit(f"Not buying: ${before + cost:.2f} would pass the ${BUDGET:.2f} limit")
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, "spent.json"), "w") as f:      # counted before buying, so a crash can't hide spending
        json.dump({"usd": before + cost}, f)
    with ThreadPoolExecutor(8) as ex:
        info = dict(zip([d for d, _ in todo], ex.map(lambda a: buy_day(cl, *a), todo)))
    return cost, info


def main():
    import databento as db
    cmd = sys.argv[1]
    cl = db.Historical(key=os.environ["DATABENTO_API_KEY"])
    L = [f"# Past-crash test ({dt.datetime.now(UTC):%Y-%m-%d %H:%M} UTC)", ""]
    markets = {k: load_stocks(c, list(settings_for(c)["names"])) for k, c in PERIODS.items()}
    wanted = [(d, list(settings_for(PERIODS[k])["names"])) for k, m in markets.items() for d in m["span"]]
    if cmd == "sample":
        wanted = [w for w in wanted if w[0] in (dt.date(2020, 3, 11), dt.date(2022, 5, 11))]
    cost, info = buy(cl, wanted)
    if cmd == "sample":
        L += [f"Sample of two days, bought for ${cost:.2f}.", ""]
        for d, names in wanted:
            rows, sp = read_day(d), next(m["spot"][d] for m in markets.values() if d in m["spot"])
            L.append(f"- {d}: {info.get(d)}; {len(rows)} contracts kept, {sum(r[2] is not None for r in rows.values())} with open interest")
            b = HistBroker({"quotes": lambda _, r=rows: r, "spot": {d: sp}}, 1, 0.01)
            b.set_day(d)
            for n in names:
                c = b.chain(n, "put", 30, 45, d)
                ok = [x for x in c if x["delta"] is not None and 0.2 <= -x["delta"] <= 0.3]
                L.append(f"  - {n} at {sp[n]}: {len(c)} puts 30-45 days out, {len(ok)} with delta 0.20-0.30" + "".join(
                    f"; {x['contract']} {x['bid']}/{x['ask']} delta {x['delta']:.2f} oi {x['open_interest']}" for x in ok[:2]))
        for k, m in markets.items():
            L.append(f"- {k} dividends: " + ", ".join(f"{s} {d} {r}" for s, d, r in m["divs"]))
    else:
        L += ["The live test's own code and settings, run over past market stress on real past option quotes. "
              f"Each portfolio starts with ${START:,.0f}.", ""]
        for k, m in markets.items():
            days = {d: read_day(d) for d in m["span"]}
            m["no_data"] = [d for d, v in days.items() if not v]
            m["quotes"] = days.__getitem__
            L += summary(k, PERIODS[k], *run_period(PERIODS[k], m))
        L += ["## How to read this", "",
              f"- Option quotes and open interest: Databento, national best bid and ask at 10:00 New York time. Spent in all: ${spent_so_far():.2f}.",
              "- Stock prices and dividends: Alpaca. Deltas are calculated from the middle price, because past quotes come without them.",
              "- Options sell at the bid and are bought at the ask, plus $0.65 a contract. Stock purchases pay an extra 0.05%.",
              "- Report dates are the actual ones, so the earnings filter knew them a little earlier than it could have at the time.",
              "- Assignment happens only at expiration. Early assignment is not simulated. Interest on cash is not counted.",
              "- These names were picked in 2026, knowing they had done well. That flatters B most, and A too.",
              "- The brief's limits allow one contract per name at this balance, so A is partly in cash. Its smaller drops come partly from that."]
    with open(os.path.join(ROOT, "CRASH_TEST.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
