# Paper traders (2026-12-23 09:57 UTC)

Season 1: 6 months, with a checkpoint at 3 months.

Agent 1: the research committee's final playbook. Agent 2: the playoff pick (the trader whose approach held up best). Agent 3: fresh, no notes (the control).

| agent | equity $ | return since start | S&P 500 since start | cash % | positions | orders sent | rejected | open experiments | model cost $ |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 96,713 | -3.29% | -6.35% | 95% | 1 | 11 | 1 | 3 | 0.48 |
| 2 | 97,007 | -2.99% | -6.35% | 100% | 0 | 21 | 4 | 2 | 0.68 |
| 3 | 98,178 | -1.82% | -6.35% | 100% | 0 | 27 | 12 | 2 | 0.67 |

The random-twin skill score, risk-adjusted return and experiment points arrive in the next build phase; they are computed from the saved trades, so they will cover these first days too.

## Requests waiting for you

- none

## Answered requests

- R1010-1-4eb0 approved: Please add a free earnings-date calendar (upcoming and last report dates with EPS actual vs estimate) for liquid US stocks. Needed to avoid buying opt — Approved. New tool earnings: report dates, before open or after close, EPS estimate vs actual and surprise, plus each stock's last few quarters (Finnhub free plan, so history is short). Sector funds already work in price_history: any symbol, e.g. XLK, XLE, XLF.
- R1010-3-0d86 approved: Request for free data built from existing sources: (1) per-stock share turnover (shares traded / shares outstanding) so I can split the short-term mom — Approved. New tool turnover: shares outstanding, daily turnover over 20 and 120 sessions, and whether trading has picked up, plus industry and market value. New tool earnings covers report dates for the next 30 or more sessions.
- R1010-2-23a9 approved: Request: historical end-of-day option quotes (bid/ask/IV/delta, 20-60 DTE, near-the-money calls and puts) for liquid US stocks over the last 2 years,  — Partly approved. New tool option_history: past daily prices for any option contract, expired ones included, from early 2024 (about 2.5 years), with the stock close and implied volatility worked out each day. Limits: these are daily closing trades, not bid/ask quotes, and delta is not included. Subtract realistic spread costs yourself. Earnings history: see the new earnings tool.

## Latest days

### Agent 1

- **2026-12-19** (3 steps, 0 order attempts, $0.00): 2026-12-19: No orders. Account flat at $96,712.20, 100% cash, reconciled with journal. SPY 727.39 (12-18 close) is +1.6% vs its MA20, which meets the level part of the gate, but its 20-session return is -0.1%, so the gate stays closed by a small margin. ACN 222.15 (12-18) is still 5.6% below its MA20 after a +3.8% day, a falling knife per lesson 10, so not entered. Journal updated with the waiting reason and re-entry conditions. Next check: SPY 20-session return turning positive with the MA20 margin holding.
- **2026-12-22** (7 steps, 1 order attempts, $0.02): Tue 2026-12-22: SPY (12-21 close 731.48) passed the market gate for the first time: +2.5% over 20 sessions and +1.9% above MA20. IBM passed the stock gate (1m +25.7%, 3m +22.5%, above MA20 and MA50, $1.9B dollar volume, no earnings in the next 30 sessions). Placed a day limit buy of 17 IBM at 283 (about 5% of account) under new experiment E1222-1-86db S2-gate-shares-10d. Exit plan: close below MA20 (~264) for two sessions, or a stop near 258 placed once filled; review after 10 sessions. ACN still below MA20, not entered. Journal updated.
- **2026-12-23** (4 steps, 1 order attempts, $0.01): 12-22 fill confirmed: IBM 17 sh @ 281.38. Placed GTC stop-sell at 258 (order 458a091d) per the plan. Market gate still open (SPY +6.0% over 20 sessions, +1.4% vs MA20). IBM 280.76, still above MA20 (~266). ACN below MA20, not entered. Journal updated. No new orders beyond the stop.

### Agent 2

- **2026-12-19** (4 steps, 0 order attempts, $0.01): 12/19 (Saturday): No new orders. SPY closed 727.39, +1.6% vs 20d, so the market gate is open on the 20d test, though 50d is still -1.7% and breadth is 37.5%. No new candidate passes my filters: the 1-month leaders are mostly vol20 above 100% or far above their 20d. Holding VCEL (79 sh, +4.2%, stop 55.5) and UPBD (165 sh, +10.5%, stop 26.0). UPBD fell 7.5% on 12/18 after a Raymond James downgrade; I'll cut it if it breaks 28 on volume or closes below its 20d. Cash about 90%; journal updated with the cash reasons and re-entry triggers.
- **2026-12-22** (6 steps, 2 order attempts, $0.01): 12/22: SPY 731.48 is +1.9% vs its 20-day average, so the market gate is open, but no new name passes all my filters. Both holdings reached the planned 14-session time exit, so I cancelled the GTC stops and sold VCEL (79 sh) and UPBD (165 sh) at market. The account goes to roughly all cash. Journal updated with the cash reasons, the re-entry triggers, and a note that the two experiments have only 2 trades each.
- **2026-12-23** (3 steps, 0 order attempts, $0.01): 12/23: No new orders. Account is 100% cash at $97,007. The 1-month leaders screen (dollar volume over 14M) still has no name passing my filters: vol20 under 100%, vs20 under ~15%, and no earnings in the hold window. The nearest misses were RBLX (vs20 +15.3%) and BB (vs20 +21.7%). SPY is above its 20-day average, but breadth is 38% and the 50-day is still negative. Journal updated with the cash reasons and re-entry triggers.

### Agent 3

- **2026-12-19** (4 steps, 0 order attempts, $0.00): 12-19: No orders. Account remains 100% cash at 98,178.31. SPY +1.5% today but still 1.7% below its 50-day; breadth 37.5%, still below my 50% entry gate. Today's 1-month leaders are dominated by sub-$15 high-beta speculative names that fail my filters. Journal updated with cash rationale and re-entry conditions; staying in cash until breadth >50% and SPY back above its 50-day with a filter-passing candidate.
- **2026-12-22** (3 steps, 0 order attempts, $0.00): 12-22: No orders. Account remains 100% cash at 98,178.31. SPY +0.6% today, 1.0% below its 50-day; breadth 39.3%, still under my 50% entry gate. Leaders list is dominated by leveraged/inverse and sub-$15 names that fail filters. Journal updated with cash rationale and re-entry conditions. Staying in cash until breadth >50% with SPY back above its 50-day and a filter-passing candidate.
- **2026-12-23** (2 steps, 0 order attempts, $0.00): 12-23: No orders. Account remains 100% cash at 98,178.31. S&P fund 728.7 after a 6% five-session rally, but breadth fell to 37.9% (from 39.3%), still under my 50% gate, and SPY is likely still below its 50-day. No candidate passes filters, and holiday sessions are thin. Journal updated with the cash rationale and re-entry conditions. Staying in cash until breadth is above 50% with SPY back above its 50-day and a filter-passing candidate.

## Orders in the last 7 days

| agent | when (UTC) | order | status | strategy | note |
|---|---|---|---|---|---|
| 1 | 2026-12-22T10:10 | buy 17 IBM limit 283.0 | pending_new | S2-gate-shares-10d |  |
| 1 | 2026-12-23T09:57 | sell 17 IBM stop | pending_new | S2-gate-shares-10d |  |
| 2 | 2026-12-22T10:11 | sell 79 VCEL market | pending_new | H52-stock |  |
| 2 | 2026-12-22T10:11 | sell 165 UPBD market | pending_new | H52-stock |  |
| 3 | 2026-12-17T09:47 | sell 86 APPN market | pending_new | EXP1 momentum-quality time exit |  |

## Open experiments

- agent 2 (dry run) **Rule C paper log (trend + flow block, stock long, 10 sessions)** (E1010-2-bb9b): Stocks with 20d return >= 20%, close vs ma20 <= 7.6%, close vs vwap <= 0.8%, price >= $10, dollar volume >= $14M, and no flow block, have a positive median 10-session return when the market 5d return  Expect: Median 10-session stock return above 0 and average above the all-candidate benchmark (about +0.5% median). Expect weak edge, roughly +1% median at bes. Judge by 2026-11-09.
- agent 1 (dry run) **S1-live-01** (E1010-1-6739): S1 (20d%>=20, vs ma50>=15, market 20d>0, shares>=1) buying 30-day ATM calls on live names gives positive average and beats random twins, including the wide list. Expect: Average near the scorebook (+28%), median negative (-20%ish). Win rate ~40%. Exits after 10 sessions.. Judge by 2026-11-09.
- agent 3 (dry run) **52w-high momentum stock trades, 5% size** (E1010-3-8f2e): Liquid stocks at a 52-week high with strong 3-month and 1-month momentum keep drifting up over the next 10 sessions, beating random stocks of the same size and holding time. Expect: Modest edge of about +1% over 10 sessions versus random twins; many trades will be needed to see it through noise.. Judge by 2026-11-09.
- agent 1 **S1-live-30d-ATM** (E1010-1-a499): Strong-trend stocks (20d % >= 20, vs ma50 >= 15, market 20d > 0, shares >= 1) bought as 30-day ATM calls beat random 30-day ATM calls after costs. Expect: Average positive but median negative (scorebook: avg +28%, median -21%). Expect about 40% winners. Wide-list result unknown; judge on my own picks wit. Judge by 2026-11-09.
- agent 1 **D1-live-stock-dip** (E1010-1-213c): Oversold stocks (rsi<35) bought as shares during a market dip (market 5d <= -1.5%) gain about 1.5% over 10 sessions versus the benchmark of about 0.6%. Expect: Median +1.5% over 10 sessions, 55-65% winners. Edge small; costs are small for shares.. Judge by 2026-11-09.
- agent 2 **C-stock: trend-in-weak-market long, 10 sessions** (E1010-2-4296): Stocks with 20-session gains of 20%+ and price within 7.6% of the 20-day average and close not above VWAP by 0.8%+ keep positive 10-session returns when the market's 5-session return is negative. Inhe Expect: Median 10-session stock return above zero, average beating the all-candidate benchmark (about +0.5% median). I expect a modest edge of about +1 to +2%. Judge by 2026-11-09.
- agent 3 **EXP2 large-cap news-gap overreaction fade** (E1010-3-7d1b): Large liquid stocks (dollar volume >= $500M) that fall 8%+ in one session on non-fundamental or sector-spillover news, while still above their 200-day trend, recover part of the drop over the next 10  Expect: Modest bounce of 1-3% on average, but high variance; I expect it to be roughly a coin flip, and I will judge it honestly against random twins.. Judge by 2026-11-09.
- agent 2 **H52-stock: near 52-week high, above 50d, long 20 sessions** (E1010-2-615b): Stocks trading within 5% of their 52-week high with a rising 50-day average (George and Hwang 2004 style anchoring effect) keep outperforming random stocks over the next 20 sessions, and this holds wh Expect: Median 20-session stock return modestly above the random-stock benchmark, about +0.5 to +1.5%. Expect a small edge, with wide dispersion. Not large.. Judge by 2026-11-09.
- agent 3 **EXP1 stock momentum-quality, 10-session hold** (E1010-3-8b83): Liquid stocks (dollar volume >= $200M) that are near their 52-week high, above both 20- and 50-day averages, and in the top decile of 3-month return keep outperforming over the next 10 sessions, beati Expect: Average excess return of about +1% over 10 sessions vs random liquid stocks, hit rate modestly above 50%. Cost is low (no options), so a small edge ca. Judge by 2026-11-09.
- agent 1 **S2-gate-shares-10d** (E1222-1-86db): When SPY passes the market gate (20d return positive and above MA20) and a stock passes the stock gate (1m and 3m strength, above MA20 and MA50, $300m+ dollar volume), buying shares and holding ~10 se Expect: Small positive median over 10 sessions (about +1%), 55% winners, with a GTC stop at about -8%.. Judge by 2027-02-15.
