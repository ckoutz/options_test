"""
What would past-crash option data cost? Asks Databento for prices only (free); buys nothing.

The crash test needs, for each session of early 2020 and all of 2022: bid and ask for the watchlist's options
near 10:00 New York time, plus open interest. Costs are measured on sample days and scaled up.
"""
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

ET, UTC = ZoneInfo("America/New_York"), dt.timezone.utc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ["AAPL", "PLTR", "NVDA", "CSCO", "KO", "BAC", "XLE"]       # SpaceX was not listed then
PERIODS = {"early 2020": (["2020-02-12", "2020-03-11", "2020-04-15"], 103),     # January to May
           "2022": (["2022-01-12", "2022-05-11", "2022-09-14"], 251)}


def main():
    import databento as db
    cl = db.Historical(key=os.environ["DATABENTO_API_KEY"])
    L = [f"# Past-crash option data: cost ({dt.datetime.now(UTC):%Y-%m-%d %H:%M} UTC)", "",
         "Price check only: nothing was bought. Measured on three sample days per period, then scaled.", "",
         f"Databento's US options history: {cl.metadata.get_dataset_range(dataset='OPRA.PILLAR')}", "",
         "| period | data | measured per session $ | sessions | estimate $ |", "|---|---|---|---|---|"]
    total, failed = 0.0, False
    for label, (days, sessions) in PERIODS.items():
        syms = [f"{n}.OPT" for n in NAMES if not (n == "PLTR" and label == "early 2020")]
        for what, schema, lo, hi in (("bid and ask, one minute at 10:00", "cbbo-1m", dt.time(10, 0), dt.time(10, 1)),
                                     ("open interest", "statistics", dt.time(6, 0), dt.time(9, 30)),
                                     ("contract list", "definition", None, None)):
            got, err = [], ""
            for d in map(dt.date.fromisoformat, days):
                a = dt.datetime.combine(d, lo, ET).astimezone(UTC) if lo else d.isoformat()
                z = dt.datetime.combine(d, hi, ET).astimezone(UTC) if hi else (d + dt.timedelta(days=1)).isoformat()
                try:
                    got.append(cl.metadata.get_cost(dataset="OPRA.PILLAR", schema=schema, symbols=syms,
                                                    stype_in="parent", start=a, end=z))
                except Exception as e:   # noqa: BLE001
                    err = str(e).replace("\n", " ")[:160]
            if got:
                per = sum(got) / len(got)
                total += per * sessions
                L.append(f"| {label} | {what} | {per:.4f} | {sessions} | {per * sessions:,.2f} |")
            else:
                failed = True
                L.append(f"| {label} | {what} | not available: {err} | | |")
    L += ["", f"Total{' of what is available' if failed else ''}: about ${total:,.2f}."]
    with open(os.path.join(ROOT, "CRASH_DATA_COST.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    sys.exit(main())
