"""
The wheel's rules, as plain functions: no network, no database, no model. Every number comes from
settings.json. wheel/run.py feeds these live data; tests/test_wheel.py feeds them made-up data.
"""
import datetime as dt
import hashlib
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
OCC = re.compile(r"^([A-Z.]{1,6})(\d{6})([CP])(\d{8})$")


def load_settings(path=None):
    with open(path or os.path.join(HERE, "settings.json")) as f:
        return json.load(f)


def settings_hash(s):
    return hashlib.sha256(json.dumps(s, sort_keys=True).encode()).hexdigest()[:16]


def parse_occ(sym):
    m = OCC.match(sym)
    if not m:
        return None
    root, ymd, cp, strike = m.groups()
    return {"root": root, "expiration": dt.date(2000 + int(ymd[:2]), int(ymd[2:4]), int(ymd[4:])),
            "type": "call" if cp == "C" else "put", "strike": int(strike) / 1000}


def spread_pct(bid, ask):
    if not bid or not ask or bid <= 0 or ask < bid:
        return None
    return 100 * (ask - bid) / ((ask + bid) / 2)


# ---------------------------------------------------------------- earnings
def earnings_block(expiration, today, upcoming, last_report):
    """Why a put expiring on `expiration` must be skipped, or None. `upcoming` is the next announced
    report date; if there is none, the next report is estimated as 91 days after the last one (a week
    early, to be safe). With neither, the date is unknown and the trade is skipped."""
    if upcoming:
        return f"earnings {upcoming} fall before expiration" if today <= upcoming <= expiration else None
    if last_report:
        guess = last_report + dt.timedelta(days=84)
        return f"next earnings not announced; estimated from {guess}, before expiration" if guess <= expiration else None
    return "earnings date unknown"


# ---------------------------------------------------------------- limits
def max_contracts(s, name, strike, equity, free_cash, name_exposure=0.0):
    """(contracts allowed, reason when zero). Exposure counts shares held plus cash set aside."""
    n, need = s["names"][name], strike * 100
    room = n["limit"] * equity - name_exposure
    if need > room + 1e-6:
        return 0, f"${need:,.0f} is over the {n['limit']:.0%} limit (${max(room, 0):,.0f} of room)"
    if need > free_cash + 1e-6:
        return 0, f"needs ${need:,.0f} of cash, ${max(free_cash, 0):,.0f} is free"
    if equity < s["full_table_equity"]:
        cap = s["contracts_below_full_table"]
    elif n["contracts_at_200k"] is not None:
        cap = n["contracts_at_200k"]
    else:
        cap = int(n["max_cash_at_200k"] // need)
    k = min(cap, int((room + 1e-6) // need), int((free_cash + 1e-6) // need))
    return (k, "") if k > 0 else (0, "the contracts table allows none at this strike")


# ---------------------------------------------------------------- the put score
def past_moves(closes, sessions):
    """Every past move over `sessions` sessions, with the average move taken out."""
    r = [closes[i + sessions] / closes[i] - 1 for i in range(len(closes) - sessions)]
    if not r:
        return []
    mean = sum(r) / len(r)
    return [x - mean for x in r]


def score_put(s, spot, strike, bid, closes, sessions, short_history):
    """Average profit, bad-case loss and score, per share. 'score' is None when the contract is unusable."""
    moves, fee = past_moves(closes, sessions), s["fee_per_contract"] / 100
    out = {"windows": len(moves), "sessions": sessions, "short_history": short_history, "score": None, "why": ""}
    out["stress"] = {f"{f:.0%}": bid - fee - f * strike for f in s["stress_falls"]}
    if len(moves) * s["worst_fraction"] < 1:
        out["why"] = f"only {len(moves)} past windows: too few to measure the worst {s['worst_fraction']:.0%}"
        return out
    pl = sorted(bid - fee - max(0.0, strike - max(0.0, spot * (1 + m))) for m in moves)
    k = math.ceil(len(pl) * s["worst_fraction"] - 1e-9)
    avg, bad = sum(pl) / len(pl), -sum(pl[:k]) / k
    bad *= s["short_history_multiplier"] if short_history else 1
    out.update(avg_profit=avg, bad_case=bad)
    if avg <= 0:
        out["why"] = "average profit is zero or less"
    elif bad <= 0:
        out["why"] = "no loss in the worst past windows: history can't measure the risk"
    else:
        out["score"] = avg / bad
    return out


def put_reject(s, c, today, earnings):
    """Why a put fails the entry rules, or None. `earnings` is (upcoming, last report), or None for a fund."""
    days = (c["expiration"] - today).days
    if not s["min_days"] <= days <= s["max_days"]:
        return f"{days} days to expiration"
    if c.get("delta") is None:
        return "no delta quoted"
    if not s["min_delta"] <= abs(c["delta"]) <= s["max_delta"]:
        return f"delta {abs(c['delta']):.2f}"
    sp = spread_pct(c.get("bid"), c.get("ask"))
    if sp is None:
        return "no usable quote"
    if sp > s["max_spread_pct_of_mid"]:
        return f"spread {sp:.1f}% of the middle price"
    if (c.get("open_interest") or 0) < s["min_open_interest"]:
        return f"open interest {c.get('open_interest') or 0}"
    if earnings is not None:
        return earnings_block(c["expiration"], today, *earnings)
    return None


def rank_puts(s, scored, today):
    """The best contract per name, best score first. Ties go to the expiration closest to 35 days."""
    def key(c):
        return (-round(c["score"], 6), abs((c["expiration"] - today).days - s["tie_days"]), c["contract"])
    best = {}
    for c in sorted((c for c in scored if c.get("score") is not None), key=key):
        best.setdefault(c["name"], c)
    return sorted(best.values(), key=key)


# ---------------------------------------------------------------- calls and early closes
def pick_call(s, chain, today, basis):
    """The covered call paying the most per day at the bid, struck at or above `basis`; or (None, why)."""
    ok = [c for c in chain if s["min_days"] <= (c["expiration"] - today).days <= s["max_days"]
          and c.get("delta") is not None and s["min_delta"] <= abs(c["delta"]) <= s["max_delta"]
          and (c.get("bid") or 0) > 0 and c["strike"] >= basis - 1e-9]
    if not ok:
        return None, f"no call at or above the ${basis:.2f} cost with the right days and delta: holding the shares"
    return max(ok, key=lambda c: c["bid"] / (c["expiration"] - today).days), ""


def should_close(s, sold_at, ask):
    return bool(ask) and ask <= sold_at * (1 - s["close_at_profit_fraction"]) + 1e-9


# ---------------------------------------------------------------- the ledger (worse fills)
def worse_price(side, paper_price, bid, ask):
    """Sells at the bid, buys at the ask, and never better than the paper fill."""
    return min(paper_price, bid or paper_price) if side == "sell" else max(paper_price, ask or paper_price)


def positions(fills):
    out = {}
    for f in fills:
        if f["kind"] != "dividend":
            out[f["symbol"]] = out.get(f["symbol"], 0.0) + f["qty"]
    return {k: v for k, v in out.items() if abs(v) > 1e-9}


def cash(start, fills):
    return start + sum(f["cash"] for f in fills)


def collateral(pos):
    """Cash set aside for every short put."""
    total = {}
    for sym, q in pos.items():
        o = parse_occ(sym)
        if o and o["type"] == "put" and q < 0:
            total[o["root"]] = total.get(o["root"], 0.0) + o["strike"] * 100 * -q
    return total


def cycle_fills(fills, name):
    """This name's fills since it was last flat."""
    cur, held = [], {}
    for f in fills:
        if f["underlying"] != name:
            continue
        if not held:
            cur = []
        cur.append(f)
        if f["kind"] != "dividend":
            held[f["symbol"]] = held.get(f["symbol"], 0.0) + f["qty"]
            held = {k: v for k, v in held.items() if abs(v) > 1e-9}
    return cur if held else []


def adjusted_basis(fills, name):
    """Cost per share of assigned shares, lowered by the net option premiums of this cycle."""
    cyc = cycle_fills(fills, name)
    buys = [f for f in cyc if f["symbol"] == name and f["qty"] > 0 and f["kind"] != "dividend"]
    shares = sum(f["qty"] for f in buys)
    if not shares:
        return None
    return (-sum(f["cash"] for f in buys) - sum(f["cash"] for f in cyc if f["symbol"] != name)) / shares


def settle(sym, qty, name, ledger_shares, broker_shares, close, today):
    """What happened to a short option (qty < 0) that the broker no longer shows: fills to record, or an
    error. Worked out from the share count, so it needs no assumption about how Alpaca labels the event."""
    o, n = parse_occ(sym), -qty
    gone = {"symbol": sym, "underlying": name, "qty": n, "price": 0.0, "cash": 0.0}
    step = 100 * n if o["type"] == "put" else -100 * n
    if abs(broker_shares - ledger_shares - step) < 1e-6:
        kind = "assigned" if o["type"] == "put" else "called_away"
        # Shares first: the name is never flat in between, so the premium stays in this cycle's cost.
        return [{"symbol": name, "underlying": name, "qty": step, "price": o["strike"],
                 "cash": -step * o["strike"], "kind": kind}, dict(gone, kind=kind)], None
    if abs(broker_shares - ledger_shares) > 1e-6:
        return [], f"{sym}: the broker holds {broker_shares:g} shares, the ledger {ledger_shares:g}"
    if o["expiration"] >= today:
        return [], f"{sym} disappeared before expiration with no assignment"
    if close is None:
        return [], f"{sym} expired but there is no closing price to check it against"
    if (close < o["strike"]) if o["type"] == "put" else (close > o["strike"]):
        return [], f"{sym} finished in the money (close {close}) but the paper account did not assign it"
    return [dict(gone, kind="expired")], None


# ---------------------------------------------------------------- scoring the portfolios
def metrics(rows, start_equity):
    """rows: [(date, equity, idle fraction)] in date order."""
    if not rows:
        return None
    peak, dd = start_equity, 0.0
    for _, e, _ in rows:
        peak = max(peak, e)
        dd = min(dd, e / peak - 1)
    months, prev = {}, start_equity
    for d, e, _ in rows:
        months[str(d)[:7]] = e
    worst = None
    for m in sorted(months):
        r = months[m] / prev - 1
        worst = r if worst is None else min(worst, r)
        prev = months[m]
    return {"return": rows[-1][1] / start_equity - 1, "max_drop": dd, "worst_month": worst,
            "idle": sum(i for _, _, i in rows) / len(rows)}
