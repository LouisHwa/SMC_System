# Layer 2: Baseline B Report

Written by `layer2/baseline_b/run_baseline_b.py`. Baseline B (Section 3.5.2): a categorical Naive Bayes on market structure (X1) and volume movement (X2), fitted on the train split only and scored on the validation split. The test split is not read: no feature, prediction or measure is computed on it. Tests: `baseline_b_test_report.md`. Frozen model: `baseline_b_model.json`. All times are candle open times, server time (New York + 7).

**Result:** fitted on 152 train orders. On the 32 validation orders it accepts 22 and rejects 10; accepted win rate 1/2 (0.500) against 1/2 (0.500) for all validation orders.

## Inputs and parameters

| File | Used for |
|---|---|
| `layer2/labelling/labels.csv` | train and validation rows only (184 orders): direction, origin type, label |
| `layer1/output/zones.csv` | candle k → its break candle |
| `layer1/output/breaks_m15.csv` | break candle → its move-start candle |
| `data/interim/data_interim/XAUUSD_M15_20220701_20260930.csv` | `tickvol` of 100,519 M15 candles |

- VOL_MA = 20 candle rows, each window ending at, and including, its candle. X2 = UP if the break window's average is above the move-start window's, otherwise DOWN (equal is DOWN).
- Naive Bayes: alpha = 1 (Laplace), prior learned from the train counts, no class weighting. Accept when P(win) ≥ 1/3, the break-even win rate for rr-ratio = 2. P(win) is an exact fraction.
- The move from move start to break is shorter than 20 candles in 82 of 152 train and 16 of 32 validation orders. There the two windows overlap, and X2 compares only the candles they do not share.

## Orders with fewer than 20 candles up to the move start (0)

None.

## Train: X1 × X2 combinations (152 orders)

| X1 | X2 | Orders | Wins | Losses | Win rate |
|---|---|---|---|---|---|
| BULLISH_BOS | UP | 40 | 15 | 25 | 37.5% |
| BULLISH_BOS | DOWN | 25 | 11 | 14 | 44.0% |
| BEARISH_BOS | UP | 20 | 4 | 16 | 20.0% |
| BEARISH_BOS | DOWN | 17 | 5 | 12 | 29.4% |
| BULLISH_CHOCH | UP | 14 | 5 | 9 | 35.7% |
| BULLISH_CHOCH | DOWN | 12 | 4 | 8 | 33.3% |
| BEARISH_CHOCH | UP | 13 | 5 | 8 | 38.5% |
| BEARISH_CHOCH | DOWN | 11 | 3 | 8 | 27.3% |
| **total** |  | 152 | 52 | 100 | 34.2% |

## Fitted model

Prior: P(win) = 13/38 (0.342), P(loss) = 25/38 (0.658).

Likelihoods with alpha = 1: (count + 1) ÷ (class total + 1 × number of values), with 4 values for X1 and 2 for X2.

| Value | Wins | P(value \| win) | Losses | P(value \| loss) |
|---|---|---|---|---|
| X1 = BULLISH_BOS | 26 | 27/56 | 39 | 5/13 |
| X1 = BEARISH_BOS | 9 | 5/28 | 28 | 29/104 |
| X1 = BULLISH_CHOCH | 9 | 5/28 | 17 | 9/52 |
| X1 = BEARISH_CHOCH | 8 | 9/56 | 16 | 17/104 |
| X2 = UP | 29 | 5/9 | 58 | 59/102 |
| X2 = DOWN | 23 | 4/9 | 42 | 43/102 |

### Decision table

| X1 | X2 | P(win) | Decimal | Decision |
|---|---|---|---|---|
| BULLISH_BOS | UP | 25857/67157 | 0.385 | ACCEPT |
| BULLISH_BOS | DOWN | 25857/63482 | 0.407 | ACCEPT |
| BEARISH_BOS | UP | 11492/47423 | 0.242 | REJECT |
| BEARISH_BOS | DOWN | 45968/176903 | 0.260 | REJECT |
| BULLISH_CHOCH | UP | 5746/16897 | 0.340 | ACCEPT |
| BULLISH_CHOCH | DOWN | 22984/63619 | 0.361 | ACCEPT |
| BEARISH_CHOCH | UP | 1014/3079 | 0.329 | REJECT |
| BEARISH_CHOCH | DOWN | 4056/11581 | 0.350 | ACCEPT |

## Validation (32 orders)

|  | Win | Loss | Total |
|---|---|---|---|
| Accepted | 11 | 11 | 22 |
| Rejected | 5 | 5 | 10 |
| **Total** | 16 | 16 | 32 |

| Measure | Value | From |
|---|---|---|
| Win rate of accepted orders | 1/2 (0.500) | accepted wins ÷ accepted |
| Win rate of all validation orders | 1/2 (0.500) | wins ÷ orders |
| Precision | 1/2 (0.500) | accepted wins ÷ accepted |
| Recall | 11/16 (0.688) | accepted wins ÷ all wins |
| F1 | 11/19 (0.579) | harmonic mean of precision and recall |
| AUROC | 297/512 (0.580) | share of (win, loss) pairs where the win has the higher P(win); ties count half |

### All validation orders

| Order | k | X1 | Move start | Break | ma_start | ma_break | X2 | P(win) | Decision | Label |
|---|---|---|---|---|---|---|---|---|---|---|
| 326 | 2025-07-28 16:00:00 | BEARISH_BOS | 2025-07-28 09:00:00 | 2025-07-28 16:30:00 | 1284.20 | 1702.05 | UP | 11492/47423 (0.242) | REJECT | win |
| 329 | 2025-08-12 16:30:00 | BEARISH_BOS | 2025-08-12 15:45:00 | 2025-08-12 17:00:00 | 2215.55 | 2953.15 | UP | 11492/47423 (0.242) | REJECT | loss |
| 331 | 2025-08-14 18:45:00 | BEARISH_BOS | 2025-08-14 17:30:00 | 2025-08-14 19:15:00 | 2776.45 | 3067.80 | UP | 11492/47423 (0.242) | REJECT | loss |
| 334 | 2025-09-01 19:00:00 | BULLISH_BOS | 2025-09-01 13:00:00 | 2025-09-02 04:15:00 | 2419.40 | 1607.05 | DOWN | 25857/63482 (0.407) | ACCEPT | win |
| 336 | 2025-09-03 13:30:00 | BULLISH_BOS | 2025-09-03 13:15:00 | 2025-09-03 14:00:00 | 2544.90 | 2525.50 | DOWN | 25857/63482 (0.407) | ACCEPT | loss |
| 339 | 2025-09-09 15:30:00 | BULLISH_CHOCH | 2025-09-09 09:15:00 | 2025-09-09 16:15:00 | 2768.55 | 2579.00 | DOWN | 22984/63619 (0.361) | ACCEPT | loss |
| 341 | 2025-09-16 02:45:00 | BULLISH_BOS | 2025-09-15 19:45:00 | 2025-09-16 03:45:00 | 3483.80 | 1257.05 | DOWN | 25857/63482 (0.407) | ACCEPT | win |
| 343 | 2025-09-23 01:45:00 | BULLISH_BOS | 2025-09-23 01:45:00 | 2025-09-23 04:00:00 | 1662.85 | 1493.05 | DOWN | 25857/63482 (0.407) | ACCEPT | win |
| 344 | 2025-09-23 07:45:00 | BULLISH_BOS | 2025-09-23 05:45:00 | 2025-09-23 11:30:00 | 2183.50 | 2444.95 | UP | 25857/67157 (0.385) | ACCEPT | loss |
| 346 | 2025-09-29 12:45:00 | BULLISH_BOS | 2025-09-29 10:45:00 | 2025-09-29 14:15:00 | 3029.35 | 2729.35 | DOWN | 25857/63482 (0.407) | ACCEPT | win |
| 347 | 2025-09-30 02:30:00 | BULLISH_BOS | 2025-09-30 01:15:00 | 2025-09-30 03:00:00 | 2142.10 | 1618.60 | DOWN | 25857/63482 (0.407) | ACCEPT | loss |
| 351 | 2025-10-06 09:30:00 | BULLISH_BOS | 2025-10-06 09:00:00 | 2025-10-06 11:00:00 | 2855.25 | 3171.60 | UP | 25857/67157 (0.385) | ACCEPT | win |
| 354 | 2025-10-08 02:15:00 | BULLISH_BOS | 2025-10-07 18:45:00 | 2025-10-08 02:45:00 | 4162.20 | 1914.60 | DOWN | 25857/63482 (0.407) | ACCEPT | loss |
| 355 | 2025-10-08 18:45:00 | BULLISH_BOS | 2025-10-08 16:30:00 | 2025-10-08 19:00:00 | 3316.60 | 3999.40 | UP | 25857/67157 (0.385) | ACCEPT | loss |
| 358 | 2025-10-14 05:45:00 | BULLISH_BOS | 2025-10-14 04:45:00 | 2025-10-14 06:00:00 | 2493.70 | 3138.40 | UP | 25857/67157 (0.385) | ACCEPT | loss |
| 359 | 2025-10-15 03:45:00 | BULLISH_CHOCH | 2025-10-14 09:45:00 | 2025-10-15 04:15:00 | 4142.75 | 2505.30 | DOWN | 22984/63619 (0.361) | ACCEPT | win |
| 361 | 2025-10-20 21:00:00 | BULLISH_BOS | 2025-10-20 20:30:00 | 2025-10-20 21:15:00 | 4511.55 | 4200.15 | DOWN | 25857/63482 (0.407) | ACCEPT | win |
| 362 | 2025-11-11 15:45:00 | BEARISH_CHOCH | 2025-11-11 06:00:00 | 2025-11-11 16:45:00 | 2507.75 | 2831.10 | UP | 1014/3079 (0.329) | REJECT | win |
| 364 | 2025-11-18 01:00:00 | BEARISH_BOS | 2025-11-18 01:00:00 | 2025-11-18 09:15:00 | 3309.65 | 3140.85 | DOWN | 45968/176903 (0.260) | REJECT | loss |
| 365 | 2025-11-25 10:15:00 | BEARISH_CHOCH | 2025-11-25 04:45:00 | 2025-11-25 10:45:00 | 2675.20 | 2862.10 | UP | 1014/3079 (0.329) | REJECT | win |
| 367 | 2025-12-02 07:45:00 | BEARISH_BOS | 2025-12-02 05:15:00 | 2025-12-02 12:00:00 | 3944.85 | 4109.10 | UP | 11492/47423 (0.242) | REJECT | loss |
| 368 | 2025-12-12 16:45:00 | BEARISH_CHOCH | 2025-12-12 16:45:00 | 2025-12-12 17:15:00 | 5810.65 | 6260.60 | UP | 1014/3079 (0.329) | REJECT | win |
| 369 | 2025-12-23 20:30:00 | BULLISH_BOS | 2025-12-23 17:00:00 | 2025-12-24 01:30:00 | 4881.85 | 3178.00 | DOWN | 25857/63482 (0.407) | ACCEPT | loss |
| 370 | 2025-12-26 14:45:00 | BULLISH_BOS | 2025-12-24 17:45:00 | 2025-12-26 16:15:00 | 5645.70 | 3088.00 | DOWN | 25857/63482 (0.407) | ACCEPT | win |
| 372 | 2026-01-05 16:15:00 | BULLISH_CHOCH | 2026-01-05 15:30:00 | 2026-01-05 17:00:00 | 3499.80 | 4182.55 | UP | 5746/16897 (0.340) | ACCEPT | win |
| 373 | 2026-01-06 03:15:00 | BULLISH_BOS | 2026-01-06 03:00:00 | 2026-01-06 04:00:00 | 2446.05 | 2688.40 | UP | 25857/67157 (0.385) | ACCEPT | win |
| 374 | 2026-01-06 13:00:00 | BULLISH_BOS | 2026-01-06 12:00:00 | 2026-01-06 16:30:00 | 3017.15 | 3140.85 | UP | 25857/67157 (0.385) | ACCEPT | loss |
| 377 | 2026-01-14 01:30:00 | BULLISH_CHOCH | 2026-01-13 22:30:00 | 2026-01-14 07:00:00 | 4374.75 | 3221.00 | DOWN | 22984/63619 (0.361) | ACCEPT | loss |
| 379 | 2026-01-21 01:00:00 | BULLISH_BOS | 2026-01-20 22:15:00 | 2026-01-21 01:30:00 | 4979.65 | 3652.45 | DOWN | 25857/63482 (0.407) | ACCEPT | win |
| 381 | 2026-01-28 21:15:00 | BULLISH_BOS | 2026-01-28 17:00:00 | 2026-01-28 21:45:00 | 7051.20 | 8717.15 | UP | 25857/67157 (0.385) | ACCEPT | loss |
| 383 | 2026-02-05 10:30:00 | BEARISH_BOS | 2026-02-05 10:15:00 | 2026-02-05 23:30:00 | 6143.10 | 5286.80 | DOWN | 45968/176903 (0.260) | REJECT | loss |
| 385 | 2026-02-13 23:45:00 | BEARISH_BOS | 2026-02-13 21:00:00 | 2026-02-17 15:45:00 | 4622.10 | 2641.45 | DOWN | 45968/176903 (0.260) | REJECT | win |
