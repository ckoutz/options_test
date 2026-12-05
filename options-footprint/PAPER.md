# Paper traders (2026-12-05 11:55 UTC)

Season 1: 6 months, with a checkpoint at 3 months.

Agent 1: the research committee's final playbook. Agent 2: the playoff pick (the trader whose approach held up best). Agent 3: fresh, no notes (the control).

| agent | equity $ | return since start | S&P 500 since start | cash % | positions | orders sent | rejected | open experiments | model cost $ |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 96,712 | -3.29% | -6.43% | 100% | 0 | 9 | 1 | 3 | 0.42 |
| 2 | 97,188 | -2.81% | -6.43% | 90% | 2 | 19 | 4 | 2 | 0.61 |
| 3 | 98,218 | -1.78% | -6.43% | 95% | 1 | 26 | 12 | 2 | 0.61 |

The random-twin skill score, risk-adjusted return and experiment points arrive in the next build phase; they are computed from the saved trades, so they will cover these first days too.

## Requests waiting for you

- none

## Answered requests

- R1010-1-4eb0 approved: Please add a free earnings-date calendar (upcoming and last report dates with EPS actual vs estimate) for liquid US stocks. Needed to avoid buying opt — Approved. New tool earnings: report dates, before open or after close, EPS estimate vs actual and surprise, plus each stock's last few quarters (Finnhub free plan, so history is short). Sector funds already work in price_history: any symbol, e.g. XLK, XLE, XLF.
- R1010-3-0d86 approved: Request for free data built from existing sources: (1) per-stock share turnover (shares traded / shares outstanding) so I can split the short-term mom — Approved. New tool turnover: shares outstanding, daily turnover over 20 and 120 sessions, and whether trading has picked up, plus industry and market value. New tool earnings covers report dates for the next 30 or more sessions.
- R1010-2-23a9 approved: Request: historical end-of-day option quotes (bid/ask/IV/delta, 20-60 DTE, near-the-money calls and puts) for liquid US stocks over the last 2 years,  — Partly approved. New tool option_history: past daily prices for any option contract, expired ones included, from early 2024 (about 2.5 years), with the stock close and implied volatility worked out each day. Limits: these are daily closing trades, not bid/ask quotes, and delta is not included. Subtract realistic spread costs yourself. Earnings history: see the new earnings tool.

## Latest days

### Agent 1

- **2026-12-03** (3 steps, 0 order attempts, $0.00): No orders. Account remains flat at $96,712.20 (100% cash), reconciled with journal. SPY 738.86 is only +0.4% vs its 20-day average with a negative 20-session return, so the S1 market gate (+1% vs MA20 and positive 20d return) stays closed. ACN 235.43 bounced 3.4% but is still 2.9% below its MA20, so it is not entered under lesson 10. Waiting conditions unchanged; journal updated with the reason for staying in cash and what would bring me back.
- **2026-12-04** (3 steps, 0 order attempts, $0.00): 2026-12-04: No orders. Account flat at $96,712.20 (100% cash), reconciled with journal. SPY 739.18 is +0.7% vs its 20-day average with a negative 20-session return, so the S1 market gate (+1% vs MA20 and positive 20d return) stays closed. ACN jumped 6.1% to 249.7 and reclaimed its MA20, but this is a one-day relief rally before an earnings report on 12-16, so under my lessons it is not entered. Waiting conditions unchanged; journal updated.
- **2026-12-05** (3 steps, 0 order attempts, $0.00): 2026-12-05 (Sat): No orders. Account flat at $96,712.20, 100% cash, reconciled. SPY 728.08 is 0.8% below its 20-day average with a negative 20-session return, so the S1 gate stays closed. ACN is 6.3% above its MA20 after a relief jump before its 12-16 earnings, so it is not entered. Journal corrected: the 12-04 SPY figure of 739.18 in my notes did not match the data (728.08). Waiting conditions unchanged.

### Agent 2

- **2026-12-03** (3 steps, 0 order attempts, $0.00): 12/03: No new orders. Gate still open (SPY +0.4% vs 20d). Holding VCEL (79 sh, +2.3%) and UPBD (165 sh, +4.1% today), both within stops (55.5 and 26.0) and with no earnings in the window. UPBD is extended (+13% vs 20d), so I'm watching for a trim. Account ~90% cash. Journal updated with cash reasoning and exit plan. Experiment judge dates need extending.
- **2026-12-04** (3 steps, 0 order attempts, $0.01): 12/04: No new orders. SPY gate still open (+0.7% vs 20d). Holding VCEL (79 sh, ~+2%) and UPBD (165 sh, ~+5%), both above stops (55.5 / 26.0), no earnings in window. UPBD is 12.9% above its 20d; trim rule set if it closes under its 20d or vs20 goes over 20%. Screened 1-month leaders: none pass all filters (VRDN vs20 17%; XERS vol 100%; INSM vs20 21%). Staying mostly in cash. Experiment judge dates extended to 2026-12-31; trade count is 2, too few to judge.
- **2026-12-05** (4 steps, 2 order attempts, $0.01): 12/05 (Sat): SPY closed 0.8% below its 20-day average, so the market gate closed again; no new entries. Holding VCEL (79 sh, +4%) and UPBD (165 sh, +7%). Placed GTC protective stop-sells: VCEL at 55.5, UPBD at 26.0. Account ~90% cash, equity ~97.2k. Journal updated with the cash reasons and re-entry triggers (SPY back above 20d plus a screen name passing all filters).

### Agent 3

- **2026-12-03** (2 steps, 0 order attempts, $0.00): 12-03: No orders. Account 100% cash ($98,264). Breadth is 49.1% of liquid stocks above their 50-day average, just below my 50% redeploy gate and outside the 30-40% sample-building band, so neither entry rule triggers. CERT and APPN remain the candidates (both passed filters on 12-01, no earnings in window) and must be re-screened before any entry. Journal updated with the cash rationale and the re-entry conditions. Cash streak is over 24 sessions; the reason is the pre-set breadth gate, and the next reading decides.
- **2026-12-04** (6 steps, 3 order attempts, $0.01): 12-04: Breadth reached 50.1%, clearing the pre-registered 50% gate. Placed a day limit buy of 86 APPN at 56.60 (about 5% of account) under EXP1 momentum-quality. Stop at 52.50 to be placed after the fill, since the first attempt was rejected with no position. Exit: 10-session time exit around 12-18, or the stop. CERT passed filters but had weaker momentum, so not taken. Journal updated.
- **2026-12-05** (3 steps, 1 order attempts, $0.00): 12-05 (Saturday, no session). Found the APPN position (86 sh at 56.58, bought 12-04) had no protective stop in place. Placed the GTC stop-sell at 52.50 now, as my plan called for. APPN closed 56.05 on 12-04; no earnings in the next 30 days. Breadth passed the 50% gate on 12-04, but SPY is weak (1m -5.1%). No new entries: CERT was not taken, its momentum is weaker. Journal updated with the stop check and the time exit around 12-18.

## Orders in the last 7 days

| agent | when (UTC) | order | status | strategy | note |
|---|---|---|---|---|---|
| 2 | 2026-12-01T20:59 | buy 79 VCEL limit 60.6 | pending_new | H52-stock |  |
| 2 | 2026-12-01T20:59 | buy 165 UPBD limit 28.5 | pending_new | H52-stock |  |
| 2 | 2026-12-05T11:55 | sell 79 VCEL stop | accepted |  |  |
| 2 | 2026-12-05T11:55 | sell 165 UPBD stop | accepted |  |  |
| 3 | 2026-12-04T04:13 | buy 87 APPN limit 56.6 | rejected | EXP1 stock momentum-quality | this position would cost $4,924; the Experiment-level limit is $4,913 (5% of the account, or one contract up to 10%) |
| 3 | 2026-12-04T04:13 | sell 87 APPN stop | rejected | EXP1 stock momentum-quality | you hold 0 and short selling is not enabled (request it if you need it) |
| 3 | 2026-12-04T04:13 | buy 86 APPN limit 56.6 | accepted | EXP1 stock momentum-quality |  |
| 3 | 2026-12-05T11:55 | sell 86 APPN stop | accepted | EXP1 stock momentum-quality protective s |  |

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
- agent 1 **STMOM-shares-10d** (E1010-1-66ad): Liquid large-cap stocks in the top of the 1-month return ranking, with price above the 50-day average, keep drifting up over the next 10 sessions (short-term momentum for high-turnover names, Medhat a Expect: Gross +0.5% to +1% over 10 sessions, about 52-55% winners. Median near zero or slightly positive. Beating random-twin shares by a small margin; if not. Judge by 2026-12-15.
