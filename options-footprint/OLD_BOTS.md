# Closing the old bots: for approval (2027-01-02 05:35 UTC)

| account | balance $ | would sell | quantity | paid | latest price | value $ | gain or loss $ |
|---|---|---|---|---|---|---|---|
| 1 | 96,675.47 | IBM | 17 | 281.38 | 279.22 | 4,746.74 | -36.72 |
| 2 | 97,459.66 | BB | 365 | 13.10 | 14.34 | 5,234.10 | +452.60 |
| 3 | 98,178.31 | nothing | | | | | |

Open orders that would be cancelled first:

- account 1: sell 17 IBM stop 258
- account 2: sell 365 BB stop 11.7

History saved in data/old_bots/:

- paper_orders: 92 rows
- paper_equity: 174 rows
- paper_experiments: 12 rows
- paper_journal: 6 rows
- paper_requests: 3 rows
- paper_watchlists: 5 rows
- paper_days (daily summaries): 177 rows
- alpaca_orders: 61 rows
