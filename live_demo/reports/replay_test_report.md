# Live demo: Replay Test

Written by `live_demo/checks/replay_test.py`. The live code (`warm_up()` and `process()` in `live_demo/main.py`, with `features.py` and `filter.py`) run on the stored interim data instead of MT5 and Yahoo, compared with the back-test.

## 1. Test period through the live code: **PASS**

- Warm-up: 2,014 candles, 2026-01-23 01:00:00 to 2026-02-23 23:45:00 server (one month); go-live at its last candle. Test period: 156 trading days (2026-02-24 to 2026-09-30), fed one day at a time. Runtime 1.9 minutes.
- Decisions made: 57 (every new tradable order). Fills: 35. Orders decided that never filled: 22 (count only).
- The back-test's 35 filled orders compared: 35. Accepted among them: B 5 (back-test 5), C 22 (back-test 22). Differences: 0.

Compared per order: fill time; P(win) of B (exact fraction) and of C (each seed and the average, within 1e-07 of `backtest/decisions.csv`, stored to 10 decimals); the B and C decisions; exit, label, close time and R at 8 points (`backtest/config_a/trades_8.csv`, VERTICAL = max_hold).

### Record: C's tolerance

The first run used a tolerance of 1e-9 for C's P(win) and differed on 5 orders by 5.96e-9. That is one 32-bit step (2^-25 = 2.98e-8 for values between 0.25 and 0.5) in one seed, divided by the 5 seeds of the average. It comes from batch versus one-by-one scoring: the back-test scored the 35 orders as one batch, the live code scores one order at a time, and scoring the back-test's own features one at a time gives the same 5 differences. No decision changed. The tolerance was then set to 1e-7 for the average and each seed. Every order of this run whose C value differs from the back-test by more than 1e-9:

| Order | Key | P(win) C, back-test | P(win) C, replay | Difference (average) | Seeds that differ | C, back-test | C, replay |
|---|---|---|---|---|---|---|---|
| 394 | 2026-03-23 08:00:00 BEARISH | 0.3292840064 | 0.3292840004 | 6.003e-09 | seed 1: 2.982e-08 | REJECT | REJECT |
| 395 | 2026-04-02 08:15:00 BEARISH | 0.3618344128 | 0.3618344069 | 5.947e-09 | seed 5: 2.977e-08 | ACCEPT | ACCEPT |
| 418 | 2026-07-06 15:00:00 BEARISH | 0.3530804634 | 0.3530804574 | 5.951e-09 | seed 3: 2.977e-08 | ACCEPT | ACCEPT |
| 424 | 2026-07-20 14:30:00 BEARISH | 0.4068837941 | 0.4068837881 | 5.991e-09 | seed 2: 2.977e-08 | ACCEPT | ACCEPT |
| 434 | 2026-08-25 01:15:00 BULLISH | 0.3191913426 | 0.3191913366 | 5.968e-09 | seed 3: 2.984e-08 | REJECT | REJECT |

Closest P(win) of C to the 1/3 threshold among the 35: 0.3325 (2026-07-28 02:45:00 BEARISH), 0.0008 away.

| Order | Key (k time, direction) | Fill | P(win) B | P(win) C, replay | P(win) C, back-test | B | C | Outcome (exit, label, R) | Check |
|---|---|---|---|---|---|---|---|---|---|
| 387 | 2026-02-24 13:30:00 BEARISH | 2026-02-24 22:30:00 | 45968/176903 | 0.3364069581 | 0.3364069581 | REJECT | ACCEPT | TP 1 +2.00 | match |
| 388 | 2026-03-02 17:30:00 BEARISH | 2026-03-02 21:00:00 | 1014/3079 | 0.3374184191 | 0.3374184191 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 389 | 2026-03-03 16:00:00 BEARISH | 2026-03-04 03:00:00 | 11492/47423 | 0.3150642931 | 0.3150642931 | REJECT | REJECT | SL 0 -1.00 | match |
| 391 | 2026-03-18 22:30:00 BEARISH | 2026-03-19 03:00:00 | 45968/176903 | 0.3354390621 | 0.3354390621 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 394 | 2026-03-23 08:00:00 BEARISH | 2026-03-23 14:00:00 | 11492/47423 | 0.3292840004 | 0.3292840064 | REJECT | REJECT | SL 0 -1.00 | match |
| 395 | 2026-04-02 08:15:00 BEARISH | 2026-04-02 17:15:00 | 11492/47423 | 0.3618344069 | 0.3618344128 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 397 | 2026-04-30 16:00:00 BEARISH | 2026-05-01 05:15:00 | 1014/3079 | 0.3030403495 | 0.3030403495 | REJECT | REJECT | TP 1 +2.00 | match |
| 399 | 2026-05-08 22:30:00 BEARISH | 2026-05-11 16:00:00 | 45968/176903 | 0.3120949745 | 0.3120949745 | REJECT | REJECT | SL 0 -1.00 | match |
| 400 | 2026-05-21 13:00:00 BEARISH | 2026-05-21 20:00:00 | 11492/47423 | 0.3460791945 | 0.3460791945 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 402 | 2026-05-27 08:45:00 BEARISH | 2026-05-27 11:15:00 | 11492/47423 | 0.3703756869 | 0.3703756869 | REJECT | ACCEPT | TP 1 +2.00 | match |
| 404 | 2026-05-28 03:45:00 BEARISH | 2026-05-28 17:00:00 | 11492/47423 | 0.3397563934 | 0.3397563934 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 405 | 2026-06-01 15:30:00 BEARISH | 2026-06-02 06:30:00 | 11492/47423 | 0.3565558732 | 0.3565558732 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 407 | 2026-06-03 16:00:00 BEARISH | 2026-06-03 17:15:00 | 11492/47423 | 0.3224383891 | 0.3224383891 | REJECT | REJECT | TP 1 +2.00 | match |
| 408 | 2026-06-05 20:45:00 BEARISH | 2026-06-08 02:30:00 | 45968/176903 | 0.3263360441 | 0.3263360441 | REJECT | REJECT | SL 0 -1.00 | match |
| 409 | 2026-06-08 08:15:00 BEARISH | 2026-06-08 09:00:00 | 11492/47423 | 0.3403875351 | 0.3403875351 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 410 | 2026-06-12 03:45:00 BEARISH | 2026-06-12 06:15:00 | 4056/11581 | 0.3369455516 | 0.3369455516 | ACCEPT | ACCEPT | TP 1 +2.00 | match |
| 411 | 2026-06-16 15:45:00 BEARISH | 2026-06-17 04:00:00 | 1014/3079 | 0.3376111329 | 0.3376111329 | REJECT | ACCEPT | TP 1 +2.00 | match |
| 414 | 2026-06-19 01:45:00 BEARISH | 2026-06-22 04:00:00 | 45968/176903 | 0.3142863750 | 0.3142863750 | REJECT | REJECT | SL 0 -1.00 | match |
| 416 | 2026-06-24 13:30:00 BEARISH | 2026-06-26 15:45:00 | 45968/176903 | 0.3385151446 | 0.3385151446 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 418 | 2026-07-06 15:00:00 BEARISH | 2026-07-06 19:45:00 | 45968/176903 | 0.3530804574 | 0.3530804634 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 419 | 2026-07-08 17:15:00 BEARISH | 2026-07-08 19:30:00 | 11492/47423 | 0.3374411762 | 0.3374411762 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 421 | 2026-07-13 05:30:00 BEARISH | 2026-07-13 08:00:00 | 11492/47423 | 0.3227100670 | 0.3227100670 | REJECT | REJECT | SL 0 -1.00 | match |
| 422 | 2026-07-13 18:45:00 BEARISH | 2026-07-14 04:45:00 | 11492/47423 | 0.2979004562 | 0.2979004562 | REJECT | REJECT | SL 0 -1.00 | match |
| 424 | 2026-07-20 14:30:00 BEARISH | 2026-07-21 03:30:00 | 1014/3079 | 0.4068837881 | 0.4068837941 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 426 | 2026-07-24 05:15:00 BEARISH | 2026-07-24 10:00:00 | 45968/176903 | 0.3367330492 | 0.3367330492 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 427 | 2026-07-28 02:45:00 BEARISH | 2026-07-29 21:00:00 | 45968/176903 | 0.3325329304 | 0.3325329304 | REJECT | REJECT | SL 0 -1.00 | match |
| 428 | 2026-07-29 14:45:00 BEARISH | 2026-07-29 19:45:00 | 11492/47423 | 0.3655351937 | 0.3655351937 | REJECT | ACCEPT | SL 0 -1.00 | match |
| 430 | 2026-08-18 01:45:00 BULLISH | 2026-08-18 04:30:00 | 25857/63482 | 0.3442847133 | 0.3442847133 | ACCEPT | ACCEPT | SL 0 -1.00 | match |
| 434 | 2026-08-25 01:15:00 BULLISH | 2026-08-25 04:45:00 | 22984/63619 | 0.3191913366 | 0.3191913426 | ACCEPT | REJECT | SL 0 -1.00 | match |
| 436 | 2026-09-03 17:30:00 BULLISH | 2026-09-03 21:30:00 | 25857/67157 | 0.3581553638 | 0.3581553638 | ACCEPT | ACCEPT | SL 0 -1.00 | match |
| 437 | 2026-09-11 06:45:00 BULLISH | 2026-09-11 15:30:00 | 5746/16897 | 0.3324722946 | 0.3324722946 | ACCEPT | REJECT | SL 0 -1.00 | match |
| 438 | 2026-09-21 16:15:00 BEARISH | 2026-09-22 01:45:00 | 1014/3079 | 0.3241039515 | 0.3241039515 | REJECT | REJECT | SL 0 -1.00 | match |
| 439 | 2026-09-22 03:00:00 BEARISH | 2026-09-22 22:30:00 | 11492/47423 | 0.3616109610 | 0.3616109610 | REJECT | ACCEPT | TP 1 +2.00 | match |
| 440 | 2026-09-23 16:15:00 BEARISH | 2026-09-24 04:00:00 | 45968/176903 | 0.3570845664 | 0.3570845664 | REJECT | ACCEPT | TP 1 +2.00 | match |
| 442 | 2026-09-28 16:45:00 BEARISH | 2026-09-29 13:00:00 | 11492/47423 | 0.3596592665 | 0.3596592665 | REJECT | ACCEPT | SL 0 -1.00 | match |

Differences:

None.

## 2. fetch_macro() against the stored interim closes, July to September 2026: **PASS**

A live Yahoo download (`live_demo/features.py`, `fetch_macro`) of the training tickers, compared with `data/interim/data_interim/*_D1_20220701_20260930.csv`. A close matches when it is within 1e-6.

| Series | Stored rows | Yahoo rows | Matches | Mismatches | Stored only | Yahoo only | available_from differs |
|---|---|---|---|---|---|---|---|
| DXY | 64 | 64 | 64 | 0 | 0 | 0 | 0 |
| SPX | 64 | 64 | 64 | 0 | 0 | 0 | 0 |
| TNX | 64 | 64 | 64 | 0 | 0 | 0 | 0 |

Details:

None.
