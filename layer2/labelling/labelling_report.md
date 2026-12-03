# Layer 2: Labelling Report

Written by `layer2/labelling/label_orders.py`. Triple-barrier labels of the filled orders of the calibrated Layer 1 run (Section 3.4.3, Algorithm 3.6). Label tests: `label_test_report.md`. All times are candle open times, server time (New York + 7).

**Result:** 237 filled orders labelled: 18 warm-up (left out), 219 in the three splits, of which 76 wins (34.7%).

## Inputs and parameters

| File | Used for |
|---|---|
| `layer1/output/orders.csv` | 442 orders, 237 filled |
| `layer1/output/zones.csv` | candle k → its break |
| `layer1/output/breaks_m15.csv` | break → origin type (BOS or CHoCH) |
| `data/interim/data_interim/XAUUSD_M15_20220701_20260930.csv` | 100,519 M15 candles, 2022-07-01 01:00:00 to 2026-09-30 23:45:00 |

- Layer 1 values of the run: c = 0.2, g = 0.4, B = 0.1, P = 5, E = 276.
- MAX_HOLD = 276 M15 candle rows from the fill candle, fill included (counted like E).
- Spread = 8 points × 0.01 = 0.08 USD. Barriers are moved against the trade by the spread and rounded to 2 decimals.
- Split by the server date of the confirmation candle: warm-up before 1 Oct 2022, train 1 Oct 2022 to 19 Jul 2025, validation 20 Jul 2025 to 23 Feb 2026, test 24 Feb 2026 to 30 Sep 2026.
- Win rate = wins ÷ filled orders.

## Per split

| Split | Filled orders | Wins | Losses | TP | SL | BOTH | VERTICAL | Win rate |
|---|---|---|---|---|---|---|---|---|
| train | 152 | 52 | 100 | 52 | 98 | 2 | 0 | 34.2% |
| validation | 32 | 16 | 16 | 16 | 16 | 0 | 0 | 50.0% |
| test | 35 | 8 | 27 | 8 | 27 | 0 | 0 | 22.9% |
| **total** | 219 | 76 | 143 | 76 | 141 | 2 | 0 | 34.7% |

Wins are TP exits plus VERTICAL exits that closed beyond the entry by more than the spread; losses are SL, BOTH and the other VERTICAL exits.

| Split | VERTICAL wins | VERTICAL losses |
|---|---|---|
| train | 0 | 0 |
| validation | 0 | 0 |
| test | 0 | 0 |

## Warm-up orders left out (18)

Confirmed before 1 Oct 2022. They are in `labels.csv` with split `warm-up` and are not counted above.

| Order | Split | k | Direction | Origin | Confirmation | Fill | Close | Exit | Label |
|---|---|---|---|---|---|---|---|---|---|
| 1 | warm-up | 2022-07-11 22:15:00 | BEARISH | BOS | 2022-07-11 22:45:00 | 2022-07-11 23:00:00 | 2022-07-12 04:00:00 | TP | 1 |
| 2 | warm-up | 2022-07-12 03:45:00 | BEARISH | BOS | 2022-07-12 04:15:00 | 2022-07-12 04:30:00 | 2022-07-12 04:30:00 | SL | 0 |
| 3 | warm-up | 2022-07-12 21:45:00 | BEARISH | CHoCH | 2022-07-12 22:30:00 | 2022-07-12 23:45:00 | 2022-07-13 14:15:00 | SL | 0 |
| 4 | warm-up | 2022-07-14 09:30:00 | BEARISH | CHoCH | 2022-07-14 16:15:00 | 2022-07-18 12:30:00 | 2022-07-18 13:30:00 | TP | 1 |
| 6 | warm-up | 2022-07-21 03:45:00 | BEARISH | BOS | 2022-07-21 04:15:00 | 2022-07-21 15:30:00 | 2022-07-21 15:30:00 | SL | 0 |
| 7 | warm-up | 2022-07-21 08:45:00 | BEARISH | BOS | 2022-07-21 09:30:00 | 2022-07-21 10:30:00 | 2022-07-21 11:45:00 | TP | 1 |
| 10 | warm-up | 2022-08-01 12:00:00 | BULLISH | BOS | 2022-08-01 12:45:00 | 2022-08-01 15:30:00 | 2022-08-02 03:30:00 | TP | 1 |
| 11 | warm-up | 2022-08-02 03:00:00 | BULLISH | BOS | 2022-08-02 03:30:00 | 2022-08-02 08:00:00 | 2022-08-02 15:15:00 | TP | 1 |
| 12 | warm-up | 2022-08-02 13:45:00 | BULLISH | BOS | 2022-08-02 15:15:00 | 2022-08-02 16:45:00 | 2022-08-02 17:00:00 | TP | 1 |
| 13 | warm-up | 2022-08-04 16:15:00 | BULLISH | CHoCH | 2022-08-04 19:00:00 | 2022-08-05 15:30:00 | 2022-08-05 15:45:00 | SL | 0 |
| 15 | warm-up | 2022-08-10 15:15:00 | BULLISH | BOS | 2022-08-10 15:45:00 | 2022-08-10 16:30:00 | 2022-08-11 05:00:00 | SL | 0 |
| 16 | warm-up | 2022-08-19 02:30:00 | BEARISH | BOS | 2022-08-19 04:30:00 | 2022-08-19 16:15:00 | 2022-08-19 16:45:00 | TP | 1 |
| 17 | warm-up | 2022-08-19 12:30:00 | BEARISH | BOS | 2022-08-19 13:15:00 | 2022-08-19 14:30:00 | 2022-08-19 15:30:00 | SL | 0 |
| 25 | warm-up | 2022-09-06 19:30:00 | BEARISH | BOS | 2022-09-06 20:00:00 | 2022-09-06 20:30:00 | 2022-09-07 03:15:00 | TP | 1 |
| 26 | warm-up | 2022-09-07 02:45:00 | BEARISH | BOS | 2022-09-07 03:30:00 | 2022-09-07 10:45:00 | 2022-09-07 12:30:00 | SL | 0 |
| 29 | warm-up | 2022-09-15 13:00:00 | BEARISH | BOS | 2022-09-15 14:00:00 | 2022-09-15 15:45:00 | 2022-09-15 17:45:00 | TP | 1 |
| 30 | warm-up | 2022-09-16 04:00:00 | BEARISH | BOS | 2022-09-16 09:30:00 | 2022-09-16 12:15:00 | 2022-09-16 17:00:00 | SL | 0 |
| 32 | warm-up | 2022-09-28 03:00:00 | BEARISH | BOS | 2022-09-28 10:00:00 | 2022-09-28 13:15:00 | 2022-09-28 15:15:00 | SL | 0 |

## TP on the fill candle ignored (28)

The fill candle reached the TP barrier, but the TP may have come before the fill, so it is not counted (Algorithm 3.6). Each order's final exit is shown.

| Order | Split | Direction | Fill | Entry | TP | Fill candle high (long) / low (short) | Close | Exit | Label |
|---|---|---|---|---|---|---|---|---|---|
| 39 | train | BULLISH | 2022-10-27 15:15:00 | 1656.52 | 1664.2 | 1665.08 | 2022-10-27 17:00:00 | TP | 1 |
| 88 | train | BULLISH | 2023-03-20 13:30:00 | 1975.47 | 1982.41 | 1984.76 | 2023-03-20 14:00:00 | TP | 1 |
| 153 | train | BEARISH | 2023-11-14 15:30:00 | 1952.52 | 1943.8 | 1941.5 | 2023-11-14 15:30:00 | SL | 0 |
| 160 | train | BEARISH | 2023-12-13 21:00:00 | 1998.4 | 1989.14 | 1981.95 | 2023-12-13 21:00:00 | SL | 0 |
| 179 | train | BULLISH | 2024-03-08 15:30:00 | 2158.05 | 2165.75 | 2185.39 | 2024-03-08 15:45:00 | TP | 1 |
| 188 | train | BULLISH | 2024-04-04 22:00:00 | 2291.47 | 2302.73 | 2304.69 | 2024-04-04 22:30:00 | SL | 0 |
| 191 | train | BULLISH | 2024-04-09 15:15:00 | 2346.23 | 2354.83 | 2357.37 | 2024-04-09 16:30:00 | TP | 1 |
| 249 | train | BULLISH | 2024-11-25 05:15:00 | 2665.35 | 2677.41 | 2694.53 | 2024-11-25 05:15:00 | SL | 0 |
| 264 | train | BULLISH | 2025-01-10 15:30:00 | 2665.26 | 2675.26 | 2676.79 | 2025-01-10 15:45:00 | TP | 1 |
| 291 | train | BULLISH | 2025-04-17 04:30:00 | 3330.2 | 3343.52 | 3348.29 | 2025-04-17 04:45:00 | SL | 0 |
| 294 | train | BULLISH | 2025-04-25 08:45:00 | 3289.77 | 3300.95 | 3309.57 | 2025-04-25 09:30:00 | TP | 1 |
| 323 | train | BEARISH | 2025-07-16 18:15:00 | 3368.84 | 3358.2 | 3346.93 | 2025-07-16 18:30:00 | BOTH | 0 |
| 334 | validation | BULLISH | 2025-09-02 10:45:00 | 3474.16 | 3482.68 | 3484.57 | 2025-09-02 13:00:00 | TP | 1 |
| 339 | validation | BULLISH | 2025-09-09 17:00:00 | 3649.82 | 3666.92 | 3674.22 | 2025-09-09 17:30:00 | SL | 0 |
| 343 | validation | BULLISH | 2025-09-23 05:00:00 | 3741.92 | 3754.26 | 3755.55 | 2025-09-23 08:30:00 | TP | 1 |
| 347 | validation | BULLISH | 2025-09-30 11:15:00 | 3829.86 | 3838.3 | 3838.42 | 2025-09-30 11:15:00 | SL | 0 |
| 358 | validation | BULLISH | 2025-10-14 08:30:00 | 4148.71 | 4165.45 | 4179.67 | 2025-10-14 08:30:00 | SL | 0 |
| 369 | validation | BULLISH | 2025-12-24 04:45:00 | 4478.59 | 4495.15 | 4512.36 | 2025-12-24 05:00:00 | SL | 0 |
| 374 | validation | BULLISH | 2026-01-07 07:30:00 | 4453.03 | 4464.37 | 4469.21 | 2026-01-07 07:45:00 | SL | 0 |
| 379 | validation | BULLISH | 2026-01-21 21:30:00 | 4766.37 | 4791.33 | 4821.16 | 2026-01-21 22:15:00 | TP | 1 |
| 381 | validation | BULLISH | 2026-01-29 17:15:00 | 5301.89 | 5345.31 | 5386.07 | 2026-01-29 17:15:00 | SL | 0 |
| 394 | test | BEARISH | 2026-03-23 14:00:00 | 4366.08 | 4333.2 | 4269.03 | 2026-03-23 14:00:00 | SL | 0 |
| 399 | test | BEARISH | 2026-05-11 16:00:00 | 4722.06 | 4707.02 | 4699.0 | 2026-05-11 16:15:00 | SL | 0 |
| 400 | test | BEARISH | 2026-05-21 20:00:00 | 4529.97 | 4514.37 | 4514.09 | 2026-05-21 20:15:00 | SL | 0 |
| 404 | test | BEARISH | 2026-05-28 17:00:00 | 4450.62 | 4431.2 | 4420.85 | 2026-05-28 17:00:00 | SL | 0 |
| 427 | test | BEARISH | 2026-07-29 21:00:00 | 4069.94 | 4058.0 | 4042.33 | 2026-07-29 21:00:00 | SL | 0 |
| 434 | test | BULLISH | 2026-08-25 04:45:00 | 4659.64 | 4670.14 | 4675.68 | 2026-08-25 05:00:00 | SL | 0 |
| 437 | test | BULLISH | 2026-09-11 15:30:00 | 4308.44 | 4328.8 | 4362.46 | 2026-09-11 15:30:00 | SL | 0 |

## Trades that close in the next split (0)

Confirmed in one split, closed in the next. Reported only; none are dropped.

None.

## Trades cut short by the end of data (0)

The data ended before 276 candle rows from the fill, so the vertical barrier is the last candle of the data.

None.
