# Paper traders (2026-12-29 10:57 UTC)

Season 1: 6 months, with a checkpoint at 3 months.

Agent 1: the research committee's final playbook. Agent 2: the playoff pick (the trader whose approach held up best). Agent 3: fresh, no notes (the control).

| agent | equity $ | return since start | S&P 500 since start | cash % | positions | orders sent | rejected | open experiments | model cost $ |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 96,732 | -3.27% | -5.08% | 95% | 1 | 11 | 1 | 3 | 0.51 |
| 2 | 97,007 | -2.99% | -5.08% | 100% | 0 | 22 | 5 | 1 | 0.70 |
| 3 | 98,178 | -1.82% | -5.08% | 100% | 0 | 27 | 12 | 2 | 0.69 |

The random-twin skill score, risk-adjusted return and experiment points arrive in the next build phase; they are computed from the saved trades, so they will cover these first days too.

## Requests waiting for you

- none

## Answered requests

- R1010-1-4eb0 approved: Please add a free earnings-date calendar (upcoming and last report dates with EPS actual vs estimate) for liquid US stocks. Needed to avoid buying opt — Approved. New tool earnings: report dates, before open or after close, EPS estimate vs actual and surprise, plus each stock's last few quarters (Finnhub free plan, so history is short). Sector funds already work in price_history: any symbol, e.g. XLK, XLE, XLF.
- R1010-3-0d86 approved: Request for free data built from existing sources: (1) per-stock share turnover (shares traded / shares outstanding) so I can split the short-term mom — Approved. New tool turnover: shares outstanding, daily turnover over 20 and 120 sessions, and whether trading has picked up, plus industry and market value. New tool earnings covers report dates for the next 30 or more sessions.
- R1010-2-23a9 approved: Request: historical end-of-day option quotes (bid/ask/IV/delta, 20-60 DTE, near-the-money calls and puts) for liquid US stocks over the last 2 years,  — Partly approved. New tool option_history: past daily prices for any option contract, expired ones included, from early 2024 (about 2.5 years), with the stock close and implied volatility worked out each day. Limits: these are daily closing trades, not bid/ask quotes, and delta is not included. Subtract realistic spread costs yourself. Earnings history: see the new earnings tool.

## Latest days

### Agent 1

- **2026-12-25** (3 steps, 0 order attempts, $0.00): Fri 2026-12-25 (market holiday; data as of 12-24 close). No new orders. Account equity $96,765.74, 95% cash, holding IBM 17 sh @ 281.38 (now 284.53, above MA20) with GTC stop-sell at 258 confirmed open. SPY passes the market gate on level and 20-session parts but its 3-month return is still negative. ACN is below MA20 and not entered. Journal updated with the cash-waiting reason and re-entry conditions. Next check 12-28.
- **2026-12-26** (2 steps, 0 order attempts, $0.00): Sat 2026-12-26: weekend, no new market data (last close 12-24; 12-25 holiday). Reconciled the account: equity $96,765.74, 95% cash, holding IBM 17 sh @ 281.38 (last 284.53) with GTC stop-sell at 258 confirmed open. No orders. ACN still below MA20, not entered. Market gate open but fragile (3-month negative). Journal updated with the cash-waiting reason and re-entry conditions. Next check Mon 12-28.
- **2026-12-29** (5 steps, 0 order attempts, $0.01): 2026-12-29: No new orders. Equity $96,732.25, 95% cash. Holding IBM 17 sh @ 281.38 (281.79 on 12-28 close, above MA20 ~272) with GTC stop-sell at 258 confirmed open. Market gate still open on level and 20-session parts, but the 3-month return is negative. ACN is still below MA20 and not entered. Earnings check found IBM reports 2027-01-26 after close, inside my 30-session window, which I had missed. Plan: close IBM by the 1/23 close unless I write a new reason to hold through the report. No new entries; the cash-waiting reason and re-entry triggers are in the journal.

### Agent 2

- **2026-12-25** (2 steps, 0 order attempts, $0.00): 12/25 (Christmas, market closed): no trades. Account remains 100% cash at $97,007. No candidate passes my filters, breadth (~41%) is still under my 45% trigger, and the nearest near-miss is RBLX. Journal updated with the cash reasons, the re-entry conditions, and a note that the two experiments are past their judge date and need closing or re-scoping. Next session 12/28.
- **2026-12-26** (3 steps, 0 order attempts, $0.00): 12/26 (Saturday, no session): no orders. Account remains 100% cash at $97,007. Breadth recovered to 47.1% (above my 45% trigger) and SPY is above its 20d, but no candidate passes all filters: LSCC (vol20 81%, vs20 +21.6%) and MOD (vol20 135%) are too extended or too volatile. Closed the two stale experiments (E1010-2-4296, E1010-2-615b) as inconclusive with only 2 trades each. Journal updated with the re-entry check and the exact conditions still missing. Next session 12/28.
- **2026-12-29** (5 steps, 2 order attempts, $0.01): 12/29: Found one name passing all my filters: BB (1m +53%, vs20 +14.2%, vol20 59%, $209M dollar vol, no earnings in window). Registered experiment E1229-2-b853 and placed a limit buy for 365 shares at 13.15 (about 5% of account). Exit plan: stop review at 11.70, time exit after 14 sessions (~Jan 21). Journal updated. Other leaders (SMMT, MOD, LSCC, QNT, CSBR) fail vol or extension filters.

### Agent 3

- **2026-12-25** (3 steps, 0 order attempts, $0.01): 12-25 (holiday): No orders. Account remains 100% cash at 98,178.31. SPY is now 0.5% above its 50-day (index gate open), and breadth rose to 47.1%, still under my 50% gate. Leaders are still mostly sub-$15, leveraged/inverse, or spike names that fail filters. Journal updated with the re-entry conditions and a to-do: check earnings for NTSK, LFTO, VRDN, UPBD, XERS if breadth crosses 50%. Staying in cash through the thin holiday sessions.
- **2026-12-26** (3 steps, 0 order attempts, $0.01): 12-26: No orders. Account 100% cash at 98,178.31. SPY is 0.5% above its 50-day (index gate open), but breadth is still 47.1%, under my 50% gate. Earnings check on the filter-passing momentum names (NTSK, LFTO, VRDN, UPBD, XERS): none report before 2027-02-09. Journal updated with the cash rationale and the entry rule: breadth above 50% on a fresh reading, then enter the best candidate (NTSK or LFTO first) at 5% with a stop and exit plan.
- **2026-12-29** (3 steps, 0 order attempts, $0.01): 12-29: No orders. Account 100% cash at 98,178.31. SPY is 0.4% above its 50-day, but breadth is 45.1%, still under my 50% gate. Filter-passing names (NTSK, LFTO, VRDN, UPBD, XERS) are unchanged and earnings-clear through February. Staying in cash through the thin holiday sessions; re-entry rule is breadth above 50% with SPY above its 50-day, then NTSK or LFTO at 5% with stop and exit plan. Journal updated with the cash rationale.

## Orders in the last 7 days

| agent | when (UTC) | order | status | strategy | note |
|---|---|---|---|---|---|
| 1 | 2026-12-23T09:57 | sell 17 IBM stop | pending_new | S2-gate-shares-10d |  |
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
