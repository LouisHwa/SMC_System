# Layer 1: Calibration Report

Written by `layer1/calibration/calibrate.py`. Plan: `layer1/layer1_calibration_plan.md`. Methodology Section 3.3.1.

- **Window:** `layer1/manual/first_manual_M15_calibration.csv`, 2023-05-19 01:00:00 to 2023-06-20 23:45:00 (2,096 M15 candles), run on its own, M15 only.
- **Marks:** `layer1/manual/first_manual_M15_calibration_marks.csv`, 34 breaks and 9 order blocks.
- **Other values:** P = 5, B = 0.1, E = 276 (params.py).

**Chosen: c = 0.2, g = 0.4.**

## c (g = 0), against the marked breaks

| c | Found | Marked | Matched | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| 0.0 | 48 | 34 | 16 | 0.333 | 0.471 | 0.390 |
| 0.1 | 45 | 34 | 24 | 0.533 | 0.706 | 0.608 |
| 0.2 (chosen) | 43 | 34 | 27 | 0.628 | 0.794 | 0.701 |
| 0.3 | 42 | 34 | 24 | 0.571 | 0.706 | 0.632 |
| 0.4 | 30 | 34 | 14 | 0.467 | 0.412 | 0.437 |
| 0.5 | 25 | 34 | 14 | 0.560 | 0.412 | 0.475 |
| 0.6 | 24 | 34 | 12 | 0.500 | 0.353 | 0.414 |
| 0.7 | 23 | 34 | 11 | 0.478 | 0.324 | 0.386 |
| 0.8 | 23 | 34 | 12 | 0.522 | 0.353 | 0.421 |
| 0.9 | 22 | 34 | 8 | 0.364 | 0.235 | 0.286 |
| 1.0 | 22 | 34 | 8 | 0.364 | 0.235 | 0.286 |

## g (c = 0.2), against the marked order blocks

| g | Found | Marked | Matched | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| 0.0 | 22 | 9 | 7 | 0.318 | 0.778 | 0.452 |
| 0.1 | 20 | 9 | 7 | 0.350 | 0.778 | 0.483 |
| 0.2 | 18 | 9 | 7 | 0.389 | 0.778 | 0.519 |
| 0.3 | 17 | 9 | 6 | 0.353 | 0.667 | 0.462 |
| 0.4 (chosen) | 14 | 9 | 6 | 0.429 | 0.667 | 0.522 |
| 0.5 | 13 | 9 | 5 | 0.385 | 0.556 | 0.455 |
| 0.6 | 9 | 9 | 4 | 0.444 | 0.444 | 0.444 |
| 0.7 | 9 | 9 | 4 | 0.444 | 0.444 | 0.444 |
| 0.8 | 8 | 9 | 4 | 0.500 | 0.444 | 0.471 |
| 0.9 | 7 | 9 | 4 | 0.571 | 0.444 | 0.500 |
| 1.0 | 7 | 9 | 4 | 0.571 | 0.444 | 0.500 |

## Unmatched at c = 0.2, g = 0.4

### Breaks

| Side | Break candle | Direction | Type |
|---|---|---|---|
| marked, not found | 2023-06-01 17:00:00 | BULLISH | CHoCH |
| found, not marked | 2023-06-01 17:30:00 | BULLISH | CHoCH |
| found, not marked | 2023-06-08 06:30:00 | BULLISH | CHoCH |
| marked, not found | 2023-06-08 08:15:00 | BULLISH | CHoCH |
| found, not marked | 2023-06-08 11:30:00 | BULLISH | BOS |
| marked, not found | 2023-06-08 15:15:00 | BULLISH | BOS |
| found, not marked | 2023-06-08 15:30:00 | BULLISH | BOS |
| found, not marked | 2023-06-13 18:30:00 | BEARISH | CHoCH |
| marked, not found | 2023-06-13 21:15:00 | BEARISH | CHoCH |
| found, not marked | 2023-06-13 21:30:00 | BEARISH | BOS |
| found, not marked | 2023-06-14 05:15:00 | BULLISH | CHoCH |
| found, not marked | 2023-06-14 11:00:00 | BULLISH | BOS |
| found, not marked | 2023-06-14 15:30:00 | BULLISH | BOS |
| found, not marked | 2023-06-14 21:15:00 | BEARISH | CHoCH |
| found, not marked | 2023-06-14 23:30:00 | BEARISH | BOS |
| found, not marked | 2023-06-15 08:00:00 | BEARISH | BOS |
| found, not marked | 2023-06-15 08:45:00 | BULLISH | CHoCH |
| found, not marked | 2023-06-15 10:00:00 | BEARISH | CHoCH |
| marked, not found | 2023-06-15 10:00:00 | BEARISH | BOS |
| found, not marked | 2023-06-15 15:00:00 | BEARISH | BOS |
| marked, not found | 2023-06-15 15:15:00 | BEARISH | BOS |
| found, not marked | 2023-06-16 11:30:00 | BULLISH | BOS |
| marked, not found | 2023-06-16 12:00:00 | BULLISH | BOS |

### Order blocks

| Side | Candle k | Direction | Break candle |
|---|---|---|---|
| found, not marked | 2023-05-31 18:15:00 | BEARISH | 2023-06-01 11:30:00 |
| marked, not found | 2023-06-05 20:15:00 | BULLISH | 2023-06-05 22:15:00 |
| found, not marked | 2023-06-06 11:15:00 | BULLISH | 2023-06-06 14:30:00 |
| found, not marked | 2023-06-07 16:15:00 | BULLISH | 2023-06-07 16:45:00 |
| found, not marked | 2023-06-07 16:45:00 | BEARISH | 2023-06-07 18:30:00 |
| found, not marked | 2023-06-08 02:00:00 | BULLISH | 2023-06-08 06:30:00 |
| marked, not found | 2023-06-08 02:00:00 | BULLISH | 2023-06-08 08:15:00 |
| found, not marked | 2023-06-13 17:45:00 | BEARISH | 2023-06-13 18:30:00 |
| marked, not found | 2023-06-13 17:45:00 | BEARISH | 2023-06-13 21:15:00 |
| found, not marked | 2023-06-14 21:45:00 | BEARISH | 2023-06-14 23:30:00 |
| found, not marked | 2023-06-20 08:45:00 | BULLISH | 2023-06-20 10:30:00 |
