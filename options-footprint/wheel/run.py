"""
The wheel test: three paper portfolios run by fixed rules (wheel/rules.py, wheel/settings.json).

  day       the daily run: waits for the market, records assignments and dividends, closes options that have
            earned half their premium, looks for new trades once a week, values all three portfolios
  preview   everything the weekly look for puts would do today, with no orders and nothing saved
  report    rewrite WHEEL.md
  watchdog  fail if the last finished session has no successful run
  old-bots  save the old bots' history to data/old_bots/ and list what would be closed (sends no orders)
  close-old close what the approved list names (market hours only)

Each portfolio has its own ledger in the database, built from worse fills (sells at the bid, buys at the
ask, $0.65 a contract). Results come from that ledger, not from Alpaca's balance, so gaps in Alpaca's paper
simulation (dividends, fees, generous fills) can't leak into them.
"""
import argparse
import csv
import datetime as dt
import os
import re
import sys
import time
import uuid
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from wheel import rules as R   # noqa: E402

ET = ZoneInfo("America/New_York")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FINAL = {"filled", "canceled", "expired", "rejected", "done_for_day", "replaced"}


def num(x):
    return float(x) if x not in (None, "") else 0.0


class Wheel:
    def __init__(self, backend, broker, settings, today, sleep=time.sleep):
        self.db, self.b, self.s, self.today, self.sleep = backend, broker, settings, today, sleep
        self.errors, self.frozen = [], set()
        self.load()

    # ---------------------------------------------------------------- saved state
    def load(self):
        self.state = {r["k"]: r["v"] for r in self.db.read("wheel_state")}
        rows = sorted(self.db.read("wheel_fills"), key=lambda r: (r["ts"], r["id"]))
        self.fills = {p: [] for p in self.s["portfolios"]}
        for r in rows:
            self.fills[r["portfolio"]].append({**r, **{k: num(r[k]) for k in ("qty", "price", "paper_price", "fee", "cash")}})

    def put(self, k, v):
        self.state[k] = str(v)
        self.db.upsert("wheel_state", [{"k": k, "v": str(v)}])

    def acct(self, p):
        return self.s["portfolios"][p]["account"]

    def decide(self, p, name, action, why):
        print(f"[{p}] {name}: {action}: {why}")
        self.db.upsert("wheel_decisions", [{"id": uuid.uuid4().hex, "ts": self.now(), "day": self.today,
                                            "portfolio": p, "name": name, "action": action, "why": str(why)[:1000]}])

    def error(self, text):
        self.errors.append(text)
        print(f"ERROR: {text}")

    def now(self):
        return dt.datetime.now(dt.timezone.utc).isoformat(timespec="microseconds")

    def add_fill(self, p, fid, kind, symbol, underlying, qty, price, cash, paper_price=None, fee=0.0, note="", day=None):
        if any(f["id"] == fid for f in self.fills[p]):
            return
        row = {"id": fid, "ts": self.now(), "day": str(day or self.today), "portfolio": p, "symbol": symbol,
               "underlying": underlying, "kind": kind, "qty": qty, "price": price,
               "paper_price": price if paper_price is None else paper_price, "fee": fee, "cash": cash, "note": note}
        self.db.upsert("wheel_fills", [row])
        self.fills[p].append(row)

    def pos(self, p):
        return R.positions(self.fills[p])

    def cash(self, p):
        return R.cash(num(self.state[f"start_{p}"]), self.fills[p])

    # ---------------------------------------------------------------- starting
    def start(self):
        """Record starting balances on the first run on or after start_date. False if the test isn't on."""
        if self.state.get("started"):
            if self.state["settings"] != R.settings_hash(self.s):
                self.error("settings.json changed since the test began. A change starts a new test, so no trades "
                           "are placed until the old settings are restored or a new test is started.")
                return False
            return True
        begin = self.s["start_date"]
        if not begin or self.today < dt.date.fromisoformat(begin) or self.today.weekday() < self.s["trade_weekday"]:
            print(f"The test has not started (start_date: {begin}).")
            return False
        for p in self.s["portfolios"]:
            n = self.acct(p)
            if self.b.positions(n) or self.b.open_orders(n):
                self.error(f"account {n} still has positions or open orders from the old test: not starting")
                return False
        for p in self.s["portfolios"]:
            self.put(f"start_{p}", float(self.b.account(self.acct(p))["cash"]))
        self.put("settings", R.settings_hash(self.s))
        self.put("started", self.today)
        return True

    # ---------------------------------------------------------------- orders
    def place(self, p, symbol, underlying, side, rule, qty=None, notional=None, limit=None, bid=None, ask=None):
        """Save the order and its quote, send it, wait for it, and book whatever filled. Returns units filled."""
        base = f"wheel-{p}-{self.today}-{symbol}-{side}"
        tries = sum(1 for o in self.db.read("wheel_orders") if o["id"].startswith(base + "-"))
        oid = f"{base}-{tries + 1}"
        self.db.upsert("wheel_orders", [{
            "id": oid, "created": self.now(), "day": self.today, "portfolio": p, "symbol": symbol,
            "underlying": underlying, "side": side, "qty": qty, "notional": notional, "limit_price": limit,
            "bid": bid, "ask": ask, "rule": rule, "status": "saved"}])
        body = {"symbol": symbol, "side": side, "time_in_force": "day", "client_order_id": oid,
                "type": "limit" if limit else "market"}
        body.update({"qty": str(qty)} if qty else {"notional": f"{notional:.2f}"})
        if limit:
            body["limit_price"] = f"{limit:.2f}"
        try:
            self.b.submit(self.acct(p), body)
        except Exception as e:   # noqa: BLE001 - it may still have arrived: finish() asks Alpaca
            self.decide(p, underlying, "order problem", f"{oid}: {e}")
        for _ in range(max(1, self.s["order_wait_seconds"] // 5)):
            o = self.b.order(self.acct(p), oid)
            if o is None or o["status"] in FINAL:
                break
            self.sleep(5)
        return self.finish(next(o for o in self.db.read("wheel_orders") if o["id"] == oid))

    def finish(self, row):
        """Cancel whatever is left of an order and book what filled."""
        p, n = row["portfolio"], self.acct(row["portfolio"])
        o = self.b.order(n, row["id"])
        if o is None:
            self.db.upsert("wheel_orders", [{"id": row["id"], "status": "never accepted"}])
            return 0
        for _ in range(12):
            if o["status"] in FINAL:
                break
            self.b.cancel(n, o["id"])
            self.sleep(2)
            o = self.b.order(n, row["id"])
        else:
            raise RuntimeError(f"order {row['id']} could not be settled (status {o['status']})")
        q, paper = num(o.get("filled_qty")), num(o.get("filled_avg_price"))
        if q:
            opt, side = bool(R.parse_occ(row["symbol"])), row["side"]
            price = R.worse_price(side, paper, num(row["bid"]), num(row["ask"]))
            if not opt:                          # stock: give up the whole spread on top of the paper fill
                spread = self.b.stock_spread(row["symbol"])
                price = paper + (1 if side == "buy" else -1) * (spread if spread is not None else 0.0005 * paper)
            fee = self.s["fee_per_contract"] * q if opt else 0.0
            sign = 1 if side == "buy" else -1
            self.add_fill(p, row["id"], "trade", row["symbol"], row["underlying"], sign * q, price,
                          -sign * q * price * (100 if opt else 1) - fee, paper, fee, row["rule"], row["day"])
        self.db.upsert("wheel_orders", [{"id": row["id"], "status": o["status"], "filled_qty": q, "filled_price": paper}])
        return q

    def recover(self):
        """Book any order a crashed run left unfinished."""
        for row in self.db.read("wheel_orders"):
            if row["status"] not in FINAL | {"never accepted"}:
                self.finish(row)

    # ---------------------------------------------------------------- assignments, expirations, dividends
    def reconcile(self, p):
        """Bring the ledger in line with what the broker holds; freeze a name when they disagree."""
        actual, mine = self.b.positions(self.acct(p)), self.pos(p)
        for sym in [x for x in mine if R.parse_occ(x) and x not in actual]:
            o = R.parse_occ(sym)
            name = o["root"]
            close = None
            if o["expiration"] < self.today:
                close = dict(self.b.closes([name], 1).get(name, [])).get(o["expiration"].isoformat())
            rows, err = R.settle(sym, mine[sym], name, mine.get(name, 0.0), actual.get(name, 0.0), close, self.today)
            if err:
                self.error(f"[{p}] {err}. {name} is frozen until this is sorted out.")
                self.frozen.add(name)
            for r in rows:
                note = ""
                if r["kind"] == "called_away" and r["symbol"] == name:
                    spot = close or self.b.spots([name])[name]
                    note = f"missed {max(0.0, (spot - o['strike']) * -r['qty']):.2f}"
                self.add_fill(p, f"{r['kind']}-{p}-{sym}-{r['symbol']}", r["kind"], r["symbol"], name, r["qty"],
                              r["price"], r["cash"], note=note, day=min(o["expiration"], self.today))
            if rows:
                self.decide(p, name, rows[0]["kind"], sym)
        mine = self.pos(p)
        for sym in set(mine) | set(actual):
            name = (R.parse_occ(sym) or {"root": sym})["root"]
            if abs(mine.get(sym, 0.0) - actual.get(sym, 0.0)) > 1e-4 and name not in self.frozen:
                self.error(f"[{p}] {sym}: the ledger says {mine.get(sym, 0.0):g}, the broker {actual.get(sym, 0.0):g}. "
                           f"{name} is frozen until this is sorted out.")
                self.frozen.add(name)

    def book_dividends(self):
        """Alpaca's paper accounts are not relied on for dividends: credit them here on the ex-date."""
        names = sorted({f["symbol"] for fs in self.fills.values() for f in fs if not R.parse_occ(f["symbol"])})
        if not names:
            return
        for sym, ex, rate in self.b.dividends(names, dt.date.fromisoformat(self.state["started"]), self.today):
            for p, fs in self.fills.items():
                held = R.positions([f for f in fs if f["day"] < ex.isoformat()]).get(sym, 0.0)
                if held > 0:
                    self.add_fill(p, f"dividend-{p}-{sym}-{ex}", "dividend", sym, sym, 0.0, rate, held * rate,
                                  note=f"{held:g} shares, ex-date {ex}", day=ex)

    # ---------------------------------------------------------------- portfolio A
    def close_winners(self):
        p = "A"
        shorts = [x for x, q in self.pos(p).items() if R.parse_occ(x) and q < 0]
        for sym in shorts:
            name = R.parse_occ(sym)["root"]
            if name in self.frozen:
                continue
            sold = next(f["price"] for f in reversed(self.fills[p]) if f["symbol"] == sym and f["qty"] < 0)
            for _ in range(self.s["order_attempts"]):
                left = -self.pos(p).get(sym, 0.0)
                q = self.b.option_quotes([sym]).get(sym) or {}
                if left < 1:
                    break
                if not q.get("ask"):
                    self.decide(p, name, "hold", f"{sym}: no ask quoted")
                    break
                if not R.should_close(self.s, sold, q["ask"]):
                    self.decide(p, name, "hold", f"{sym}: sold at {sold:.2f}, costs {q['ask']:.2f} to buy back")
                    break
                self.decide(p, name, "close early", f"{sym}: sold at {sold:.2f}, buying back at {q['ask']:.2f}")
                self.place(p, sym, name, "buy", "half the premium earned", qty=int(left), limit=q["ask"],
                           bid=q["bid"], ask=q["ask"])

    def equity(self, p, spots, quotes):
        """(equity, cash, set aside, stock value, option value) from the ledger; options at the middle price."""
        pos, stock, opt = self.pos(p), 0.0, 0.0
        for sym, q in pos.items():
            if not R.parse_occ(sym):
                stock += q * spots[sym]
                continue
            c = quotes.get(sym) or {}
            if c.get("ask") is None:
                raise RuntimeError(f"no quote for {sym}: can't value portfolio {p}")
            opt += q * 100 * ((c["bid"] or 0) + c["ask"]) / 2
        cash = self.cash(p)
        return cash + stock + opt, cash, sum(R.collateral(pos).values()), stock, opt

    def value(self, p):
        pos = self.pos(p)
        opts = [x for x in pos if R.parse_occ(x)]
        stocks = [x for x in pos if not R.parse_occ(x)]
        return self.equity(p, self.b.spots(stocks) if stocks else {}, self.b.option_quotes(opts))

    def scan(self, save=True, equity=None, held=()):
        """Score every put on the watchlist. Returns (ranked best per name, every row, {name: why skipped})."""
        names = [n for n in self.s["names"] if n not in held]
        skipped = {n: "already has a position" for n in held}
        spots, hist = self.b.spots(names), self.b.closes(names, self.s["history_years"])
        days = self.b.sessions(self.today, self.today + dt.timedelta(days=self.s["max_days"]))
        rows, scored = [], []
        for name in names:
            if name in self.frozen:
                skipped[name] = "frozen: the ledger and the broker disagree"
                continue
            try:
                earn = self.reports(name, save) if self.s["names"][name]["earnings"] else None
                chain = self.b.chain(name, "put", self.s["min_days"], self.s["max_days"], self.today)
            except Exception as e:   # noqa: BLE001 - one name's data problem must not stop the others
                self.error(f"{name}: no data for the weekly look: {e}")
                skipped[name] = "data problem"
                continue
            closes = hist.get(name) or []
            short = not closes or (self.today - dt.date.fromisoformat(closes[0][0])).days < self.s["short_history_days"]
            why = {}
            for c in chain:
                reason = R.put_reject(self.s, c, self.today, earn)
                row = dict(c, spot=spots[name], days=(c["expiration"] - self.today).days,
                           sessions=sum(1 for d in days if self.today < d <= c["expiration"]))
                if not reason:
                    sc = R.score_put(self.s, spots[name], c["strike"], c["bid"], [x for _, x in closes],
                                     row["sessions"], short)
                    reason = sc.pop("why")
                    row.update(sc)
                    if row["score"] is not None and equity is not None:
                        k, reason = R.max_contracts(self.s, name, c["strike"], equity, free_cash=1e12)
                        if not k:
                            row["fits"] = False
                row["result"] = reason or "passed"
                key = ("earnings" if "earnings" in row["result"] else "too big for the limit" if row["result"][0] == "$"
                       else re.split(r"[\d:]", row["result"])[0].strip())
                why[key] = why.get(key, 0) + 1
                # Contracts far from the delta range are counted, not stored, to keep the free database small.
                if not row["result"].startswith(("delta", "no delta")):
                    rows.append(row)
                if row.get("score") is not None and row.get("fits", True):
                    scored.append(row)
            if not any(x["name"] == name for x in scored):
                e = f"; next report {earn[0] or 'not announced'}, last {earn[1]}" if earn else ""
                skipped[name] = (f"no contract passed ({len(chain)} checked: "
                                 + ", ".join(f"{k} x{v}" for k, v in sorted(why.items(), key=lambda x: -x[1])) + e + ")")
        if save and rows:
            self.db.upsert("wheel_candidates", [{
                "day": self.today, "contract": r["contract"], "name": r["name"], "spot": r["spot"], "strike": r["strike"],
                "expiration": r["expiration"], "days": r["days"], "sessions": r["sessions"], "delta": r["delta"],
                "bid": r["bid"], "ask": r["ask"], "spread_pct": R.spread_pct(r["bid"], r["ask"]),
                "open_interest": r["open_interest"], "windows": r.get("windows"), "short_history": r.get("short_history"),
                "avg_profit": r.get("avg_profit"), "bad_case": r.get("bad_case"), "score": r.get("score"),
                "stress_20": (r.get("stress") or {}).get("20%"), "stress_40": (r.get("stress") or {}).get("40%"),
                "result": r["result"]} for r in rows])
        return R.rank_puts(self.s, scored, self.today), rows, skipped

    def reports(self, name, save):
        """(next report date, last report date). Finnhub's free plan lists upcoming dates but not past ones, so
        every announced date is remembered and becomes the last report once it has passed."""
        nxt, last = self.b.earnings(name, self.today)
        seen = self.state.get(f"report_{name}")
        if seen and dt.date.fromisoformat(seen) < self.today:
            last = max(last or dt.date.min, dt.date.fromisoformat(seen))
            if save:
                self.put(f"last_report_{name}", last)
        if not last and self.state.get(f"last_report_{name}"):
            last = dt.date.fromisoformat(self.state[f"last_report_{name}"])
        if nxt and save:
            self.put(f"report_{name}", nxt)
        return nxt, last

    def free_cash(self):
        broker = float(self.b.account(self.acct("A"))["cash"])
        return min(self.cash("A"), broker) - sum(R.collateral(self.pos("A")).values())

    def sell_puts(self):
        p, equity = "A", self.value("A")[0]
        held = {f["root"] if (f := R.parse_occ(x)) else x for x in self.pos(p)}
        ranked, _, skipped = self.scan(equity=equity, held=held)
        for name, why in skipped.items():
            self.decide(p, name, "skip", why)
        if not ranked:
            self.decide(p, "-", "stay in cash", "no put passed every rule with an average profit above zero")
        for c in ranked:
            for _ in range(self.s["order_attempts"]):
                k, why = R.max_contracts(self.s, c["name"], c["strike"], equity, self.free_cash())
                if not k:
                    self.decide(p, c["name"], "skip", f"{c['contract']} (score {c['score']:.4f}): {why}")
                    break
                q = self.b.option_quotes([c["contract"]]).get(c["contract"]) or {}
                sp = R.spread_pct(q.get("bid"), q.get("ask"))
                if sp is None or sp > self.s["max_spread_pct_of_mid"] or q["bid"] < 0.95 * c["bid"]:
                    self.decide(p, c["name"], "skip", f"{c['contract']}: the quote moved (bid {q.get('bid')}, "
                                                      f"ask {q.get('ask')}; scored at bid {c['bid']})")
                    break
                self.decide(p, c["name"], "sell put", f"{c['contract']} x{k} at {q['bid']:.2f}, score {c['score']:.4f}")
                if self.place(p, c["contract"], c["name"], "sell", f"best score {c['score']:.4f}", qty=k,
                              limit=q["bid"], bid=q["bid"], ask=q["ask"]):
                    break
            else:
                self.decide(p, c["name"], "skip", f"{c['contract']}: not filled at the bid "
                                                  f"in {self.s['order_attempts']} tries")

    def sell_calls(self):
        p, pos = "A", self.pos("A")
        for name in [n for n in self.s["names"] if pos.get(n, 0) >= 100 and n not in self.frozen]:
            if any((R.parse_occ(x) or {}).get("root") == name for x in pos):
                continue
            basis = R.adjusted_basis(self.fills[p], name)
            for _ in range(self.s["order_attempts"]):
                chain = self.b.chain(name, "call", self.s["min_days"], self.s["max_days"], self.today)
                c, why = R.pick_call(self.s, chain, self.today, basis)
                if not c:
                    self.decide(p, name, "hold shares", why)
                    break
                self.decide(p, name, "sell call", f"{c['contract']} at {c['bid']:.2f}; shares cost {basis:.2f} after premiums")
                if self.place(p, c["contract"], name, "sell", "most premium per day above cost",
                              qty=int(pos[name] // 100), limit=c["bid"], bid=c["bid"], ask=c["ask"]):
                    break
            else:
                self.decide(p, name, "hold shares", f"no call filled at the bid in {self.s['order_attempts']} tries")

    # ---------------------------------------------------------------- portfolios B and C
    def buy_and_hold(self, p, names):
        held, each = self.pos(p), num(self.state[f"start_{p}"]) * self.s["invest_fraction"] / len(names)
        for sym in [n for n in names if n not in held and n not in self.frozen]:
            if not self.b.fractionable(self.acct(p), sym):
                self.error(f"[{p}] {sym} can't be bought in fractional shares")
            elif not self.place(p, sym, sym, "buy", "day-one purchase", notional=round(each, 2)):
                self.error(f"[{p}] the day-one purchase of {sym} did not fill; the next run tries again")

    # ---------------------------------------------------------------- the day
    def scan_due(self):
        y, w, _ = self.today.isocalendar()
        return self.today.weekday() >= self.s["trade_weekday"] and self.state.get("last_scan") != f"{y}-W{w:02d}"

    def step(self, label, fn, *a):
        try:
            return fn(*a)
        except Exception as e:   # noqa: BLE001 - one portfolio's failure must not stop the others
            self.error(f"{label}: {type(e).__name__}: {str(e)[:300]}")
            return None

    def day(self):
        for p in self.s["portfolios"]:
            self.b.account(self.acct(p))          # stops everything unless all three are paper accounts
        if not self.state.get("started") and not self.start():
            return not self.errors
        trading = self.start()
        self.step("unfinished orders", self.recover)
        for p in self.s["portfolios"]:
            self.step(f"{p} reconcile", self.reconcile, p)
        self.step("dividends", self.book_dividends)
        if trading and not self.errors_block():
            self.step("B buys", self.buy_and_hold, "B", list(self.s["names"]))
            self.step("C buys", self.buy_and_hold, "C", [self.s["sp500_fund"]])
            self.step("A closes", self.close_winners)
            if self.scan_due():
                if self.today.weekday() != self.s["trade_weekday"]:
                    self.decide("A", "-", "late look", f"the usual day was missed or closed; looking on {self.today:%A}")
                before = len(self.errors)
                self.step("A calls", self.sell_calls)
                self.step("A puts", self.sell_puts)
                if len(self.errors) == before:
                    y, w, _ = self.today.isocalendar()
                    self.put("last_scan", f"{y}-W{w:02d}")
        for p in self.s["portfolios"]:
            self.step(f"{p} value", self.save_value, p)
        return not self.errors

    def errors_block(self):
        """Problems that make trading unsafe for everyone (a frozen name only blocks itself)."""
        return any(e.startswith(("unfinished orders", "A reconcile", "B reconcile", "C reconcile")) for e in self.errors)

    def save_value(self, p):
        eq, cash, aside, stock, opt = self.value(p)
        self.db.upsert("wheel_equity", [{
            "portfolio": p, "day": self.today, "equity": eq, "cash": cash, "set_aside": aside, "stock_value": stock,
            "option_value": opt, "idle": max(0.0, (cash - aside) / eq),
            "paper_equity": float(self.b.account(self.acct(p))["equity"])}])


# ---------------------------------------------------------------- the report (written by code, no model)
def report(w, path=None):
    s, db = w.s, w.db
    L = [f"# Wheel test ({dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC)", ""]
    if not w.state.get("started"):
        L += [f"Not started. Start date in settings.json: {s['start_date']}."]
    else:
        since = (w.today - dt.timedelta(days=6)).isoformat()
        L += [f"Started {w.state['started']}. Results use the worse fills (sells at the bid, buys at the ask, "
              f"${s['fee_per_contract']} a contract) and count losses on shares not yet sold.", "",
              "| portfolio | start $ | now $ | return | past week | biggest drop | worst month | idle cash (average) | Alpaca's own balance $ |",
              "|---|---|---|---|---|---|---|---|---|"]
        eq = db.read("wheel_equity")
        for p, cfg in s["portfolios"].items():
            rows = sorted((r for r in eq if r["portfolio"] == p), key=lambda r: r["day"])
            start = num(w.state[f"start_{p}"])
            m = R.metrics([(r["day"], num(r["equity"]), num(r["idle"])) for r in rows], start)
            if not m:
                L.append(f"| {p}: {cfg['what']} | {start:,.2f} | no values yet | | | | | | |")
                continue
            before = [num(r["equity"]) for r in rows if r["day"] < since]
            now = num(rows[-1]["equity"])
            L.append(f"| {p}: {cfg['what']} | {start:,.2f} | {now:,.2f} | {m['return']:+.2%} | "
                     f"{now / (before[-1] if before else start) - 1:+.2%} | {m['max_drop']:.2%} | {m['worst_month']:+.2%} | "
                     f"{m['idle']:.0%} | {num(rows[-1]['paper_equity']):,.2f} |")
        L += ["", "## What A holds", ""]
        L += [f"- {sym}: {q:g}" for sym, q in sorted(w.pos("A").items())] or ["- cash only"]
        fills = w.fills["A"]
        missed = sum(float(f["note"].split()[1]) for f in fills if f["note"].startswith("missed"))
        L += ["", f"Puts assigned: {sum(1 for f in fills if f['kind'] == 'assigned' and not R.parse_occ(f['symbol']))}. "
                  f"Upside missed on shares called away: ${missed:,.2f}.", "",
              "## A by stock", "", "| stock | profit or loss $ (open positions included) |", "|---|---|"]
        for name in s["names"]:
            fs = [f for f in fills if f["underlying"] == name]
            if fs:
                try:
                    held = R.positions(fs)
                    st = [x for x in held if not R.parse_occ(x)]
                    spots = w.b.spots(st) if st else {}
                    qs = w.b.option_quotes([x for x in held if R.parse_occ(x)])
                    mark = sum(q * spots[x] if x in spots else q * 50 * ((qs[x]["bid"] or 0) + qs[x]["ask"])
                               for x, q in held.items())
                    L.append(f"| {name} | {sum(f['cash'] for f in fs) + mark:+,.2f} |")
                except Exception as e:   # noqa: BLE001
                    L.append(f"| {name} | could not be valued: {type(e).__name__} |")
        L += ["", "## Trades in the past 7 days", "", "| day | portfolio | what | contract or stock | quantity | paper price | worse price | rule |",
              "|---|---|---|---|---|---|---|---|"]
        recent = [f for p in w.fills for f in w.fills[p] if f["day"] >= since]
        L += [f"| {f['day']} | {f['portfolio']} | {f['kind']} | {f['symbol']} | {f['qty']:+g} | {f['paper_price']:.2f} | "
              f"{f['price']:.2f} | {f['note']} |" for f in recent] or ["| - | | none | | | | | |"]
        dec = sorted((d for d in db.read("wheel_decisions") if d["day"] >= since), key=lambda d: d["ts"])
        L += ["", "## Skipped, and why", ""]
        L += [f"- {d['day']} {d['name']}: {d['why']}" for d in dec if d["action"] in
              ("skip", "stay in cash", "hold shares", "late look")] or ["- none"]
        cand = [c for c in db.read("wheel_candidates") if c["day"] >= since and c["score"]]
        L += ["", "## Scored puts (best 15)", "", "| day | contract | score | average profit | bad case | if it falls 20% below the strike | 40% |",
              "|---|---|---|---|---|---|---|"]
        L += [f"| {c['day']} | {c['contract']} | {num(c['score']):.4f} | {100 * num(c['avg_profit']):+.2f} | "
              f"-{100 * num(c['bad_case']):,.0f} | {100 * num(c['stress_20']):,.0f} | {100 * num(c['stress_40']):,.0f} |"
              for c in sorted(cand, key=lambda c: -num(c["score"]))[:15]] or ["| - | none | | | | | |"]
        L += ["", "Dollars per contract, per 100 shares."]
        runs = {r["day"]: r for r in db.read("wheel_runs")}
        L += ["", "## Runs, errors and gaps", ""]
        first = max(dt.date.fromisoformat(w.state["started"]), dt.date.fromisoformat(since))
        for d in w.b.sessions(first, w.today):
            r = runs.get(d.isoformat())
            L.append(f"- {d}: {r['status'] + (': ' + r['notes'] if r['notes'] else '') if r else 'MISSED'}")
    L += ["", "Known gaps: quotes come from Alpaca's free 'indicative' feed, which approximates the real market. "
              "Early assignment may not be simulated by paper accounts. Interest on cash is not counted."]
    with open(path or os.path.join(ROOT, "WHEEL.md"), "w") as f:
        f.write("\n".join(L) + "\n")


# ---------------------------------------------------------------- commands
def wait_for_market(b, s):
    """True once the market is open and settled; False if this run is too early, too late, or a closed day."""
    hh, mm = map(int, s["run_from_et"].split(":"))
    while True:
        c = b.clock()
        now = c["now"].astimezone(ET)
        start = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        if c["open"]:
            if c["next_close"] - c["now"] < dt.timedelta(minutes=s["minutes_before_close"]):
                print("Too close to the end of the session.")
                return False
            if now >= start:
                return True
            wait = (start - now).total_seconds()
        else:
            op = c["next_open"].astimezone(ET)
            wait = (op.replace(hour=hh, minute=mm) - now).total_seconds()
            if op.date() != now.date() or wait > s["max_wait_minutes"] * 60:
                print(f"Market closed; next open {op:%Y-%m-%d %H:%M} ET. A later run handles it.")
                return False
        print(f"Waiting {wait / 60:.0f} minutes, until {hh}:{mm:02d} ET.", flush=True)
        time.sleep(min(wait + 1, 1800))


def cmd_day(db, b, s):
    today = dt.datetime.now(ET).date()
    done = {r["day"]: r["status"] for r in db.read("wheel_runs")}
    if done.get(today.isoformat()) == "ok":
        print("Today's run is already done.")
        return True
    if not s["start_date"]:
        print("start_date is not set: nothing to do.")
        return True
    if not wait_for_market(b, s):
        return True
    today = dt.datetime.now(ET).date()
    w, began = Wheel(db, b, s, today), dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    try:
        ok = w.day()
    except BaseException as e:
        w.error(f"run stopped: {type(e).__name__}: {str(e)[:300]}")
        ok = False
        raise
    finally:
        if w.state.get("started") or w.errors:
            db.upsert("wheel_runs", [{"day": today, "started": began, "status": "ok" if not w.errors else "errors",
                                      "finished": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                                      "notes": " | ".join(w.errors)[:2000]}])
        try:
            report(w)
        except Exception as e:   # noqa: BLE001
            print(f"report failed: {e}")
            ok = False
    return ok


def cmd_watchdog(db, b):
    state = {r["k"]: r["v"] for r in db.read("wheel_state")}
    if not state.get("started"):
        print("The test has not started.")
        return True
    now, today = dt.datetime.now(ET), dt.datetime.now(ET).date()
    days = [d for d in b.sessions(today - dt.timedelta(days=10), today) if d < today or now.hour >= 17]
    last = days[-1]
    if last < dt.date.fromisoformat(state["started"]):
        return True
    r = next((r for r in db.read("wheel_runs") if r["day"] == last.isoformat()), None)
    print(f"{last}: {r['status'] if r else 'MISSED'}" + (f" ({r['notes']})" if r and r["notes"] else ""))
    return bool(r and r["status"] == "ok")


def cmd_preview(b, s, accounts):
    """The weekly look on today's quotes, as if all of each account were free cash. Saves nothing."""
    from store import CsvStore

    class Nothing(CsvStore):
        def __init__(self):
            self._cache = {}

        def _write(self, table):
            pass

        def _all(self, table):
            return self._cache.setdefault(table, [])
    w = Wheel(Nothing(), b, s, dt.datetime.now(ET).date())
    cash = float(accounts["A"]["equity"])
    ranked, rows, skipped = w.scan(equity=cash)
    L = [f"# Wheel preview ({dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC)", "",
         f"No orders sent. Sized on account 1's balance of ${cash:,.2f}. Outside market hours the quotes are stale.", "",
         "| order | contract | spot | delta | bid | ask | open interest | past windows | average profit $ | bad case $ | score | result |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    free = cash
    for i, c in enumerate(ranked, 1):
        k, why = R.max_contracts(s, c["name"], c["strike"], cash, free)
        free -= k * c["strike"] * 100
        L.append(f"| {i} | {c['contract']} | {c['spot']} | {c['delta']:.3f} | {c['bid']} | {c['ask']} | {c['open_interest']} | "
                 f"{c['windows']} | {100 * c['avg_profit']:+.2f} | -{100 * c['bad_case']:,.0f} | {c['score']:.4f} | "
                 f"{f'would sell {k}' if k else why} |")
    L += ["", f"Cash used: ${cash - free:,.0f} ({1 - free / cash:.0%}).", "", "## Skipped names", ""]
    L += [f"- {n}: {why}" for n, why in skipped.items()] or ["- none"]
    L += ["", "## Checks", ""]
    for n in list(s["names"]) + [s["sp500_fund"]]:
        sp = b.stock_spread(n)
        L.append(f"- {n}: fractional shares {'yes' if b.fractionable(2, n) else 'NO'}, "
                 f"quoted spread {f'{sp:.3f}' if sp is not None else 'unavailable'}")
    div = b.dividends(list(s["names"]) + [s["sp500_fund"]], w.today - dt.timedelta(days=100), w.today)
    L += [f"- dividends found in the last 100 days: {', '.join(f'{x} {d} ${r}' for x, d, r in div) or 'none'}"]
    L += [f"- problem: {e}" for e in w.errors]
    with open(os.path.join(ROOT, "WHEEL_PREVIEW.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    return not w.errors


def cmd_old_bots(db, b):
    """Save everything the old bots did, and list what closing them would sell."""
    out = os.path.join(ROOT, "data", "old_bots")
    os.makedirs(out, exist_ok=True)

    def write(name, rows, cols=None):
        cols = cols or sorted({k for r in rows for k in r})
        with open(os.path.join(out, name), "w", newline="") as fh:
            c = csv.DictWriter(fh, cols, extrasaction="ignore")
            c.writeheader()
            c.writerows(rows)
        return len(rows)
    saved = [f"{t}: {write(t + '.csv', db.read(t))} rows" for t in
             ("paper_orders", "paper_equity", "paper_experiments", "paper_journal", "paper_requests", "paper_watchlists")]
    saved.append(f"paper_days (daily summaries): "
                 f"{write('paper_days.csv', db.read('paper_days'), ['agent', 'day', 'kind', 'summary', 'steps', 'orders', 'cost_usd'])} rows")
    L = [f"# Closing the old bots: for approval ({dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC)", "",
         "| account | balance $ | would sell | quantity | paid | latest price | value $ | gain or loss $ |", "|---|---|---|---|---|---|---|---|"]
    orders, cancel = [], []
    for n in (1, 2, 3):
        a, page = b.account(n), None
        while True:
            got = b.trade("GET", "/v2/orders", n, {"status": "all", "limit": 500, "direction": "asc", "after": page})
            orders += [{"account": n, **{k: o.get(k) for k in ("submitted_at", "symbol", "side", "type", "qty", "limit_price",
                        "stop_price", "status", "filled_qty", "filled_avg_price", "filled_at")}} for o in got]
            if len(got) < 500:
                break
            page = got[-1]["submitted_at"]
        pos = b.raw_positions(n)
        for p in pos:
            L.append(f"| {n} | {float(a['equity']):,.2f} | {p['symbol']} | {p['qty']} | {float(p['avg_entry_price']):.2f} | "
                     f"{p['current_price']} | {float(p['market_value']):,.2f} | {float(p['unrealized_pl']):+,.2f} |")
        if not pos:
            L.append(f"| {n} | {float(a['equity']):,.2f} | nothing | | | | | |")
        cancel += [f"- account {n}: {o['side']} {o['qty']} {o['symbol']} {o['type']} "
                   f"{o.get('stop_price') or o.get('limit_price') or ''}" for o in b.open_orders(n)]
    saved.append(f"alpaca_orders: {write('alpaca_orders.csv', orders)} rows")
    L += ["", "Open orders that would be cancelled first:", ""] + (cancel or ["- none"])
    L += ["", "History saved in data/old_bots/:", ""] + [f"- {x}" for x in saved]
    with open(os.path.join(ROOT, "OLD_BOTS.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    return True


def cmd_close_old(db, b, approved):
    """Sell exactly the approved positions ('1:IBM:17,2:BB:365'); stop if the accounts hold anything else."""
    if any(r["k"] == "started" for r in db.read("wheel_state")):
        sys.exit("The wheel test has started: refusing to close anything.")
    want = {(int(n), sym): float(q) for n, sym, q in (x.split(":") for x in approved.split(",") if x)}
    have = {(n, sym): q for n in (1, 2, 3) if b.account(n) for sym, q in b.positions(n).items()}
    if not want or any(have.get(k) != v for k, v in want.items()) or set(have) - set(want):
        sys.exit(f"The accounts hold {have}, not what was approved ({want}). Nothing was sent.")
    if not b.clock()["open"]:
        sys.exit("The market is closed. Nothing was sent.")
    for n in (1, 2, 3):
        for o in b.open_orders(n):
            b.cancel(n, o["id"])
    time.sleep(5)
    for (n, sym), q in want.items():
        b.submit(n, {"symbol": sym, "qty": f"{q:g}", "side": "sell", "type": "market", "time_in_force": "day"})
    for _ in range(24):
        time.sleep(5)
        left = {n: b.positions(n) for n in (1, 2, 3)}
        if not any(left.values()):
            break
    L = [f"# Old positions closed ({dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC)", ""]
    L += [f"- account {n}: balance ${float(b.account(n)['equity']):,.2f}, still holding {left[n] or 'nothing'}" for n in left]
    with open(os.path.join(ROOT, "OLD_BOTS.md"), "a") as f:
        f.write("\n" + "\n".join(L) + "\n")
    print("\n".join(L))
    return not any(left.values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["day", "preview", "report", "watchdog", "old-bots", "close-old"])
    ap.add_argument("--approved", default="", help="close-old: the approved list, e.g. 1:IBM:17,2:BB:365")
    a = ap.parse_args()
    from wheel.broker import Broker
    b, s = Broker(), R.load_settings()
    accounts = {p: b.account(c["account"]) for p, c in s["portfolios"].items()}   # paper accounts only, or stop
    if a.cmd == "preview":
        ok = cmd_preview(b, s, accounts)
    else:
        from store import Store
        db = Store().backend
        ok = {"day": lambda: cmd_day(db, b, s), "watchdog": lambda: cmd_watchdog(db, b),
              "report": lambda: report(Wheel(db, b, s, dt.datetime.now(ET).date())) or True,
              "old-bots": lambda: cmd_old_bots(db, b), "close-old": lambda: cmd_close_old(db, b, a.approved)}[a.cmd]()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
