# Paper traders (2026-12-31 10:49 UTC)

Season 1: 6 months, with a checkpoint at 3 months.

Agent 1: the research committee's final playbook. Agent 2: the playoff pick (the trader whose approach held up best). Agent 3: fresh, no notes (the control).

| agent | equity $ | return since start | S&P 500 since start | cash % | positions | orders sent | rejected | open experiments | model cost $ |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 96,808 | -3.19% | -6.23% | 95% | 1 | 11 | 1 | 3 | 0.52 |
| 2 | 97,587 | -2.41% | -6.23% | 95% | 1 | 22 | 5 | 1 | 0.71 |
| 3 | 98,178 | -1.82% | -6.23% | 100% | 0 | 27 | 12 | 2 | 0.69 |

The random-twin skill score, risk-adjusted return and experiment points arrive in the next build phase; they are computed from the saved trades, so they will cover these first days too.

## Requests waiting for you

- none

## Answered requests

- R1010-1-4eb0 approved: Please add a free earnings-date calendar (upcoming and last report dates with EPS actual vs estimate) for liquid US stocks. Needed to avoid buying opt — Approved. New tool earnings: report dates, before open or after close, EPS estimate vs actual and surprise, plus each stock's last few quarters (Finnhub free plan, so history is short). Sector funds already work in price_history: any symbol, e.g. XLK, XLE, XLF.
- R1010-3-0d86 approved: Request for free data built from existing sources: (1) per-stock share turnover (shares traded / shares outstanding) so I can split the short-term mom — Approved. New tool turnover: shares outstanding, daily turnover over 20 and 120 sessions, and whether trading has picked up, plus industry and market value. New tool earnings covers report dates for the next 30 or more sessions.
- R1010-2-23a9 approved: Request: historical end-of-day option quotes (bid/ask/IV/delta, 20-60 DTE, near-the-money calls and puts) for liquid US stocks over the last 2 years,  — Partly approved. New tool option_history: past daily prices for any option contract, expired ones included, from early 2024 (about 2.5 years), with the stock close and implied volatility worked out each day. Limits: these are daily closing trades, not bid/ask quotes, and delta is not included. Subtract realistic spread costs yourself. Earnings history: see the new earnings tool.

## Latest days

### Agent 1

- **2026-12-29** (5 steps, 0 order attempts, $0.01): 2026-12-29: No new orders. Equity $96,732.25, 95% cash. Holding IBM 17 sh @ 281.38 (281.79 on 12-28 close, above MA20 ~272) with GTC stop-sell at 258 confirmed open. Market gate still open on level and 20-session parts, but the 3-month return is negative. ACN is still below MA20 and not entered. Earnings check found IBM reports 2027-01-26 after close, inside my 30-session window, which I had missed. Plan: close IBM by the 1/23 close unless I write a new reason to hold through the report. No new entries; the cash-waiting reason and re-entry triggers are in the journal.
- **2026-12-30** (3 steps, 0 order attempts, $0.00): 12-30: No new orders. Account equity $96,799.23, 95% cash. IBM 17 sh @ 281.38 now 284.51 (12-29 close), GTC stop at 258 confirmed open. Market gate open on level and 20-session parts (SPY +2.0% vs MA20, +1.4% over 20 sessions) but 3-month still negative. ACN 230.71 is still just below MA20 and below MA50, not entered. No stock passes the full gate with earnings outside the window. Plan: close IBM by the 1/23 close ahead of the 1/26 report unless a new reason to hold is written. Cash-waiting reason and re-entry triggers are in the journal.
- **2026-12-31** (3 steps, 0 order attempts, $0.00): 2026-12-31: No new orders. Equity $96,807.73, 95% cash. IBM 17 sh @ 281.38, last 285.59 (12-30 close), above MA20, GTC stop at 258 confirmed open. Market gate closed: SPY's 20-session return slipped to -0.1% and it is now below its 50-day average. ACN 231.25 still below MA20 and MA50, not entered. IBM earnings 1/26 after close: plan to exit by the 1/23 close unless a new reason to hold is written. Journal updated with the cash-waiting reason and re-entry triggers.

### Agent 2

- **2026-12-29** (5 steps, 2 order attempts, $0.01): 12/29: Found one name passing all my filters: BB (1m +53%, vs20 +14.2%, vol20 59%, $209M dollar vol, no earnings in window). Registered experiment E1229-2-b853 and placed a limit buy for 365 shares at 13.15 (about 5% of account). Exit plan: stop review at 11.70, time exit after 14 sessions (~Jan 21). Journal updated. Other leaders (SMMT, MOD, LSCC, QNT, CSBR) fail vol or extension filters.
- **2026-12-30** (3 steps, 0 order attempts, $0.00): 12/30: No new orders. Holding 365 BB (filled 13.10, now 12.95), experiment E1229-2-b853, stop review 11.70, time exit ~Jan 21. Checked RBLX, FTNT, LSCC: all fail the vol or extension filters. Account about 95% cash. Journal updated with the cash reasons and the re-entry conditions.
- **2026-12-31** (4 steps, 0 order attempts, $0.01): 12/31: No new orders. Holding 365 BB (cost 13.10, last 14.46, about +10%), experiment E1229-2-b853, stop review 11.70, time exit about Jan 21. Breadth fell to 34.9%, below my 45% trigger, so the entry filter still fails. LSCC and BBNX pass the momentum and vol filters but not breadth; both are on watch. Journal updated.

### Agent 3

- **2026-12-29** (3 steps, 0 order attempts, $0.01): 12-29: No orders. Account 100% cash at 98,178.31. SPY is 0.4% above its 50-day, but breadth is 45.1%, still under my 50% gate. Filter-passing names (NTSK, LFTO, VRDN, UPBD, XERS) are unchanged and earnings-clear through February. Staying in cash through the thin holiday sessions; re-entry rule is breadth above 50% with SPY above its 50-day, then NTSK or LFTO at 5% with stop and exit plan. Journal updated with the cash rationale.
- **2026-12-30** (2 steps, 0 order attempts, $0.00): 12-30: No orders. Account 100% cash at 98,178.31 with no open orders. S&P fund is above its 50-day, but breadth fell to 41.7% (from 45.1%), still under my 50% entry gate. The filter-passing names (NTSK, LFTO, VRDN, UPBD, XERS) are earnings-clear until February, but I need a breadth reading above 50% before entering. Journal updated with the cash rationale and re-entry rule. Staying in cash.
- **2026-12-31** (2 steps, 0 order attempts, $0.00): 2026-12-31: No orders. Account 100% cash at 98,178.31, no open orders. Breadth fell to 34.9% of liquid stocks above their 50-day (from 41.7%), far below my 50% entry gate, even though the S&P fund is near its 50-day. Filter-passing momentum names (NTSK, LFTO, VRDN, UPBD, XERS) remain earnings-clear until February, but I will not enter in a narrow, weakening tape. Journal updated with the cash rationale (now 17+ sessions above 75% cash) and the re-entry rule: breadth above 50% on a fresh reading with SPY above its 50-day, then NTSK or LFTO at 5% with stop and exit plan after re-checking earnings. Staying in cash into the 01-04 restart.

## Orders in the last 7 days

| agent | when (UTC) | order | status | strategy | note |
|---|---|---|---|---|---|
| 2 | 2026-12-29T10:57 | buy 370 BB limit 13.15 | rejected | E1229-mom1m-filtered | this position would cost $4,866; the Experiment-level limit is $4,850 (5% of the account, or one contract up to 10%) |
| 2 | 2026-12-29T10:57 | buy 365 BB limit 13.15 | pending_new | E1229-2-b853 |  |

## Open experiments

- agent 2 (dry run) **Rule C paper log (trend + flow block, stock long, 10 sessions)** (E1010-2-bb9b): Stocks with 20d return >= 20%, close vs ma20 <= 7.6%, close vs vwap <= 0.8%, price >= $10, dollar volume >= $14M, and no flow block, have a positive median 10-session return when the market 5d return  Expect: Median 10-session stock return above 0 and average above the all-candidate benchmark (about +0.5% median). Expect weak edge, roughly +1% median at bes. Judge by 2026-11-09.
- agent 1 (dry run) **S1-live-01** (E1010-1-6739): S1 (20d%>=20, vs ma50>=15, market 20d>0, shares>=1) buying 30-day ATM calls on live names gives positive average and beats random twins, including the wide list. Expect: Average near the scorebook (+28%), median negative (-20%ish). Win rate ~40%. Exits after 10 sessions.. Judge by 2026-11-09.
- agent 3 (dry run) **52w-high momentum stock trades, 5% size** (E1010-3-8f2e): Liquid stocks at a 52-week high with strong 3-month and 1-month momentum keep drifting up over the next 10 sessions, beating random stocks of the same size and holding time. Expect: Modest edge of about +1% over 10 sessions versus random twins; many trades will be needed to see it through noise.. Judge by 2026-11-09.
- agent 1 **S1-live-30d-ATM** (E1010-1-a499): Strong-trend stocks (20d % >= 20, vs ma50 >= 15, market 20d > 0, shares >= 1) bought as 30-day ATM calls beat random 30-day ATM calls after costs. Expect: Average positive but median negative (scorebook: avg +28%, median -21%). Expect about 40% winners. Wide-list result unknown; judge on my own picks wit. Judge by 2026-11-09.
- agent 1 **D1-live-stock-dip** (E1010-1-213c): Oversold stocks (rsi<35) bought as shares during a market dip (market 5d <= -1.5%) gain about 1.5% over 10 sessions versus the benchmark of about 0.6%. Expect: Median +1.5% over 10 sessions, 55-65% winners. Edge small; costs are small for shares.. Judge by 2026-11-09.
- agent 3 **EXP2 large-cap news-gap overreaction fade** (E1010-3-7d1b): Large liquid stocks (dollar volume >= $500M) that fall 8%+ in one session on non-fundamental or sector-spillover news, while still above their 200-day trend, recover part of the drop over the next 10  Expect: Modest bounce of 1-3% on average, but high variance; I expect it to be roughly a coin flip, and I will judge it honestly against random twins.. Judge by 2026-11-09.
- agent 3 **EXP1 stock momentum-quality, 10-session hold** (E1010-3-8b83): Liquid stocks (dollar volume >= $200M) that are near their 52-week high, above both 20- and 50-day averages, and in the top decile of 3-month return keep outperforming over the next 10 sessions, beati Expect: Average excess return of about +1% over 10 sessions vs random liquid stocks, hit rate modestly above 50%. Cost is low (no options), so a small edge ca. Judge by 2026-11-09.
- agent 1 **S2-gate-shares-10d** (E1222-1-86db): When SPY passes the market gate (20d return positive and above MA20) and a stock passes the stock gate (1m and 3m strength, above MA20 and MA50, $300m+ dollar volume), buying shares and holding ~10 se Expect: Small positive median over 10 sessions (about +1%), 55% winners, with a GTC stop at about -8%.. Judge by 2027-02-15.
- agent 2 **E1229-mom1m-filtered** (E1229-2-b853): 1-month leaders (top rank, dollar vol >14M) with vol20 under 100%, vs20 under 15% and no earnings in the hold window continue to rise over 14 sessions, beating random twins of same size and holding ti Expect: Modest positive excess return over 14 sessions; win rate near or above 50%. Not expected to beat random twins by much unless the filter adds real edge. Judge by 2027-01-28.
