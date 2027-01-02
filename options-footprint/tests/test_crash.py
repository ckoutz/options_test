"""Tests for the past-crash test: the real wheel code over a made-up crash (no network, nothing bought)."""
import datetime as dt
import os
import random
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paper.extra_data import bs_price   # noqa: E402
from wheel import crash as C            # noqa: E402
from wheel import rules as R            # noqa: E402

NAMES = ["AAPL", "NVDA", "CSCO", "KO", "BAC", "XLE"]
CFG = {"start": dt.date(2020, 1, 2), "end": dt.date(2020, 4, 30), "rate": 0.01, "missing": {"SPCX": "x", "PLTR": "x"}}


def market():
    """Flat until mid-February, then a 35% fall over four weeks, then flat. KO is the only name with options."""
    rng, px, hist = random.Random(3), 50.0, []
    d = dt.date(2017, 1, 2)
    while d < dt.date(2020, 7, 1):
        if d.weekday() < 5:
            px *= 1 + rng.gauss(0.0002, 0.012) + (-0.021 if dt.date(2020, 2, 14) < d < dt.date(2020, 3, 14) else 0)
            hist.append((d, px))
        d += dt.timedelta(days=1)
    spot = {d: {n: p for n in NAMES + ["SPY"]} for d, p in hist}

    def quotes(day):
        out, s = {}, spot[day]["KO"]
        for exp in [day + dt.timedelta(days=i) for i in range(0, 50) if (day + dt.timedelta(days=i)).weekday() == 4]:
            for k in range(20, 80):
                for cp, kind in (("P", "put"), ("C", "call")):
                    v = bs_price(s, k, max((exp - day).days, 0.5) / 365, 0.45, kind, 0.01)
                    out[f"KO{exp:%y%m%d}{cp}{k * 1000:08d}"] = (round(v * 0.98, 2), round(v * 1.02 + 0.005, 2), 500)
        return out
    return {"days": [d for d, _ in hist if d >= dt.date(2019, 12, 20)], "spot": spot, "no_data": [],
            "raw": {n: {d.isoformat(): p for d, p in hist} for n in NAMES + ["SPY"]},
            "adj": {n: [(d.isoformat(), p) for d, p in hist] for n in NAMES + ["SPY"]},
            "divs": [("KO", dt.date(2020, 3, 13), 0.41)], "reports": {n: {"2019-12-20": "pre", "2020-07-20": "pre"} for n in NAMES},
            "quotes": quotes}


class Crash(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w, cls.b, cls.errors = C.run_period(CFG, market())

    def test_runs_clean_and_books_match(self):
        self.assertEqual(self.errors, [])
        for p, n in (("A", 1), ("B", 2), ("C", 3)):
            mine, his = self.w.pos(p), self.b.positions(n)
            self.assertEqual(set(mine), set(his))

    def test_put_assigned_in_the_fall(self):
        kinds = [f["kind"] for f in self.w.fills["A"]]
        self.assertIn("assigned", kinds)
        self.assertGreaterEqual(self.w.pos("A").get("KO", 0), 0)
        self.assertTrue(all(abs(f["qty"]) == 1 for f in self.w.fills["A"] if R.parse_occ(f["symbol"])))

    def test_losses_count_before_they_are_realized(self):
        L = "\n".join(C.summary("made up", CFG, self.w, self.b, self.errors))
        row = next(x for x in L.splitlines() if x.startswith("| C:"))
        self.assertLess(float(row.split("|")[3].strip(" %")), -25)
        self.assertIn("puts were assigned", L)

    def test_no_look_ahead(self):
        b = C.HistBroker(market(), 1000, 0.01)
        day = dt.date(2020, 2, 3)
        b.set_day(day)
        self.assertLess(b.closes(["KO"], 3)["KO"][-1][0], day.isoformat())
        self.assertIsNone(b.raw_close("KO", day))


class Pieces(unittest.TestCase):
    def test_delta(self):
        for kind in ("put", "call"):
            p = [bs_price(s, 95, 0.1, 0.3, kind, 0.02) for s in (99.99, 100, 100.01)]
            self.assertAlmostEqual(C.delta_of(p[1], 100, 95, 0.1, kind, 0.02), (p[2] - p[0]) / 0.02, places=3)
        self.assertIsNone(C.delta_of(0.0, 100, 95, 0.1, "put", 0.02))

    def test_merge(self):
        day, nan = dt.date(2020, 3, 11), float("nan")
        rows = C.merge([("KO    200417P00045000", 1.0, 1.1), ("KO    200417P00040000", nan, nan), ("KO    210115P00040000", 1, 2)],
                       [("KO    200417P00045000", 700), ("KO    200417P00045000", 900)], day)
        self.assertEqual(rows, {"KO200417P00045000": (1.0, 1.1, 700), "KO200417P00040000": (None, None, None)})

    def test_old_quotes_never_fill(self):
        m = market()
        b = C.HistBroker(m, 1e5, 0.01)
        b.set_day(dt.date(2020, 1, 7))
        occ = "KO200214P00045000"
        b.last[occ], b.q = b.q[occ], {}
        b.submit(1, {"symbol": occ, "side": "sell", "qty": "1", "limit_price": "0.01", "client_order_id": "x"})
        self.assertEqual(b.order(1, "x")["status"], "canceled")
        self.assertEqual(b.positions(1), {})

    def test_never_spends_past_the_limit(self):
        cl = mock.Mock()
        cl.metadata.get_cost.return_value = 8.0
        with tempfile.TemporaryDirectory() as d, mock.patch.object(C, "CACHE", d):
            with self.assertRaises(SystemExit):
                C.buy(cl, [(dt.date(2020, 3, 11), ["KO"])])
            cl.timeseries.get_range.assert_not_called()
            self.assertEqual(C.spent_so_far(), 0)


if __name__ == "__main__":
    unittest.main()
