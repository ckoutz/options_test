"""Tests for the wheel: python -m unittest discover -s tests (no network, no database)."""
import copy
import datetime as dt
import os
import random
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import store                       # noqa: E402
from wheel import broker as B      # noqa: E402
from wheel import rules as R       # noqa: E402
from wheel import run as W         # noqa: E402

S = R.load_settings()
TUE = dt.date(2027, 1, 5)
EXP = dt.date(2027, 2, 12)


def occ(name, exp, cp, strike):
    return f"{name}{exp:%y%m%d}{cp}{int(strike * 1000):08d}"


class Mem(store.CsvStore):
    """The CSV store, kept in memory."""
    def __init__(self):
        self._cache = {}

    def _write(self, table):
        pass

    def _all(self, table):
        return self._cache.setdefault(table, [])


class Fake:
    """A pretend Alpaca that fills market orders, and limit orders that reach the quote."""
    def __init__(self):
        self.pos, self.cash, self.orders = {1: {}, 2: {}, 3: {}}, {1: 96000.0, 2: 97000.0, 3: 98000.0}, {}
        self.price = {n: 100.0 for n in S["names"]} | {"XLE": 50.0, "SPY": 600.0}
        self.quotes, self.divs, self.earn, self.fill = {}, [], (None, dt.date(2026, 12, 20)), True
        rng = random.Random(1)
        self.hist = [100.0]
        for _ in range(699):
            self.hist.append(self.hist[-1] * (1 + rng.gauss(0, 0.011)))
        self.expiry_close = {}

    def account(self, n):
        return {"cash": self.cash[n], "equity": self.cash[n], "account_number": "PA1"}

    def positions(self, n):
        return dict(self.pos[n])

    def open_orders(self, n):
        return []

    def submit(self, n, body):
        sym, side = body["symbol"], body["side"]
        px = float(body["limit_price"]) if "limit_price" in body else self.price[sym]
        q = float(body["qty"]) if "qty" in body else float(body["notional"]) / px
        o = {"id": body["client_order_id"], "status": "filled" if self.fill else "new",
             "filled_qty": q if self.fill else 0, "filled_avg_price": px}
        self.orders[o["id"]] = o
        if self.fill:
            sign = 1 if side == "buy" else -1
            self.pos[n][sym] = self.pos[n].get(sym, 0) + sign * q
            if abs(self.pos[n][sym]) < 1e-9:
                del self.pos[n][sym]
            self.cash[n] -= sign * q * px * (100 if R.parse_occ(sym) else 1)

    def order(self, n, cid):
        return self.orders.get(cid)

    def cancel(self, n, oid):
        self.orders[oid]["status"] = "canceled"

    def fractionable(self, n, sym):
        return True

    def sessions(self, a, b):
        return [a + dt.timedelta(days=i) for i in range((b - a).days + 1) if (a + dt.timedelta(days=i)).weekday() < 5]

    def spots(self, syms):
        return {x: self.price[x] for x in syms}

    def stock_spread(self, sym):
        return 0.02

    def closes(self, syms, years):
        days = [dt.date(2025, 1, 1) + dt.timedelta(days=i) for i in range(len(self.hist))]
        return {x: self.expiry_close.get(x) or [(d.isoformat(), c) for d, c in zip(days, self.hist)] for x in syms}

    def raw_close(self, sym, day):
        return dict(self.closes([sym], 1)[sym]).get(day.isoformat())

    def chain(self, name, kind, lo, hi, today, n=1):
        return [dict(q) for q in self.quotes.values() if q["name"] == name
                and R.parse_occ(q["contract"])["type"] == kind]

    def option_quotes(self, occs):
        return {o: dict(self.quotes[o]) for o in occs if o in self.quotes}

    def earnings(self, sym, today):
        return self.earn

    def dividends(self, syms, a, b):
        return [d for d in self.divs if d[0] in syms and a <= d[1] <= b]

    def quote(self, name, cp, strike, bid, ask, delta=0.25, exp=EXP, oi=500):
        o = occ(name, exp, cp, strike)
        self.quotes[o] = {"contract": o, "name": name, "strike": strike, "expiration": exp, "bid": bid, "ask": ask,
                          "delta": -delta if cp == "P" else delta, "open_interest": oi}
        return o


def contract(**k):
    return {"contract": "X", "name": "KO", "strike": 90.0, "expiration": EXP, "bid": 1.0, "ask": 1.05,
            "delta": -0.25, "open_interest": 500, **k}


class Earnings(unittest.TestCase):
    def test_announced_date(self):
        last = dt.date(2026, 11, 1)
        self.assertIsNotNone(R.earnings_block(EXP, TUE, dt.date(2027, 2, 9), last))
        self.assertIsNotNone(R.earnings_block(EXP, TUE, EXP, last))
        self.assertIsNone(R.earnings_block(EXP, TUE, dt.date(2027, 2, 24), last))

    def test_not_announced(self):
        self.assertIsNotNone(R.earnings_block(EXP, TUE, None, dt.date(2026, 11, 1)))   # due about late January
        self.assertIsNone(R.earnings_block(EXP, TUE, None, dt.date(2026, 12, 20)))
        self.assertEqual(R.earnings_block(EXP, TUE, None, None), "earnings date unknown")

    def test_funds_have_none(self):
        self.assertIsNone(R.put_reject(S, contract(), TUE, None))


class EntryRules(unittest.TestCase):
    def test_each_rule(self):
        free = (None, dt.date(2026, 12, 20))
        self.assertIsNone(R.put_reject(S, contract(), TUE, free))
        for bad in ({"expiration": TUE + dt.timedelta(days=29)}, {"expiration": TUE + dt.timedelta(days=46)},
                    {"delta": -0.19}, {"delta": -0.31}, {"delta": None}, {"bid": 1.0, "ask": 1.12}, {"bid": 0.0},
                    {"open_interest": 99}, {"open_interest": None}):
            self.assertIsNotNone(R.put_reject(S, contract(**bad), TUE, free), bad)


class Limits(unittest.TestCase):
    def k(self, name, strike, eq=100000, free=1e9, held=0):
        return R.max_contracts(S, name, strike, eq, free, held)[0]

    def test_20_and_35_percent(self):
        self.assertEqual(self.k("PLTR", 200), 1)
        self.assertEqual(self.k("PLTR", 201), 0)
        self.assertEqual(self.k("AAPL", 350), 1)
        self.assertEqual(self.k("AAPL", 351), 0)
        self.assertEqual(self.k("KO", 150, held=6000), 0)      # shares and set-aside cash both count

    def test_cash_and_table(self):
        self.assertEqual(self.k("KO", 90, free=8999), 0)
        self.assertEqual(self.k("BAC", 45), 1)                 # one per name below $200,000
        self.assertEqual(self.k("BAC", 45, eq=200000), 4)
        self.assertEqual(self.k("KO", 90, eq=200000), 2)
        self.assertEqual(self.k("XLE", 50, eq=200000), 3)      # as many as fit in $18,000


class Score(unittest.TestCase):
    def test_by_hand(self):
        # 40 windows of one session: 38 flat, one +20%, one -20%. The average move is zero.
        closes, c = [100.0], 100.0
        for r in [0] * 19 + [0.2] + [0] * 19 + [-0.2]:
            c *= 1 + r
            closes.append(c)
        out = R.score_put(S, 100.0, 95.0, 2.0, closes, 1, False)
        fee = 0.0065
        self.assertEqual(out["windows"], 40)
        self.assertAlmostEqual(out["avg_profit"], 2 - fee - 15 / 40)              # one window ends 15 below the strike
        self.assertAlmostEqual(out["bad_case"], -((2 - fee - 15) + (2 - fee)) / 2)  # worst 5% = two results
        self.assertAlmostEqual(out["score"], out["avg_profit"] / out["bad_case"])
        short = R.score_put(S, 100.0, 95.0, 2.0, closes, 1, True)
        self.assertAlmostEqual(short["bad_case"], 1.5 * out["bad_case"])
        self.assertAlmostEqual(out["stress"]["20%"], 2 - fee - 19)
        self.assertAlmostEqual(out["stress"]["40%"], 2 - fee - 38)

    def test_average_move_removed(self):
        closes = [100 * 1.01 ** i for i in range(60)]          # a steady winner: no risk once the trend is removed
        self.assertTrue(all(abs(m) < 1e-9 for m in R.past_moves(closes, 5)))

    def test_losing_trade_dropped(self):
        closes = [100 if i % 2 else 60 for i in range(100)]
        out = R.score_put(S, 100.0, 95.0, 0.1, closes, 1, False)
        self.assertIsNone(out["score"])
        self.assertIn("zero or less", out["why"])

    def test_ranking_and_tie(self):
        a = contract(contract="A", score=0.1, expiration=TUE + dt.timedelta(days=44))
        b = contract(contract="B", score=0.1, expiration=TUE + dt.timedelta(days=36))
        c = contract(contract="C", score=0.2, name="BAC")
        self.assertEqual([x["contract"] for x in R.rank_puts(S, [a, b, c], TUE)], ["C", "B"])


class Calls(unittest.TestCase):
    def test_strike_and_rate(self):
        near = contract(contract="near", strike=100, bid=1.0, delta=0.25, expiration=TUE + dt.timedelta(days=31))
        far = contract(contract="far", strike=100, bid=1.2, delta=0.25, expiration=TUE + dt.timedelta(days=45))
        low = contract(contract="low", strike=95, bid=9.0, delta=0.25)
        self.assertEqual(R.pick_call(S, [near, far, low], TUE, 97)[0]["contract"], "near")
        self.assertIsNone(R.pick_call(S, [low], TUE, 97)[0])


class PaperOnly(unittest.TestCase):
    def test_keys_account_and_address(self):
        with mock.patch.dict(os.environ, {"PAPER1_KEY_ID": "AKLIVE", "PAPER1_SECRET": "x"}):
            self.assertRaises(SystemExit, B.keys_for, 1)
        with mock.patch.dict(os.environ, {"PAPER1_KEY_ID": "PKTEST", "PAPER1_SECRET": "x"}):
            with mock.patch.object(B.AP, "request", return_value={"account_number": "123456789"}):
                self.assertRaises(SystemExit, B.Broker().account, 1)
            with mock.patch.object(B.AP, "request", return_value={"account_number": "PA3ABC"}):
                self.assertEqual(B.Broker().account(1)["account_number"], "PA3ABC")
            with mock.patch.object(B, "PAPER", "https://api.alpaca.markets"), mock.patch.object(B.AP, "request") as r:
                self.assertRaises(SystemExit, B.Broker().account, 1)
                r.assert_not_called()

    def test_no_live_address_in_the_code(self):
        for name in ("rules.py", "broker.py", "run.py"):
            with open(os.path.join(R.HERE, name)) as f:
                self.assertNotIn("//api.alpaca.markets", f.read())


class WholeDays(unittest.TestCase):
    def setUp(self):
        self.s = copy.deepcopy(S)
        self.s["start_date"] = TUE.isoformat()
        self.b, self.db = Fake(), Mem()

    def run_day(self, day, ok=True):
        w = W.Wheel(self.db, self.b, self.s, day, sleep=lambda _: None)
        self.assertEqual(w.day(), ok, w.errors)
        return w

    def test_first_day(self):
        put = self.b.quote("KO", "P", 90, 1.0, 1.05)
        w = self.run_day(TUE)
        self.assertEqual(self.b.pos[1], {put: -1})
        self.assertEqual(set(self.b.pos[2]), set(S["names"]))
        self.assertEqual(set(self.b.pos[3]), {"SPY"})
        self.assertAlmostEqual(w.cash("A"), 96000 + 100 - 0.65)
        self.assertLess(w.value("C")[0], 98000)                # the worse fill costs something
        self.run_day(TUE)                                      # running twice changes nothing
        self.assertEqual(self.b.pos[1], {put: -1})
        self.assertEqual(len(self.b.orders), 1 + 8 + 1)

    def test_not_before_start_or_with_old_positions(self):
        self.run_day(dt.date(2027, 1, 4))
        self.assertFalse(self.b.orders)
        self.b.pos[2] = {"BB": 365}
        self.run_day(TUE, ok=False)
        self.assertFalse(self.b.orders)

    def test_half_profit_close(self):
        put = self.b.quote("KO", "P", 90, 1.0, 1.05)
        self.run_day(TUE)
        self.b.quote("KO", "P", 90, 0.48, 0.51)
        self.run_day(TUE + dt.timedelta(days=1))
        self.assertIn(put, self.b.pos[1])
        self.b.quote("KO", "P", 90, 0.45, 0.50)
        w = self.run_day(TUE + dt.timedelta(days=2))
        self.assertEqual(self.b.pos[1], {})
        self.assertAlmostEqual(w.cash("A"), 96000 + 100 - 50 - 1.30)

    def test_assignment_then_call_then_called_away(self):
        put = self.b.quote("KO", "P", 90, 1.0, 1.05)
        self.run_day(TUE)
        del self.b.pos[1][put]                                  # expired in the money on Friday
        self.b.pos[1]["KO"] = 100
        self.b.price["KO"] = 85.0
        self.b.expiry_close["KO"] = [(EXP.isoformat(), 85.0)]
        day, self.b.quotes = EXP + dt.timedelta(days=4), {}
        exp2 = day + dt.timedelta(days=38)
        self.b.quote("KO", "P", 80, 1.0, 1.05, exp=exp2)        # must not be sold while shares are held
        self.b.quote("KO", "C", 88, 2.0, 2.1, exp=exp2)         # below cost (90 - 0.9935): not allowed
        call = self.b.quote("KO", "C", 90, 0.8, 0.85, exp=exp2)
        w = self.run_day(day)
        self.assertEqual(self.b.pos[1], {"KO": 100, call: -1})
        self.assertAlmostEqual(w.cash("A"), 96000 + 99.35 - 9000 + 79.35)
        self.assertAlmostEqual(R.adjusted_basis(w.fills["A"], "KO"), 90 - 0.9935 - 0.7935)
        self.assertAlmostEqual(w.value("A")[0], w.cash("A") + 8500 - 82.5)   # the paper loss counts
        self.b.pos[1] = {}
        self.b.price["KO"] = 95.0
        self.b.expiry_close["KO"] = [(exp2.isoformat(), 95.0)]
        self.b.quotes = {}
        w = self.run_day(exp2 + dt.timedelta(days=3))
        self.assertAlmostEqual(w.cash("A"), 96000 + 99.35 + 79.35)
        self.assertTrue(any(f["note"] == "missed 500.00" for f in w.fills["A"]))

    def test_worthless_expiry_and_missing_assignment(self):
        put = self.b.quote("KO", "P", 90, 1.0, 1.05)
        self.run_day(TUE)
        del self.b.pos[1][put]
        self.b.expiry_close["KO"] = [(EXP.isoformat(), 85.0)]
        w = self.run_day(EXP + dt.timedelta(days=3), ok=False)  # in the money, yet no shares arrived
        self.assertIn("did not assign", w.errors[0])
        self.b.expiry_close["KO"] = [(EXP.isoformat(), 95.0)]
        w = self.run_day(EXP + dt.timedelta(days=3))
        self.assertEqual(w.pos("A"), {})

    def test_dividends(self):
        self.run_day(TUE)
        self.b.divs = [("SPY", TUE, 9.0), ("SPY", TUE + dt.timedelta(days=1), 2.0)]
        w = self.run_day(TUE + dt.timedelta(days=1))
        got = [f for f in w.fills["C"] if f["kind"] == "dividend"]
        self.assertEqual(len(got), 1)                           # none for an ex-date on the purchase day
        self.assertAlmostEqual(got[0]["cash"], 2.0 * w.pos("C")["SPY"])

    def test_changed_settings_stop_trading(self):
        self.run_day(TUE)
        self.s["max_delta"] = 0.4
        self.b.quote("KO", "P", 90, 1.0, 1.05)
        self.run_day(TUE + dt.timedelta(days=7), ok=False)
        self.assertEqual(self.b.pos[1], {})

    def test_unfilled_order_is_cancelled_and_logged(self):
        self.run_day(TUE)
        self.b.quote("KO", "P", 90, 1.0, 1.05)
        self.b.fill = False
        w = self.run_day(TUE + dt.timedelta(days=7))
        self.assertEqual(w.pos("A"), {})
        self.assertTrue(all(o["status"] in ("filled", "canceled") for o in self.b.orders.values()))
        self.assertTrue(any("not filled" in d["why"] for d in self.db.read("wheel_decisions")))

    def test_crash_after_sending_is_recovered(self):
        put = self.b.quote("KO", "P", 90, 1.0, 1.05)
        with mock.patch.object(W.Wheel, "finish", side_effect=RuntimeError("crash")):
            self.run_day(TUE, ok=False)
        w = self.run_day(TUE)
        self.assertEqual(w.pos("A"), {put: -1})
        self.assertEqual(self.b.pos[1], {put: -1})
        self.assertEqual(len(w.pos("B")), 8)

    def test_cash_runs_out_in_score_order(self):
        for n, k in (("PLTR", 190), ("NVDA", 180), ("SPCX", 185), ("CSCO", 188), ("AAPL", 330)):
            self.b.price[n] = k + 10.0
            self.b.quote(n, "P", k, k * 0.025, k * 0.0255)
        w = self.run_day(TUE)
        self.assertLessEqual(sum(R.collateral(w.pos("A")).values()), 96000)
        self.assertTrue(any("is free" in d["why"] for d in self.db.read("wheel_decisions")))

    def test_report_dates_are_remembered(self):
        self.b.earn = (dt.date(2027, 1, 8), None)
        self.run_day(TUE)
        self.b.earn = (None, None)                              # Finnhub forgets the date once it has passed
        for days in (7, 14):
            w = self.run_day(TUE + dt.timedelta(days=days))
            self.assertEqual(w.reports("KO", True), (None, dt.date(2027, 1, 8)))

    def test_report(self):
        self.b.quote("KO", "P", 90, 1.0, 1.05)
        w = self.run_day(TUE)
        import tempfile
        with tempfile.NamedTemporaryFile("r") as f:
            W.report(w, f.name)
            text = f.read()
        self.assertIn("| A: options wheel | 96,000.00 |", text)
        self.assertIn("MISSED", text)        # this test calls day() directly, so no run is recorded


if __name__ == "__main__":
    unittest.main()
