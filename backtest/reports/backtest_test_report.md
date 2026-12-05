# Back-test: Test Report

Written by `backtest/backtest_tests.py`. Every expected output was worked out by hand and fixed in the plan before the first run; none was changed to match the code. BT-02b was added before the first run, for a trade that closes on its own fill candle. All data here is made up; the test split is not read.

**Result: 12 of 12 tests pass.**

## Setup

- Start 10,000, risk 1% of the balance at the fill. R multiples: TP +2, SL or BOTH -1, VERTICAL (close - entry - spread) / R for longs and (entry - close - spread) / R for shorts.
- At one timestamp: closes of trades filled earlier, then fills, then closes of trades that filled on that same candle.
- Sharpe: mean / population std of per-trade returns x sqrt(trades / years); years = 219 / 365 = 0.6.
- z-test: pooled proportion, two-sided p, significant when p < 0.025. Bootstrap interval: 1.25th to 98.75th percentiles of C - baseline.

## Summary

| ID | Group | Case | Result |
|---|---|---|---|
| BT-01 | Simulation | Compounding: TP, SL, TP one after another | PASS |
| BT-02 | Simulation | Overlapping trades, each risking 1% at its own fill; closes before fills at one time | PASS |
| BT-02b | Simulation | A trade that closes on its own fill candle | PASS |
| BT-03 | Simulation | Vertical-barrier P&L with the spread, long and short | PASS |
| BT-04 | Simulation | A spread of 16 turns a TP hit into a miss | PASS |
| BT-05 | Metrics | Maximum drawdown, profit factor, expectancy, total return and win rate by hand | PASS |
| BT-05b | Metrics | Drawdown when the first trade loses | PASS |
| BT-06 | Metrics | Sharpe by hand | PASS |
| BT-07 | Significance | Two-proportion z-test on small hand counts | PASS |
| BT-08 | Significance | Bootstrap: same seed same interval; A, B and C share each round's sample | PASS |
| BT-09 | Significance | A round with an undefined measure is left out and counted | PASS |
| BT-10 | Decisions | A B table lookup, and the C average at exactly 1/3 | PASS |

## All checks

| ID | Input | Check | Expected | Actual | Result |
|---|---|---|---|---|---|
| BT-01 | R +2, -1, +2; no overlap | risk per trade (by order) | 100.00, 102.00, 100.98 | 100.00, 102.00, 100.98 | PASS |
|  |  | equity curve | 10000.00, 10200.00, 10098.00, 10299.96 | 10000.00, 10200.00, 10098.00, 10299.96 | PASS |
| BT-02 | T1 fill 10:00 TP 12:00; T2 fill 11:00 SL 13:00; T3 fill 13:00 TP 14:00 | risk per trade (by order) | 100.00, 100.00, 101.00 | 100.00, 100.00, 101.00 | PASS |
|  |  | equity curve | 10000.00, 10200.00, 10100.00, 10302.00 | 10000.00, 10200.00, 10100.00, 10302.00 | PASS |
| BT-02b | T fill 10:00 SL 10:00; U fill 10:00 TP 11:00 | risk per trade (by order) | 100.00, 100.00 | 100.00, 100.00 | PASS |
|  |  | equity curve | 10000.00, 9900.00, 10100.00 | 10000.00, 9900.00, 10100.00 | PASS |
| BT-03 | Spread 0.08, risk 100; long entry 100 SL 98; short entry 100 SL 102 | long, close 101.00 | 0.46 R, +46.00 | 0.46 R, +46.00 | PASS |
|  |  | long, close 99.90 | -0.09 R, -9.00 | -0.09 R, -9.00 | PASS |
|  |  | short, close 99.00 | 0.46 R, +46.00 | 0.46 R, +46.00 | PASS |
| BT-04 | Long entry 100, SL 98, TP 104; candles 101.20/99.90/100.30, 104.10/100.40/103.90, 100.20/97.50/97.80 | spread 8 | 1, TP, 1 | 1, TP, 1 | PASS |
|  |  | spread 16 | 0, SL, 2 | 0, SL, 2 | PASS |
| BT-05 | R +2, -1, +2, -1, -1 one after another from 10,000 | equity curve | 10000.00, 10200.00, 10098.00, 10299.96, 10196.96, 10094.99 | 10000.00, 10200.00, 10098.00, 10299.96, 10196.96, 10094.99 | PASS |
|  |  | maximum drawdown | 0.0199 | 0.0199 | PASS |
|  |  | profit factor | 1.3094 | 1.3094 | PASS |
|  |  | expectancy | 0.2000 | 0.2000 | PASS |
|  |  | total return | 0.9499% | 0.9499% | PASS |
|  |  | win rate | 0.4000 | 0.4000 | PASS |
| BT-05b | 10,000 then 9,900 | maximum drawdown | 0.0100 | 0.0100 | PASS |
| BT-06 | +2%, -1%, -1%, +2% over 0.6 years (219 days / 365) | years | 0.6000 | 0.6000 | PASS |
|  |  | Sharpe | 0.8607 | 0.8607 | PASS |
| BT-07 | 6/10 against 3/10; 0/5 against 0/5 | 6 of 10 against 3 of 10 | z 1.3484, p 0.1775, not significant | z 1.3484, p 0.1775, not significant | PASS |
|  |  | 0 of 5 against 0 of 5 | n/a | n/a | PASS |
| BT-08 | 6 made-up orders, 50 rounds, Sharpe C - A | seed 1 twice | identical interval | identical interval | PASS |
|  |  | seed 1 against seed 2 | different | different | PASS |
|  |  | A, B and C in each round | same draw in every round | same draw in every round | PASS |
| BT-09 | 6 made-up orders, 50 rounds; C accepts only one +2R order | profit factor, C accepts one +2R order | left out 50 of 50, interval n/a | left out 50 of 50, interval n/a | PASS |
| BT-10 | Frozen baseline_b_model.json; frozen filter.average and decide | B: BULLISH_BOS, DOWN | 25857/63482, ACCEPT | 25857/63482, ACCEPT | PASS |
|  |  | B: BEARISH_CHOCH, UP | 1014/3079, REJECT | 1014/3079, REJECT | PASS |
|  |  | C: average of 0.30, 0.35, 0.40, 0.30, 0.35 | 0.3400, ACCEPT | 0.3400, ACCEPT | PASS |
|  |  | C: 0.3333333333333333 | ACCEPT | ACCEPT | PASS |
|  |  | C: the next decimal below it | REJECT | REJECT | PASS |
