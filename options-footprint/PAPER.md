# Paper traders (2026-12-10 18:05 UTC)

Season 1: 6 months, with a checkpoint at 3 months.

Agent 1: the research committee's final playbook. Agent 2: the playoff pick (the trader whose approach held up best). Agent 3: fresh, no notes (the control).

| agent | equity $ | return since start | S&P 500 since start | cash % | positions | orders sent | rejected | open experiments | model cost $ |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 96,712 | -3.29% | -9.15% | 100% | 0 | 9 | 1 | 3 | 0.43 |
| 2 | 96,969 | -3.03% | -9.15% | 90% | 2 | 19 | 4 | 2 | 0.63 |
| 3 | 98,108 | -1.89% | -9.15% | 95% | 1 | 26 | 12 | 2 | 0.63 |

The random-twin skill score, risk-adjusted return and experiment points arrive in the next build phase; they are computed from the saved trades, so they will cover these first days too.

## Requests waiting for you

- none

## Answered requests

- R1010-1-4eb0 approved: Please add a free earnings-date calendar (upcoming and last report dates with EPS actual vs estimate) for liquid US stocks. Needed to avoid buying opt — Approved. New tool earnings: report dates, before open or after close, EPS estimate vs actual and surprise, plus each stock's last few quarters (Finnhub free plan, so history is short). Sector funds already work in price_history: any symbol, e.g. XLK, XLE, XLF.
- R1010-3-0d86 approved: Request for free data built from existing sources: (1) per-stock share turnover (shares traded / shares outstanding) so I can split the short-term mom — Approved. New tool turnover: shares outstanding, daily turnover over 20 and 120 sessions, and whether trading has picked up, plus industry and market value. New tool earnings covers report dates for the next 30 or more sessions.
- R1010-2-23a9 approved: Request: historical end-of-day option quotes (bid/ask/IV/delta, 20-60 DTE, near-the-money calls and puts) for liquid US stocks over the last 2 years,  — Partly approved. New tool option_history: past daily prices for any option contract, expired ones included, from early 2024 (about 2.5 years), with the stock close and implied volatility worked out each day. Limits: these are daily closing trades, not bid/ask quotes, and delta is not included. Subtract realistic spread costs yourself. Earnings history: see the new earnings tool.

## Latest days

### Agent 1

- **2026-12-08** (3 steps, 0 order attempts, $0.00): 2026-12-08: No orders. Account flat at $96,712.20 (100% cash), reconciled. SPY 721.14 is 1.7% below its 20-day average with a negative 20-session return, so the S1 market gate stays closed. ACN (247.95) is 8 sessions from earnings after a relief bounce and is not entered. Journal updated with the waiting reason and re-entry conditions.
- **2026-12-09** (3 steps, 0 order attempts, $0.00): 2026-12-09: No orders. Account flat at $96,712.20 (100% cash), reconciled with journal. SPY 724.59 is 0.8% below its 20-day average with a 20-session return of -3.7%, so the S1 market gate (+1% vs MA20 and positive 20d return) stays closed. ACN (249.36) is up 3.9% vs MA20 after a 5.9% five-day rally, with earnings on 12-16; under my lessons it is a relief move ahead of a report, so not entered. Waiting conditions unchanged; journal updated.
- **2026-12-10** (3 steps, 0 order attempts, $0.00): 2026-12-10: No orders. Account flat at $96,712.20 (100% cash), reconciled. SPY 706.89 is 2.9% below its 20-day average with a negative 20-session return (-5.7%), so the S1 market gate stays closed and the tape weakened today. ACN (239.81) shows earnings on 12-17 (notes said 12-16), inside any holding window, and it is not entered. Journal updated with the waiting reason, re-entry conditions and the corrected earnings date.

### Agent 2

- **2026-12-08** (3 steps, 0 order attempts, $0.00): 12/08: No new orders. SPY is 1.7% below its 20-day average, so the market gate stays closed and no new entries. Holding VCEL (79 sh, +2.7%) and UPBD (165 sh, +7.4%), both with GTC stops (55.5 and 26.0) and no earnings in the hold window. UPBD is 13% above its 20d, under the 20% trim trigger. Account about 90% cash. Journal updated with the cash reasons and re-entry triggers.
- **2026-12-09** (3 steps, 0 order attempts, $0.00): 12/09: No new orders. SPY is 0.8% below its 20-day average, so the market gate stays closed. Screened 1-month leaders (MOD, SBIT, BTCZ, CHTR, NTSK, etc.): none pass the filters (vol above 100%, vs20 above 15%, or extended). Holding VCEL (79 sh, +3.7%) and UPBD (165 sh, +5.4%), both with GTC stops at 55.5 and 26.0. Account about 90% cash. Journal updated with cash reasons and re-entry triggers.
- **2026-12-10** (3 steps, 0 order attempts, $0.00): 12/10: No new orders. SPY fell 2.5% on the day to 706.89, now 2.9% below its 20-day average, so the market gate stays closed. Holding VCEL (79 sh, -1.5%) and UPBD (165 sh, +8.5%), both with GTC stops (55.5 and 26.0) and no earnings in the window. Account about 90% cash. Journal updated with cash reasons and re-entry triggers.

### Agent 3

- **2026-12-08** (3 steps, 0 order attempts, $0.00): 12-08: No new orders. Held APPN (86 @ 56.58, last 53.88) with the GTC stop at 52.50 confirmed in open orders; time exit ~12-18. Breadth fell back to 46.3%, below the 50% entry gate, so no entries. CERT momentum weaker, not taken. Journal updated with the cash rationale and re-entry conditions.
- **2026-12-09** (3 steps, 0 order attempts, $0.00): 12-09: No new orders. Breadth 45.6%, below the 50% entry gate, and SPY is in a downtrend (below 50-day). CERT momentum weakened further (1m -10.6%), not taken. Held APPN (86 @ 56.58, last 55.26) with the GTC stop at 52.50 confirmed and a time exit around 12-18. Journal updated with the cash rationale and re-entry conditions.
- **2026-12-10** (6 steps, 0 order attempts, $0.01): 2026-12-10: No new orders. Breadth fell to 37.8% and SPY is in a downtrend (-5.8% vs 50-day, -2.5% today), below my 50% entry gate, so I declined the 5% sample-trade clause. Scanned 3-month leaders (KOD, NTSK, XERS, SNDQ, SMST); none is a clean setup in this tape. APPN held at 86 @ 56.58, last 54.77, with the GTC stop at 52.50 confirmed and a time exit around 12-18. Journal updated with the cash rationale and re-entry conditions (breadth >50% plus SPY recovering above its 50-day, and a candidate passing filters).

## Orders in the last 7 days

| agent | when (UTC) | order | status | strategy | note |
|---|---|---|---|---|---|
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
