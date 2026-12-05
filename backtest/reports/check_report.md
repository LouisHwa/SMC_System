# Back-test: Check Report

Written by `backtest/run_backtest.py` (test split). All times are candle open times, server time (New York + 7).

## 1. Glue check (train and validation, before the test split is read)

The joins of `test_features.py` rebuilt 184 train and validation rows and compared them with `layer2/bilstm_features/bilstm_features.csv` (all 128 columns) and `layer2/baseline_b/features.csv` (X1, X2, ma_start, ma_break).

**Result: PASS, every value matches.**

## 2. History of the 35 test orders

None.

## 3. Built-in check (A at 8 points against labels.csv)

A gives 8 wins and 27 losses (required: 8 and 27).

**Result: PASS.**

| Order | Label (labels.csv) | Label (back-test) | Exit (labels.csv) | Exit (back-test) | Close (labels.csv) | Close (back-test) | Check |
|---|---|---|---|---|---|---|---|
| 387 | 1 | 1 | TP | TP | 2026-02-24 23:00:00 | 2026-02-24 23:00:00 | match |
| 388 | 0 | 0 | SL | SL | 2026-03-03 02:15:00 | 2026-03-03 02:15:00 | match |
| 389 | 0 | 0 | SL | SL | 2026-03-04 03:45:00 | 2026-03-04 03:45:00 | match |
| 391 | 0 | 0 | SL | SL | 2026-03-19 04:30:00 | 2026-03-19 04:30:00 | match |
| 394 | 0 | 0 | SL | SL | 2026-03-23 14:00:00 | 2026-03-23 14:00:00 | match |
| 395 | 0 | 0 | SL | SL | 2026-04-02 17:30:00 | 2026-04-02 17:30:00 | match |
| 397 | 1 | 1 | TP | TP | 2026-05-01 07:45:00 | 2026-05-01 07:45:00 | match |
| 399 | 0 | 0 | SL | SL | 2026-05-11 16:15:00 | 2026-05-11 16:15:00 | match |
| 400 | 0 | 0 | SL | SL | 2026-05-21 20:15:00 | 2026-05-21 20:15:00 | match |
| 402 | 1 | 1 | TP | TP | 2026-05-27 13:30:00 | 2026-05-27 13:30:00 | match |
| 404 | 0 | 0 | SL | SL | 2026-05-28 17:00:00 | 2026-05-28 17:00:00 | match |
| 405 | 0 | 0 | SL | SL | 2026-06-02 07:30:00 | 2026-06-02 07:30:00 | match |
| 407 | 1 | 1 | TP | TP | 2026-06-03 18:30:00 | 2026-06-03 18:30:00 | match |
| 408 | 0 | 0 | SL | SL | 2026-06-08 02:45:00 | 2026-06-08 02:45:00 | match |
| 409 | 0 | 0 | SL | SL | 2026-06-08 10:15:00 | 2026-06-08 10:15:00 | match |
| 410 | 1 | 1 | TP | TP | 2026-06-12 08:30:00 | 2026-06-12 08:30:00 | match |
| 411 | 1 | 1 | TP | TP | 2026-06-17 05:45:00 | 2026-06-17 05:45:00 | match |
| 414 | 0 | 0 | SL | SL | 2026-06-22 04:00:00 | 2026-06-22 04:00:00 | match |
| 416 | 0 | 0 | SL | SL | 2026-06-26 16:45:00 | 2026-06-26 16:45:00 | match |
| 418 | 0 | 0 | SL | SL | 2026-07-06 20:45:00 | 2026-07-06 20:45:00 | match |
| 419 | 0 | 0 | SL | SL | 2026-07-08 20:00:00 | 2026-07-08 20:00:00 | match |
| 421 | 0 | 0 | SL | SL | 2026-07-13 11:15:00 | 2026-07-13 11:15:00 | match |
| 422 | 0 | 0 | SL | SL | 2026-07-14 05:15:00 | 2026-07-14 05:15:00 | match |
| 424 | 0 | 0 | SL | SL | 2026-07-21 05:30:00 | 2026-07-21 05:30:00 | match |
| 426 | 0 | 0 | SL | SL | 2026-07-24 10:15:00 | 2026-07-24 10:15:00 | match |
| 427 | 0 | 0 | SL | SL | 2026-07-29 21:00:00 | 2026-07-29 21:00:00 | match |
| 428 | 0 | 0 | SL | SL | 2026-07-29 20:00:00 | 2026-07-29 20:00:00 | match |
| 430 | 0 | 0 | SL | SL | 2026-08-18 04:45:00 | 2026-08-18 04:45:00 | match |
| 434 | 0 | 0 | SL | SL | 2026-08-25 05:00:00 | 2026-08-25 05:00:00 | match |
| 436 | 0 | 0 | SL | SL | 2026-09-04 09:30:00 | 2026-09-04 09:30:00 | match |
| 437 | 0 | 0 | SL | SL | 2026-09-11 15:30:00 | 2026-09-11 15:30:00 | match |
| 438 | 0 | 0 | SL | SL | 2026-09-22 03:00:00 | 2026-09-22 03:00:00 | match |
| 439 | 1 | 1 | TP | TP | 2026-09-23 04:15:00 | 2026-09-23 04:15:00 | match |
| 440 | 1 | 1 | TP | TP | 2026-09-24 05:00:00 | 2026-09-24 05:00:00 | match |
| 442 | 0 | 0 | SL | SL | 2026-09-29 16:30:00 | 2026-09-29 16:30:00 | match |

## 4. Bootstrap rounds left out (10,000 rounds, seed 1, 8 points)

A round is left out of a measure when that measure is undefined for C or for the baseline in that round (Sharpe: fewer than 2 trades or no spread of returns; profit factor: no losing trade).

| Comparison | Measure | Rounds left out | Rounds used |
|---|---|---|---|
| C vs A | Sharpe | 15 | 9985 |
| C vs A | Maximum drawdown | 0 | 10000 |
| C vs A | Profit factor | 0 | 10000 |
| C vs B | Sharpe | 3790 | 6210 |
| C vs B | Maximum drawdown | 0 | 10000 |
| C vs B | Profit factor | 150 | 9850 |

