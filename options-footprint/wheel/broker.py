"""
Alpaca access for the wheel test. Trading goes only to the paper address below; every account is checked
to be a paper account before anything else happens, and the run stops if one isn't.
"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paper import alpaca as AP        # noqa: E402
from paper import extra_data as XD    # noqa: E402
from wheel import rules as R          # noqa: E402

PAPER = "https://paper-api.alpaca.markets"      # the only trading address this project may use
DATA = "https://data.alpaca.markets"


class NotPaper(SystemExit):
    pass


def keys_for(n):
    kid, sec = os.environ.get(f"PAPER{n}_KEY_ID", ""), os.environ.get(f"PAPER{n}_SECRET", "")
    if not (kid and sec):
        raise AP.AlpacaError(f"PAPER{n}_KEY_ID / PAPER{n}_SECRET are not set")
    if not kid.startswith("PK"):
        raise NotPaper(f"Refusing to run: PAPER{n}_KEY_ID is not a paper key")
    return kid, sec


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


class Broker:
    def trade(self, method, path, n, params=None, body=None, tries=4):
        if PAPER != "https://paper-api.alpaca.markets":
            raise NotPaper("Refusing to run: the trading address is not Alpaca's paper address")
        return AP.request(method, PAPER + path, keys_for(n), params, body, tries)

    def data(self, path, params):
        return AP.request("GET", DATA + path, AP.data_keys(), params)

    # ---- accounts
    def account(self, n):
        a = self.trade("GET", "/v2/account", n)
        if not str(a.get("account_number", "")).startswith("PA"):
            raise NotPaper(f"Refusing to run: account {n} is not a paper account")
        return a

    def positions(self, n):
        return {p["symbol"]: f(p["qty"]) for p in self.trade("GET", "/v2/positions", n)}

    def raw_positions(self, n):
        return self.trade("GET", "/v2/positions", n)

    def open_orders(self, n):
        return self.trade("GET", "/v2/orders", n, {"status": "open", "limit": 500})

    def submit(self, n, body):
        return self.trade("POST", "/v2/orders", n, body=body, tries=1)

    def order(self, n, client_id):
        """The order with this client id, or None if it never reached Alpaca."""
        try:
            return self.trade("GET", "/v2/orders:by_client_order_id", n, {"client_order_id": client_id})
        except AP.AlpacaError as e:
            if "HTTP 404" in str(e):
                return None
            raise

    def cancel(self, n, order_id):
        try:
            self.trade("DELETE", f"/v2/orders/{order_id}", n, tries=2)
        except AP.AlpacaError as e:
            if "HTTP 422" not in str(e):      # 422: it already filled or ended
                raise

    def fractionable(self, n, sym):
        a = self.trade("GET", f"/v2/assets/{sym}", n)
        return bool(a.get("fractionable") and a.get("tradable"))

    # ---- the clock
    def clock(self):
        c = self.trade("GET", "/v2/clock", 1)
        return {"open": c["is_open"], "now": dt.datetime.fromisoformat(c["timestamp"][:19] + c["timestamp"][-6:]),
                "next_open": dt.datetime.fromisoformat(c["next_open"]),
                "next_close": dt.datetime.fromisoformat(c["next_close"])}

    def sessions(self, start, end):
        return [dt.date.fromisoformat(d["date"]) for d in
                self.trade("GET", "/v2/calendar", 1, {"start": start.isoformat(), "end": end.isoformat()})]

    # ---- prices
    def spots(self, syms):
        t = self.data("/v2/stocks/trades/latest", {"symbols": ",".join(syms), "feed": "iex"})["trades"]
        return {s: v["p"] for s, v in t.items()}

    def stock_spread(self, sym):
        """Ask minus bid across all exchanges, 15 minutes delayed (the free plan has no live version)."""
        q = self.data("/v2/stocks/quotes/latest", {"symbols": sym, "feed": "delayed_sip"})["quotes"].get(sym) or {}
        bid, ask = f(q.get("bp")), f(q.get("ap"))
        return ask - bid if bid and ask and ask >= bid else None

    def closes(self, syms, years):
        """{symbol: [(date, close)]}, adjusted for splits and dividends, finished sessions only."""
        today = dt.date.today().isoformat()
        bars = AP.daily_bars(syms, days=int(365.25 * years) + 1)
        return {s: [(b["date"], b["close"]) for b in v if b["date"] < today] for s, v in bars.items()}

    def raw_close(self, sym, day):
        """The closing price as it was quoted that day (no dividend adjustment), to compare with a strike."""
        pages = AP.get_pages(f"{DATA}/v2/stocks/bars", AP.data_keys(), {
            "symbols": sym, "timeframe": "1Day", "start": day.isoformat(), "end": day.isoformat(),
            "adjustment": "raw", "feed": "sip"}, "bars")
        return next((b["c"] for p in pages for b in p.get(sym, []) if b["t"][:10] == day.isoformat()), None)

    def chain(self, sym, kind, lo, hi, today, n=1):
        """Quotes and greeks (Alpaca's free 'indicative' feed) joined with open interest."""
        span = {"expiration_date_gte": (today + dt.timedelta(days=lo)).isoformat(),
                "expiration_date_lte": (today + dt.timedelta(days=hi)).isoformat(), "type": kind}
        out = {}
        for page in AP.get_pages(f"{DATA}/v1beta1/options/snapshots/{sym}", AP.data_keys(),
                                 {"feed": "indicative", "limit": 1000, **span}, "snapshots"):
            for occ, v in page.items():
                out.update(self._snap(occ, v, sym))
        token = None
        while True:
            page = self.trade("GET", "/v2/options/contracts", n, {"underlying_symbols": sym, "status": "active",
                                                                  "limit": 1000, "page_token": token, **span})
            for c in page.get("option_contracts") or []:
                if c["symbol"] in out:
                    out[c["symbol"]]["open_interest"] = int(f(c.get("open_interest")) or 0)
            token = page.get("next_page_token")
            if not token:
                return list(out.values())

    def _snap(self, occ, v, name):
        o = R.parse_occ(occ)
        if not o or o["root"] != name:        # adjusted contracts (after splits) have odd roots: leave them out
            return {}
        q, g = v.get("latestQuote") or {}, v.get("greeks") or {}
        return {occ: {"contract": occ, "name": name, "strike": o["strike"], "expiration": o["expiration"],
                      "bid": f(q.get("bp")), "ask": f(q.get("ap")), "delta": f(g.get("delta")),
                      "quote_time": q.get("t"), "open_interest": None}}

    def option_quotes(self, occs):
        if not occs:
            return {}
        d = self.data("/v1beta1/options/snapshots", {"symbols": ",".join(occs), "feed": "indicative"})
        out = {}
        for occ, v in (d.get("snapshots") or {}).items():
            out.update(self._snap(occ, v, R.parse_occ(occ)["root"]))
        return out

    # ---- earnings and dividends
    def earnings(self, sym, today):
        """(next announced report date or None, last report date or None)."""
        rows = XD.earnings_calendar(sym, days_ahead=120, days_back=120)
        rows = [r for r in rows if r["symbol"] == sym and r["date"]]
        nxt, last = None, None
        for r in rows:
            d = dt.date.fromisoformat(r["date"])
            reported = d < today or (d == today and (r["eps_actual"] is not None or r["time"] == "before open"))
            if reported:
                last = max(last or d, d)
            else:
                nxt = min(nxt or d, d)
        return nxt, last

    def dividends(self, syms, start, end):
        """[(symbol, ex-date, dollars per share)] with ex-dates from start to end."""
        out, token = {}, None
        while True:
            d = self.data("/v1/corporate-actions", {
                "symbols": ",".join(syms), "types": "cash_dividend", "start": (start - dt.timedelta(days=7)).isoformat(),
                "end": (end + dt.timedelta(days=90)).isoformat(), "limit": 1000, "page_token": token})
            for x in (d.get("corporate_actions") or {}).get("cash_dividends") or []:
                ex = dt.date.fromisoformat(x["ex_date"])
                if start <= ex <= end:
                    out[x["symbol"], ex] = float(x["rate"])
            token = d.get("next_page_token")
            if not token:
                return [(s, ex, r) for (s, ex), r in sorted(out.items())]
