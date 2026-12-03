# Layer 2: Bi-LSTM Features Report

Written by `layer2/bilstm_features/run_bilstm_features.py`. Bi-LSTM features (Section 3.4.3) for the train and validation orders. The test split is not read: its features are built once, at the back-test, with this frozen code and `normalisation.json`. Tests: `bilstm_features_test_report.md`. All times are server time (New York + 7).

**Result:** 184 orders, each with a 20 × 3 sequence and 4 static features; 0 without 21 closes of history; 0 missing values; 23 whose three series do not share the same dates.

## Inputs and parameters

| File | Used for |
|---|---|
| `layer2/labelling/labels.csv` | train and validation rows only (184 orders): direction, origin type, k, confirmation candle, label |
| `layer2/baseline_b/features.csv` | X2 of each order |
| `layer1/output/zones.csv` | high(k) and low(k) (the zone's top and bottom) |
| `data/interim/data_interim/DXY_D1_20220701_20260930.csv` | 1,067 daily closes of DXY with their available_from |
| `data/interim/data_interim/SPX_D1_20220701_20260930.csv` | 1,066 daily closes of SPX with their available_from |
| `data/interim/data_interim/TNX_D1_20220701_20260930.csv` | 1,066 daily closes of TNX with their available_from |
| `data/interim/data_interim/XAUUSD_M15_20220701_20260930.csv` | 100,519 M15 candles: high, low and close for ATR14 |

- Sequence: for each series separately, its own daily closes (interim data, after I5) whose available_from is at or before the open of the confirmation candle (the as-of rule of I6); the last 21 of them. Nothing known after that open is read.
- 20 steps, oldest first (`_01` to `_20`): DXY and SPX in % ((today ÷ yesterday − 1) × 100), TNX in yield points (today − yesterday). Each series keeps its own trading dates.
- Static: direction (1 bullish), origin (1 CHoCH), x2 (1 UP), zone_size_atr = (high(k) − low(k)) ÷ ATR14(k), with Layer 1's own `update_atr` (Wilder smoothing from the first candle of the data).
- Normalisation: z-score with the mean and population std (divide by n) of the train split only; one per sequence channel, pooled over every step of every train order; binaries not scaled. Values are written to 6 decimals.

## Orders per split

| Split | Orders | Earliest first close of a sequence |
|---|---|---|
| train | 152 | 2022-09-21 |
| validation | 32 | 2025-06-26 |

## Orders without 21 closes of history (0)

None.

## Missing values (0)

None.

## Values before scaling

Sequence channels pool every step of every order in the split; zone_size_atr has one value per order.

| Channel | Split | Values | Mean | Std | Min | Max |
|---|---|---|---|---|---|---|
| dxy | train | 3040 | -0.015699 | 0.490432 | -2.116693 | 1.652451 |
| dxy | validation | 640 | -0.006687 | 0.357828 | -1.339594 | 1.041349 |
| spx | train | 3040 | 0.070394 | 1.034164 | -5.974961 | 9.515388 |
| spx | validation | 640 | 0.075190 | 0.642290 | -2.711167 | 1.969580 |
| tnx | train | 3040 | 0.002255 | 0.066972 | -0.322000 | 0.198000 |
| tnx | validation | 640 | 0.000123 | 0.036053 | -0.140000 | 0.079000 |
| zone_size_atr | train | 152 | 0.995623 | 0.428856 | 0.211585 | 2.753170 |
| zone_size_atr | validation | 32 | 0.865868 | 0.425374 | 0.421490 | 2.290949 |

## Fitted normalisation (train only)

| Channel | Values | Mean | Std |
|---|---|---|---|
| dxy | 3040 | -0.015699 | 0.490432 |
| spx | 3040 | 0.070394 | 1.034164 |
| tnx | 3040 | 0.002255 | 0.066972 |
| zone_size_atr | 152 | 0.995623 | 0.428856 |

## Last step equal to 0, per series

Orders whose last step (`_20`) is exactly 0, that is, whose last two closes are equal.

| Split | Orders | DXY | SPX | TNX |
|---|---|---|---|---|
| train | 152 | 4 | 0 | 0 |
| validation | 32 | 0 | 0 | 2 |

## Orders whose series do not share the same dates (23)

A step is mismatched when its start and end dates are not the same for DXY, SPX and TNX, because one series has no close on a date the others have (a holiday), or because the confirmation comes after one series' close is known but before another's. Reported only; nothing is dropped. The last three columns are the date of each series' last close in the sequence.

| Order | Split | Confirmation | Mismatched steps | DXY last close | SPX last close | TNX last close |
|---|---|---|---|---|---|---|
| 48 | train | 2022-11-25 20:30:00 | 20 | 2022-11-25 | 2022-11-25 | 2022-11-23 |
| 125 | train | 2023-08-10 23:45:00 | 20 | 2023-08-09 | 2023-08-10 | 2023-08-10 |
| 186 | train | 2024-04-02 23:45:00 | 20 | 2024-04-01 | 2024-04-02 | 2024-04-02 |
| 250 | train | 2024-11-22 23:30:00 | 20 | 2024-11-21 | 2024-11-22 | 2024-11-22 |
| 264 | train | 2025-01-10 10:30:00 | 20 | 2025-01-09 | 2025-01-08 | 2025-01-08 |
| 266 | train | 2025-01-16 11:30:00 | 17 | 2025-01-15 | 2025-01-15 | 2025-01-15 |
| 269 | train | 2025-01-27 11:00:00 | 11 | 2025-01-24 | 2025-01-24 | 2025-01-24 |
| 271 | train | 2025-01-31 09:30:00 | 7 | 2025-01-30 | 2025-01-30 | 2025-01-30 |
| 279 | train | 2025-03-06 11:30:00 | 20 | 2025-03-04 | 2025-03-05 | 2025-03-05 |
| 280 | train | 2025-03-10 20:30:00 | 19 | 2025-03-07 | 2025-03-07 | 2025-03-07 |
| 281 | train | 2025-03-13 23:45:00 | 20 | 2025-03-12 | 2025-03-13 | 2025-03-13 |
| 282 | train | 2025-03-14 12:15:00 | 15 | 2025-03-13 | 2025-03-13 | 2025-03-13 |
| 284 | train | 2025-03-19 08:45:00 | 12 | 2025-03-18 | 2025-03-18 | 2025-03-18 |
| 286 | train | 2025-03-20 07:30:00 | 11 | 2025-03-19 | 2025-03-19 | 2025-03-19 |
| 289 | train | 2025-03-28 09:00:00 | 5 | 2025-03-27 | 2025-03-27 | 2025-03-27 |
| 304 | train | 2025-05-29 02:00:00 | 19 | 2025-05-28 | 2025-05-28 | 2025-05-28 |
| 306 | train | 2025-06-03 16:45:00 | 16 | 2025-06-02 | 2025-06-02 | 2025-06-02 |
| 308 | train | 2025-06-06 22:15:00 | 20 | 2025-06-05 | 2025-06-05 | 2025-06-06 |
| 309 | train | 2025-06-09 03:30:00 | 12 | 2025-06-06 | 2025-06-06 | 2025-06-06 |
| 311 | train | 2025-06-17 11:45:00 | 6 | 2025-06-16 | 2025-06-16 | 2025-06-16 |
| 312 | train | 2025-06-20 08:45:00 | 4 | 2025-06-18 | 2025-06-18 | 2025-06-18 |
| 381 | validation | 2026-01-28 22:00:00 | 20 | 2026-01-27 | 2026-01-27 | 2026-01-28 |
| 383 | validation | 2026-02-05 23:30:00 | 20 | 2026-02-04 | 2026-02-05 | 2026-02-05 |
