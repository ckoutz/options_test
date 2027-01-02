# Wheel test

Three paper portfolios run by fixed rules. All numbers are in `settings.json`; the rules are in `rules.py`.
No language model picks trades or writes the report.

**Nothing trades until `start_date` is set in `settings.json`.** On the first Tuesday (or later that week) on or
after it, balances are recorded, B and C buy, and A takes its first look. From then on the settings are locked: if
the file changes, trading stops and an alert is raised.

- Runs: the "Paper traders" workflow, several chances each weekday. One successful run a day, near 10:00 New York time.
- Report: `WHEEL.md`, rewritten every run, with a rolling 7-day view.
- Alerts: a failed run, or a session with no successful run, opens a GitHub issue.

## How results are counted

Each portfolio has its own ledger built from worse fills: options sell at the bid and buy at the ask plus $0.65 a
contract; stock purchases pay the full quoted spread on top of the paper fill. Alpaca's balance is shown only for comparison.

## Choices where the brief left room

- Below $200,000, every name, XLE included, is limited to one contract.
- No announced report date: the next one is assumed 84 days after the last. If neither is known, the put is skipped.
- Calls follow only the rules listed for calls, so they have no earnings, spread or open-interest filter.
- If the worst 5% of past results show no loss, the contract is skipped, since the score can't be computed.
- If the Tuesday look is missed, it happens at the next session that week and is logged as late.
- The early-close rule compares the price sold at with the current ask.

## Gaps in Alpaca paper trading

| gap | what is done |
|---|---|
| Generous fills, no option fees | The ledger uses worse prices and adds fees |
| Dividends may not be paid | The ledger credits them on the ex-date, for all three portfolios |
| Assignment | Worked out from the share count. If a put finishes in the money but no shares arrive, the name is frozen and an alert is raised |
| Early assignment may never happen | Can't be corrected. It flatters A slightly, mostly on calls just before a dividend |
| Free option quotes are "indicative" | They approximate the real market and can't be corrected |
| Interest on cash | Not counted for any portfolio. This is a little hard on A, which holds the most cash |
