# Past-crash test (2027-01-02 05:50 UTC)

The live test's own code and settings, run over past market stress on real past option quotes. Each portfolio starts with $96,675.

## early 2020

2020-01-02 to 2020-05-29, 103 sessions. Left out: SPCX (not listed yet), PLTR (not listed yet).

| portfolio | return | biggest drop | worst month | idle cash (average) | on 2020-03-23, the S&P fund's low |
|---|---|---|---|---|---|
| A: options wheel | -0.63% | -12.33% | -4.88% | 71% | -12.32% |
| B: equal dollars of 6 names, held | -5.52% | -36.30% | -12.86% | 1% | -32.79% |
| C: S&P 500 fund, held | -6.26% | -32.22% | -11.75% | 1% | -29.26% |

A sold 7 puts and 5 calls; 5 puts were assigned, 1 lots of shares were called away ($2,013 of upside missed), 5 options were bought back early.

| A by stock | profit or loss $ (open positions included) |
|---|---|
| AAPL | +2,343 |
| NVDA | +534 |
| CSCO | +210 |
| KO | -1,051 |
| BAC | -794 |
| XLE | -1,854 |

Weeks each name was skipped, and why:

- AAPL: no contract passed every rule (11); already has a position (10)
- NVDA: no contract passed every rule (21)
- CSCO: already has a position (14); no contract passed every rule (7)
- KO: already has a position (15); no call at or above the # cost with the right days and delta: holding the shares (10); no contract passed every rule (6)
- BAC: already has a position (15); no call at or above the # cost with the right days and delta: holding the shares (10); no contract passed every rule (5)
- XLE: already has a position (20); no call at or above the # cost with the right days and delta: holding the shares (14); no contract passed every rule (1)

<details><summary>Every trade in A</summary>

| day | what | contract or stock | quantity | price |
|---|---|---|---|---|
| 2020-01-07 | trade | XLE200221P00058210 | -1 | 0.75 |
| 2020-02-04 | trade | BAC200320P00032000 | -1 | 0.48 |
| 2020-02-11 | trade | BAC200320P00032000 | +1 | 0.22 |
| 2020-02-11 | trade | KO200320P00057500 | -1 | 0.43 |
| 2020-02-11 | trade | BAC200320P00033000 | -1 | 0.36 |
| 2020-02-18 | trade | CSCO200403P00044000 | -1 | 0.53 |
| 2020-02-21 | assigned | XLE | +100 | 58.21 |
| 2020-02-21 | assigned | XLE200221P00058210 | +1 | 0.00 |
| 2020-02-25 | trade | AAPL200327P00280000 | -1 | 4.70 |
| 2020-03-17 | trade | NVDA200417P00160000 | -1 | 10.25 |
| 2020-03-20 | trade | NVDA200417P00160000 | +1 | 4.90 |
| 2020-03-20 | assigned | KO | +100 | 57.50 |
| 2020-03-20 | assigned | KO200320P00057500 | +1 | 0.00 |
| 2020-03-20 | assigned | BAC | +100 | 33.00 |
| 2020-03-20 | assigned | BAC200320P00033000 | +1 | 0.00 |
| 2020-03-23 | dividend | XLE | +0 | 0.57 |
| 2020-03-27 | assigned | AAPL | +100 | 280.00 |
| 2020-03-27 | assigned | AAPL200327P00280000 | +1 | 0.00 |
| 2020-03-31 | trade | AAPL200501C00280000 | -1 | 6.00 |
| 2020-04-02 | trade | AAPL200501C00280000 | +1 | 2.66 |
| 2020-04-03 | assigned | CSCO | +100 | 44.00 |
| 2020-04-03 | assigned | CSCO200403P00044000 | +1 | 0.00 |
| 2020-04-07 | trade | AAPL200508C00290000 | -1 | 4.60 |
| 2020-04-07 | trade | CSCO200515C00046000 | -1 | 0.81 |
| 2020-04-13 | trade | CSCO200515C00046000 | +1 | 0.40 |
| 2020-04-14 | trade | CSCO200515C00045000 | -1 | 0.79 |
| 2020-05-01 | trade | CSCO200515C00045000 | +1 | 0.37 |
| 2020-05-05 | trade | CSCO200605C00044500 | -1 | 0.59 |
| 2020-05-08 | dividend | AAPL | +0 | 0.82 |
| 2020-05-08 | called_away | AAPL | -100 | 290.00 |
| 2020-05-08 | called_away | AAPL200508C00290000 | +1 | 0.00 |

</details>

Data gaps: 0 daily values used an older quote because the contract had none that morning; 0 orders found no usable quote; 0 sessions had no option data.

## 2022

2022-01-04 to 2022-12-30, 250 sessions. Left out: SPCX (not listed yet).

| portfolio | return | biggest drop | worst month | idle cash (average) | on 2022-10-13, the S&P fund's low |
|---|---|---|---|---|---|
| A: options wheel | +0.59% | -7.93% | -3.93% | 74% | -5.63% |
| B: equal dollars of 7 names, held | -19.44% | -26.15% | -10.67% | 1% | -26.15% |
| C: S&P 500 fund, held | -19.32% | -25.60% | -8.73% | 1% | -25.60% |

A sold 27 puts and 23 calls; 4 puts were assigned, 3 lots of shares were called away ($1,039 of upside missed), 41 options were bought back early.

| A by stock | profit or loss $ (open positions included) |
|---|---|
| AAPL | +794 |
| PLTR | +62 |
| NVDA | -1,448 |
| CSCO | +129 |
| KO | +255 |
| BAC | +324 |
| XLE | +454 |

Weeks each name was skipped, and why:

- AAPL: no contract passed every rule (32); already has a position (13)
- PLTR: no contract passed every rule (47); already has a position (2)
- NVDA: already has a position (36); no contract passed every rule (13); no call at or above the # cost with the right days and delta: holding the shares (13)
- CSCO: no contract passed every rule (39); already has a position (10)
- KO: already has a position (28); no contract passed every rule (21); no call at or above the # cost with the right days and delta: holding the shares (1)
- BAC: already has a position (30); no contract passed every rule (18)
- XLE: no contract passed every rule (36); already has a position (12)

<details><summary>Every trade in A</summary>

| day | what | contract or stock | quantity | price |
|---|---|---|---|---|
| 2022-01-25 | trade | BAC220225P00041000 | -1 | 0.77 |
| 2022-02-01 | trade | BAC220225P00041000 | +1 | 0.22 |
| 2022-02-22 | trade | BAC220325P00043000 | -1 | 0.84 |
| 2022-03-01 | trade | CSCO220414P00052500 | -1 | 1.09 |
| 2022-03-01 | trade | AAPL220414P00155000 | -1 | 3.35 |
| 2022-03-08 | trade | NVDA220414P00180000 | -1 | 6.55 |
| 2022-03-08 | trade | KO220414P00057500 | -1 | 1.09 |
| 2022-03-08 | trade | XLE220414P00073000 | -1 | 2.31 |
| 2022-03-08 | trade | PLTR220414P00009000 | -1 | 0.45 |
| 2022-03-11 | trade | NVDA220414P00180000 | +1 | 2.90 |
| 2022-03-15 | trade | NVDA220422P00190000 | -1 | 6.70 |
| 2022-03-17 | trade | PLTR220414P00009000 | +1 | 0.14 |
| 2022-03-17 | trade | NVDA220422P00190000 | +1 | 2.03 |
| 2022-03-18 | trade | CSCO220414P00052500 | +1 | 0.52 |
| 2022-03-18 | trade | KO220414P00057500 | +1 | 0.53 |
| 2022-03-22 | trade | BAC220325P00043000 | +1 | 0.15 |
| 2022-03-22 | trade | AAPL220414P00155000 | +1 | 1.44 |
| 2022-03-24 | trade | XLE220414P00073000 | +1 | 0.99 |
| 2022-04-19 | trade | NVDA220520P00195000 | -1 | 5.85 |
| 2022-04-26 | trade | BAC220603P00035000 | -1 | 0.88 |
| 2022-05-03 | trade | AAPL220617P00145000 | -1 | 3.25 |
| 2022-05-03 | trade | KO220617P00060000 | -1 | 1.08 |
| 2022-05-10 | trade | PLTR220617P00006000 | -1 | 0.33 |
| 2022-05-10 | trade | XLE220617P00071000 | -1 | 1.83 |
| 2022-05-16 | trade | KO220617P00060000 | +1 | 0.51 |
| 2022-05-16 | trade | XLE220617P00071000 | +1 | 0.87 |
| 2022-05-17 | trade | PLTR220617P00006000 | +1 | 0.14 |
| 2022-05-17 | trade | KO220617P00062500 | -1 | 0.82 |
| 2022-05-17 | trade | PLTR220617P00007000 | -1 | 0.29 |
| 2022-05-20 | assigned | NVDA | +100 | 195.00 |
| 2022-05-20 | assigned | NVDA220520P00195000 | +1 | 0.00 |
| 2022-05-24 | trade | NVDA220624C00190000 | -1 | 3.35 |
| 2022-05-26 | trade | BAC220603P00035000 | +1 | 0.34 |
| 2022-05-27 | trade | PLTR220617P00007000 | +1 | 0.13 |
| 2022-05-31 | trade | CSCO220715P00042500 | -1 | 0.88 |
| 2022-05-31 | trade | BAC220708P00034000 | -1 | 0.59 |
| 2022-06-08 | dividend | NVDA | +0 | 0.04 |
| 2022-06-08 | trade | AAPL220617P00145000 | +1 | 1.56 |
| 2022-06-13 | trade | NVDA220624C00190000 | +1 | 0.59 |
| 2022-06-14 | trade | AAPL220722P00120000 | -1 | 2.50 |
| 2022-06-14 | trade | XLE220715P00081000 | -1 | 2.31 |
| 2022-06-17 | assigned | KO | +100 | 62.50 |
| 2022-06-17 | assigned | KO220617P00062500 | +1 | 0.00 |
| 2022-06-21 | trade | NVDA220729C00190000 | -1 | 4.20 |
| 2022-06-21 | trade | KO220722C00062000 | -1 | 0.59 |
| 2022-06-22 | trade | AAPL220722P00120000 | +1 | 1.25 |
| 2022-06-29 | trade | NVDA220729C00190000 | +1 | 1.11 |
| 2022-07-07 | trade | CSCO220715P00042500 | +1 | 0.42 |
| 2022-07-08 | assigned | BAC | +100 | 34.00 |
| 2022-07-08 | assigned | BAC220708P00034000 | +1 | 0.00 |
| 2022-07-12 | trade | BAC220812C00034000 | -1 | 0.41 |
| 2022-07-14 | trade | BAC220812C00034000 | +1 | 0.17 |
| 2022-07-15 | assigned | XLE | +100 | 81.00 |
| 2022-07-15 | assigned | XLE220715P00081000 | +1 | 0.00 |
| 2022-07-19 | trade | NVDA220826C00185000 | -1 | 4.75 |
| 2022-07-19 | trade | BAC220826C00035000 | -1 | 0.48 |
| 2022-07-19 | trade | XLE220826C00079000 | -1 | 0.90 |
| 2022-07-21 | trade | KO220722C00062000 | +1 | 0.24 |
| 2022-07-26 | trade | KO220902C00066000 | -1 | 0.48 |
| 2022-08-09 | trade | KO220902C00066000 | +1 | 0.23 |
| 2022-08-09 | trade | KO220909C00065000 | -1 | 0.56 |
| 2022-08-22 | trade | NVDA220826C00185000 | +1 | 2.11 |
| 2022-08-23 | trade | NVDA220923C00190000 | -1 | 4.45 |
| 2022-08-24 | trade | BAC220826C00035000 | +1 | 0.12 |
| 2022-08-26 | called_away | XLE | -100 | 79.00 |
| 2022-08-26 | called_away | XLE220826C00079000 | +1 | 0.00 |
| 2022-08-29 | trade | KO220909C00065000 | +1 | 0.13 |
| 2022-08-29 | trade | NVDA220923C00190000 | +1 | 1.30 |
| 2022-08-30 | trade | NVDA221007C00180000 | -1 | 3.05 |
| 2022-08-30 | trade | KO221007C00065000 | -1 | 0.46 |
| 2022-08-30 | trade | BAC221007C00036000 | -1 | 0.52 |
| 2022-09-01 | dividend | BAC | +0 | 0.22 |
| 2022-09-01 | trade | NVDA221007C00180000 | +1 | 0.80 |
| 2022-09-07 | dividend | NVDA | +0 | 0.04 |
| 2022-09-08 | trade | KO221007C00065000 | +1 | 0.22 |
| 2022-09-13 | trade | KO221014C00064000 | -1 | 0.35 |
| 2022-09-15 | dividend | KO | +0 | 0.44 |
| 2022-09-19 | trade | KO221014C00064000 | +1 | 0.15 |
| 2022-09-20 | trade | KO221021C00062000 | -1 | 0.59 |
| 2022-09-20 | trade | CSCO221021P00040000 | -1 | 0.54 |
| 2022-09-20 | trade | AAPL221021P00143000 | -1 | 2.35 |
| 2022-09-22 | trade | BAC221007C00036000 | +1 | 0.11 |
| 2022-09-27 | trade | BAC221104C00034000 | -1 | 0.53 |
| 2022-09-27 | trade | XLE221028P00065000 | -1 | 1.81 |
| 2022-09-28 | trade | KO221021C00062000 | +1 | 0.13 |
| 2022-10-03 | trade | XLE221028P00065000 | +1 | 0.71 |
| 2022-10-04 | trade | KO221104C00060000 | -1 | 0.65 |
| 2022-10-06 | trade | KO221104C00060000 | +1 | 0.27 |
| 2022-10-11 | trade | BAC221104C00034000 | +1 | 0.23 |
| 2022-10-11 | trade | BAC221111C00033000 | -1 | 0.44 |
| 2022-10-17 | trade | CSCO221021P00040000 | +1 | 0.24 |
| 2022-10-18 | trade | KO221118C00060000 | -1 | 0.48 |
| 2022-10-20 | trade | AAPL221021P00143000 | +1 | 0.89 |
| 2022-11-08 | trade | AAPL221209P00128000 | -1 | 1.89 |
| 2022-11-11 | trade | AAPL221209P00128000 | +1 | 0.89 |
| 2022-11-11 | called_away | BAC | -100 | 33.00 |
| 2022-11-11 | called_away | BAC221111C00033000 | +1 | 0.00 |
| 2022-11-15 | trade | NVDA221216C00190000 | -1 | 4.45 |
| 2022-11-17 | trade | NVDA221216C00190000 | +1 | 1.63 |
| 2022-11-18 | called_away | KO | -100 | 60.00 |
| 2022-11-18 | called_away | KO221118C00060000 | +1 | 0.00 |
| 2022-11-22 | trade | NVDA221223C00175000 | -1 | 2.47 |
| 2022-11-29 | trade | AAPL221230P00132000 | -1 | 1.81 |
| 2022-11-30 | dividend | NVDA | +0 | 0.04 |
| 2022-12-05 | trade | AAPL221230P00132000 | +1 | 0.59 |
| 2022-12-19 | trade | NVDA221223C00175000 | +1 | 0.57 |
| 2022-12-20 | trade | NVDA230127C00180000 | -1 | 4.55 |
| 2022-12-20 | trade | AAPL230127P00120000 | -1 | 2.07 |
| 2022-12-23 | trade | NVDA230127C00180000 | +1 | 1.82 |
| 2022-12-27 | trade | NVDA230203C00170000 | -1 | 3.00 |

</details>

Data gaps: 0 daily values used an older quote because the contract had none that morning; 0 orders found no usable quote; 0 sessions had no option data.

## How to read this

- Option quotes and open interest: Databento, national best bid and ask at 10:00 New York time. Spent in all: $7.18.
- Stock prices and dividends: Alpaca. Deltas are calculated from the middle price, because past quotes come without them.
- Options sell at the bid and are bought at the ask, plus $0.65 a contract. Stock purchases pay an extra 0.05%.
- Report dates are the actual ones, so the earnings filter knew them a little earlier than it could have at the time.
- Assignment happens only at expiration. Early assignment is not simulated. Interest on cash is not counted.
- These names were picked in 2026, knowing they had done well. That flatters B most, and A too.
- The brief's limits allow one contract per name at this balance, so A is partly in cash. Its smaller drops come partly from that.
