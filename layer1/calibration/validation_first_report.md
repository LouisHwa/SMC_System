# Layer 1: Validation Report, First Iteration

Written by `layer1/calibration/validate.py first`. Plan: `layer1/layer1_calibration_plan.md`. Methodology Section 3.3.7.

- **Window:** `layer1/manual/second_manual_M15_validation.csv`, 2023-09-26 01:00:00 to 2023-10-27 23:45:00 (2,208 M15 candles), run on its own, M15 only.
- **Marks:** `layer1/manual/second_manual_M15_validation_first_marks.csv`, 56 breaks and 21 order blocks.
- **Values:** c = 0.2, g = 0.4, fixed from calibration. Nothing is swept or chosen here. Other values: P = 5, B = 0.1, E = 276 (params.py).
- **Also shown:** g = 0.2, for comparison only, because it was a near tie on the first window (F1 0.519 against 0.522). `params.py` stays at g = 0.4.
- **Method:** the same functions as `calibrate.py` (`load_marks`, `detect`, `score`). A break matches when the break candle, direction and type are the same; an order block when candle k and its break candle are the same.

## Calibration and validation scores

| Measure | Window | Found | Marked | Matched | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| Breaks (any g) | First (calibration) | 43 | 34 | 27 | 0.628 | 0.794 | 0.701 |
| Breaks (any g) | Second (validation) | 57 | 56 | 43 | 0.754 | 0.768 | 0.761 |
| Order blocks, g = 0.4 | First (calibration) | 14 | 9 | 6 | 0.429 | 0.667 | 0.522 |
| Order blocks, g = 0.4 | Second (validation) | 26 | 21 | 7 | 0.269 | 0.333 | 0.298 |
| Order blocks, g = 0.2 | First (calibration) | 18 | 9 | 7 | 0.389 | 0.778 | 0.519 |
| Order blocks, g = 0.2 | Second (validation) | 30 | 21 | 8 | 0.267 | 0.381 | 0.314 |

The breaks are the same at both g values, because g only affects order blocks (c = 0.2).

## g = 0.4 and g = 0.2: what changes on the second window

Every code order block found at only one of the two values.

| Code k | Code break | Direction | Found at g = | Matches a mark |
|---|---|---|---|---|
| 2023-10-02 16:30:00 | 2023-10-02 17:00:00 | BEARISH | 0.2 only | No |
| 2023-10-13 04:45:00 | 2023-10-13 07:00:00 | BULLISH | 0.2 only | No |
| 2023-10-13 06:30:00 | 2023-10-13 07:00:00 | BULLISH | 0.4 only | No |
| 2023-10-17 16:15:00 | 2023-10-17 16:45:00 | BULLISH | 0.2 only | No |
| 2023-10-18 11:45:00 | 2023-10-18 12:30:00 | BULLISH | 0.2 only | Yes |
| 2023-10-20 04:00:00 | 2023-10-20 05:15:00 | BULLISH | 0.2 only | No |

## Breaks: how the marks and the code compare

| Result | Rows | Counts as a match |
|---|---|---|
| Match | 43 | Yes |
| Same direction, code earlier | 10 | No |
| Same direction, code later | 2 | No |
| Marked only | 1 | No |
| Code only | 2 | No |
| **Total rows** | **58** | |

Marked: 55 shared + 1 marked only = 56. Code: 55 shared + 2 code only = 57.

## Breaks: every row

Rows are in time order. A marked break and a code break share a row when they are neighbours in time with the same direction. This only makes the table easier to read; the score uses exact matches.

| # | Marked candle | Marked type | Code candle | Code type | Direction | Result |
|---|---|---|---|---|---|---|
| 1 | 2023-09-27 07:00:00 | FIRST | 2023-09-27 07:00:00 | FIRST | BEARISH | Match |
| 2 | 2023-09-27 12:15:00 | BOS | 2023-09-27 12:15:00 | BOS | BEARISH | Match |
| 3 | 2023-09-28 17:30:00 | BOS | 2023-09-28 17:30:00 | BOS | BEARISH | Match |
| 4 | 2023-09-29 18:00:00 | BOS | 2023-09-29 18:00:00 | BOS | BEARISH | Match |
| 5 | 2023-09-29 20:00:00 | BOS | 2023-09-29 20:00:00 | BOS | BEARISH | Match |
| 6 | 2023-10-02 03:45:00 | BOS | 2023-10-02 03:30:00 | BOS | BEARISH | Code 1 candle earlier |
| 7 | 2023-10-02 08:30:00 | BOS | 2023-10-02 07:45:00 | BOS | BEARISH | Code 3 candles earlier |
| 8 | 2023-10-02 12:00:00 | BOS | 2023-10-02 12:00:00 | BOS | BEARISH | Match |
| 9 | 2023-10-02 17:00:00 | BOS | 2023-10-02 17:00:00 | BOS | BEARISH | Match |
| 10 | 2023-10-03 02:00:00 | BOS | 2023-10-03 02:00:00 | BOS | BEARISH | Match |
| 11 | 2023-10-03 05:15:00 | BOS | 2023-10-03 05:15:00 | BOS | BEARISH | Match |
| 12 | 2023-10-03 11:00:00 | CHoCH | 2023-10-03 11:00:00 | CHoCH | BULLISH | Match |
| 13 | 2023-10-03 16:30:00 | BOS | 2023-10-03 16:30:00 | BOS | BULLISH | Match |
| 14 | 2023-10-03 23:45:00 | CHoCH | 2023-10-03 23:45:00 | CHoCH | BEARISH | Match |
| 15 | 2023-10-04 05:30:00 | BOS | 2023-10-04 05:30:00 | BOS | BEARISH | Match |
| 16 | 2023-10-04 09:15:00 | BOS | 2023-10-04 09:15:00 | BOS | BEARISH | Match |
| 17 | 2023-10-04 14:00:00 | CHoCH | 2023-10-04 14:00:00 | CHoCH | BULLISH | Match |
| 18 | 2023-10-05 15:30:00 | CHoCH | 2023-10-05 15:30:00 | CHoCH | BEARISH | Match |
| 19 | 2023-10-06 15:30:00 | BOS | 2023-10-06 15:30:00 | BOS | BEARISH | Match |
| 20 | 2023-10-06 17:15:00 | CHoCH | 2023-10-06 17:15:00 | CHoCH | BULLISH | Match |
| 21 | 2023-10-09 01:00:00 | BOS | 2023-10-09 01:00:00 | BOS | BULLISH | Match |
| 22 | 2023-10-09 21:45:00 | BOS | 2023-10-09 21:45:00 | BOS | BULLISH | Match |
| 23 | 2023-10-10 04:15:00 | BOS | 2023-10-10 03:45:00 | BOS | BULLISH | Code 2 candles earlier |
| 24 | 2023-10-10 09:00:00 | CHoCH | 2023-10-10 09:00:00 | CHoCH | BEARISH | Match |
| 25 |  |  | 2023-10-10 15:45:00 | BOS | BEARISH | Code only |
| 26 |  |  | 2023-10-10 18:45:00 | CHoCH | BULLISH | Code only |
| 27 | 2023-10-11 10:30:00 | CHoCH | 2023-10-11 09:30:00 | BOS | BULLISH | Code 4 candles earlier, type differs |
| 28 | 2023-10-11 19:00:00 | BOS | 2023-10-11 19:00:00 | BOS | BULLISH | Match |
| 29 | 2023-10-12 04:30:00 | BOS | 2023-10-12 04:30:00 | BOS | BULLISH | Match |
| 30 | 2023-10-12 08:15:00 | BOS | 2023-10-12 08:00:00 | BOS | BULLISH | Code 1 candle earlier |
| 31 | 2023-10-12 14:30:00 | BOS | 2023-10-12 14:30:00 | BOS | BULLISH | Match |
| 32 | 2023-10-12 16:00:00 | CHoCH | 2023-10-12 16:00:00 | CHoCH | BEARISH | Match |
| 33 | 2023-10-12 20:00:00 | BOS | 2023-10-12 20:00:00 | BOS | BEARISH | Match |
| 34 | 2023-10-13 01:00:00 | BOS |  |  | BEARISH | Marked only |
| 35 | 2023-10-13 03:45:00 | CHoCH | 2023-10-13 07:00:00 | CHoCH | BULLISH | Code 13 candles later |
| 36 | 2023-10-13 17:45:00 | BOS | 2023-10-13 17:45:00 | BOS | BULLISH | Match |
| 37 | 2023-10-13 23:45:00 | BOS | 2023-10-13 23:45:00 | BOS | BULLISH | Match |
| 38 | 2023-10-16 01:00:00 | CHoCH | 2023-10-16 01:00:00 | CHoCH | BEARISH | Match |
| 39 | 2023-10-16 04:45:00 | BOS | 2023-10-16 04:45:00 | BOS | BEARISH | Match |
| 40 | 2023-10-16 08:45:00 | BOS | 2023-10-16 08:45:00 | BOS | BEARISH | Match |
| 41 | 2023-10-16 15:15:00 | CHoCH | 2023-10-16 15:15:00 | CHoCH | BULLISH | Match |
| 42 | 2023-10-17 13:00:00 | BOS | 2023-10-17 13:00:00 | BOS | BULLISH | Match |
| 43 | 2023-10-17 16:45:00 | BOS | 2023-10-17 16:45:00 | BOS | BULLISH | Match |
| 44 | 2023-10-18 04:15:00 | BOS | 2023-10-18 04:15:00 | BOS | BULLISH | Match |
| 45 | 2023-10-18 12:30:00 | BOS | 2023-10-18 12:30:00 | BOS | BULLISH | Match |
| 46 | 2023-10-18 15:00:00 | BOS | 2023-10-18 15:00:00 | BOS | BULLISH | Match |
| 47 | 2023-10-18 18:00:00 | CHoCH | 2023-10-18 18:00:00 | CHoCH | BEARISH | Match |
| 48 | 2023-10-19 20:15:00 | CHoCH | 2023-10-19 20:15:00 | CHoCH | BULLISH | Match |
| 49 | 2023-10-20 05:30:00 | BOS | 2023-10-20 05:15:00 | BOS | BULLISH | Code 1 candle earlier |
| 50 | 2023-10-20 11:15:00 | BOS | 2023-10-20 11:15:00 | BOS | BULLISH | Match |
| 51 | 2023-10-20 16:45:00 | BOS | 2023-10-20 16:45:00 | BOS | BULLISH | Match |
| 52 | 2023-10-23 01:00:00 | CHoCH | 2023-10-23 02:45:00 | CHoCH | BEARISH | Code 7 candles later |
| 53 | 2023-10-24 14:00:00 | BOS | 2023-10-24 13:30:00 | BOS | BEARISH | Code 2 candles earlier |
| 54 | 2023-10-25 16:45:00 | CHoCH | 2023-10-25 16:45:00 | CHoCH | BULLISH | Match |
| 55 | 2023-10-26 07:30:00 | BOS | 2023-10-26 07:00:00 | BOS | BULLISH | Code 2 candles earlier |
| 56 | 2023-10-26 11:30:00 | BOS | 2023-10-26 10:45:00 | BOS | BULLISH | Code 3 candles earlier |
| 57 | 2023-10-26 15:30:00 | CHoCH | 2023-10-26 15:15:00 | CHoCH | BEARISH | Code 1 candle earlier |
| 58 | 2023-10-27 20:30:00 | CHoCH | 2023-10-27 20:30:00 | CHoCH | BULLISH | Match |

## Order blocks at g = 0.4: how the marks and the code compare

`validation_first_ob_selection_report.md` explains each choice at g = 0.4.

| Result | Rows | Counts as a match |
|---|---|---|
| Match | 7 | Yes |
| Same break, different k | 6 | No |
| Same k, different break candle | 4 | No |
| Marked only | 4 | No |
| Code only | 9 | No |
| **Total rows** | **30** | |

Marked: 17 shared + 4 marked only = 21. Code: 17 shared + 9 code only = 26.

### Every row at g = 0.4

Rows are in order of break candle. A marked and a code order block share a row when they have the same break candle or the same candle k.

| # | Marked k | Marked break | Code k | Code break | Direction | Result |
|---|---|---|---|---|---|---|
| 1 | 2023-09-27 11:45:00 | 2023-09-27 12:15:00 |  |  | BEARISH | Marked only (code has this break, no order block) |
| 2 | 2023-09-27 18:45:00 | 2023-09-28 17:30:00 | 2023-09-28 17:00:00 | 2023-09-28 17:30:00 | BEARISH | Same break, different k |
| 3 |  |  | 2023-09-29 17:30:00 | 2023-09-29 18:00:00 | BEARISH | Code only (break marked, no order block marked) |
| 4 | 2023-10-02 11:15:00 | 2023-10-02 12:00:00 | 2023-10-02 11:15:00 | 2023-10-02 12:00:00 | BEARISH | Match |
| 5 | 2023-10-02 21:00:00 | 2023-10-03 02:00:00 | 2023-10-03 01:45:00 | 2023-10-03 02:00:00 | BEARISH | Same break, different k |
| 6 |  |  | 2023-10-03 04:30:00 | 2023-10-03 05:15:00 | BEARISH | Code only (break marked, no order block marked) |
| 7 |  |  | 2023-10-04 13:30:00 | 2023-10-04 14:00:00 | BULLISH | Code only (break marked, no order block marked) |
| 8 |  |  | 2023-10-05 14:45:00 | 2023-10-05 15:30:00 | BEARISH | Code only (break marked, no order block marked) |
| 9 | 2023-10-06 17:45:00 | 2023-10-09 01:00:00 | 2023-10-06 23:00:00 | 2023-10-09 01:00:00 | BULLISH | Same break, different k |
| 10 | 2023-10-09 16:45:00 | 2023-10-09 21:45:00 | 2023-10-09 16:45:00 | 2023-10-09 21:45:00 | BULLISH | Match |
| 11 | 2023-10-11 09:15:00 | 2023-10-11 10:30:00 | 2023-10-11 09:15:00 | 2023-10-11 09:30:00 | BULLISH | Same k, different break candle |
| 12 |  |  | 2023-10-12 07:15:00 | 2023-10-12 08:00:00 | BULLISH | Code only (this break candle is not marked) |
| 13 | 2023-10-12 15:15:00 | 2023-10-12 16:00:00 | 2023-10-12 15:15:00 | 2023-10-12 16:00:00 | BEARISH | Match |
| 14 |  |  | 2023-10-13 06:30:00 | 2023-10-13 07:00:00 | BULLISH | Code only (this break candle is not marked) |
| 15 | 2023-10-13 12:00:00 | 2023-10-13 17:45:00 |  |  | BULLISH | Marked only (code has this break, no order block) |
| 16 |  |  | 2023-10-13 23:45:00 | 2023-10-16 01:00:00 | BEARISH | Code only (break marked, no order block marked) |
| 17 | 2023-10-16 11:45:00 | 2023-10-16 15:15:00 | 2023-10-16 11:45:00 | 2023-10-16 15:15:00 | BULLISH | Match |
| 18 | 2023-10-17 11:45:00 | 2023-10-17 13:00:00 | 2023-10-17 09:30:00 | 2023-10-17 13:00:00 | BULLISH | Same break, different k |
| 19 | 2023-10-17 21:30:00 | 2023-10-18 04:15:00 | 2023-10-17 21:30:00 | 2023-10-18 04:15:00 | BULLISH | Match |
| 20 | 2023-10-18 11:45:00 | 2023-10-18 12:30:00 |  |  | BULLISH | Marked only (code has this break, no order block) |
| 21 | 2023-10-19 17:45:00 | 2023-10-19 20:15:00 | 2023-10-19 17:45:00 | 2023-10-19 20:15:00 | BULLISH | Match |
| 22 | 2023-10-20 04:00:00 | 2023-10-20 05:30:00 |  |  | BULLISH | Marked only (code does not have this break candle) |
| 23 | 2023-10-20 09:30:00 | 2023-10-20 11:15:00 | 2023-10-20 09:30:00 | 2023-10-20 11:15:00 | BULLISH | Match |
| 24 |  |  | 2023-10-20 16:15:00 | 2023-10-20 16:45:00 | BULLISH | Code only (break marked, no order block marked) |
| 25 | 2023-10-20 19:15:00 | 2023-10-23 01:00:00 | 2023-10-20 19:15:00 | 2023-10-23 02:45:00 | BEARISH | Same k, different break candle |
| 26 |  |  | 2023-10-24 11:45:00 | 2023-10-24 13:30:00 | BEARISH | Code only (this break candle is not marked) |
| 27 | 2023-10-24 18:00:00 | 2023-10-25 16:45:00 | 2023-10-25 12:45:00 | 2023-10-25 16:45:00 | BULLISH | Same break, different k |
| 28 | 2023-10-25 23:30:00 | 2023-10-26 07:30:00 | 2023-10-25 23:30:00 | 2023-10-26 07:00:00 | BULLISH | Same k, different break candle |
| 29 | 2023-10-26 13:00:00 | 2023-10-26 15:30:00 | 2023-10-26 13:00:00 | 2023-10-26 15:15:00 | BEARISH | Same k, different break candle |
| 30 | 2023-10-27 19:15:00 | 2023-10-27 20:30:00 | 2023-10-26 17:15:00 | 2023-10-27 20:30:00 | BULLISH | Same break, different k |

## Order blocks at g = 0.2: how the marks and the code compare

| Result | Rows | Counts as a match |
|---|---|---|
| Match | 8 | Yes |
| Same break, different k | 6 | No |
| Same k, different break candle | 5 | No |
| Marked only | 2 | No |
| Code only | 11 | No |
| **Total rows** | **32** | |

Marked: 19 shared + 2 marked only = 21. Code: 19 shared + 11 code only = 30.

### Every row at g = 0.2

Rows are in order of break candle. A marked and a code order block share a row when they have the same break candle or the same candle k.

| # | Marked k | Marked break | Code k | Code break | Direction | Result |
|---|---|---|---|---|---|---|
| 1 | 2023-09-27 11:45:00 | 2023-09-27 12:15:00 |  |  | BEARISH | Marked only (code has this break, no order block) |
| 2 | 2023-09-27 18:45:00 | 2023-09-28 17:30:00 | 2023-09-28 17:00:00 | 2023-09-28 17:30:00 | BEARISH | Same break, different k |
| 3 |  |  | 2023-09-29 17:30:00 | 2023-09-29 18:00:00 | BEARISH | Code only (break marked, no order block marked) |
| 4 | 2023-10-02 11:15:00 | 2023-10-02 12:00:00 | 2023-10-02 11:15:00 | 2023-10-02 12:00:00 | BEARISH | Match |
| 5 |  |  | 2023-10-02 16:30:00 | 2023-10-02 17:00:00 | BEARISH | Code only (break marked, no order block marked) |
| 6 | 2023-10-02 21:00:00 | 2023-10-03 02:00:00 | 2023-10-03 01:45:00 | 2023-10-03 02:00:00 | BEARISH | Same break, different k |
| 7 |  |  | 2023-10-03 04:30:00 | 2023-10-03 05:15:00 | BEARISH | Code only (break marked, no order block marked) |
| 8 |  |  | 2023-10-04 13:30:00 | 2023-10-04 14:00:00 | BULLISH | Code only (break marked, no order block marked) |
| 9 |  |  | 2023-10-05 14:45:00 | 2023-10-05 15:30:00 | BEARISH | Code only (break marked, no order block marked) |
| 10 | 2023-10-06 17:45:00 | 2023-10-09 01:00:00 | 2023-10-06 23:00:00 | 2023-10-09 01:00:00 | BULLISH | Same break, different k |
| 11 | 2023-10-09 16:45:00 | 2023-10-09 21:45:00 | 2023-10-09 16:45:00 | 2023-10-09 21:45:00 | BULLISH | Match |
| 12 | 2023-10-11 09:15:00 | 2023-10-11 10:30:00 | 2023-10-11 09:15:00 | 2023-10-11 09:30:00 | BULLISH | Same k, different break candle |
| 13 |  |  | 2023-10-12 07:15:00 | 2023-10-12 08:00:00 | BULLISH | Code only (this break candle is not marked) |
| 14 | 2023-10-12 15:15:00 | 2023-10-12 16:00:00 | 2023-10-12 15:15:00 | 2023-10-12 16:00:00 | BEARISH | Match |
| 15 |  |  | 2023-10-13 04:45:00 | 2023-10-13 07:00:00 | BULLISH | Code only (this break candle is not marked) |
| 16 | 2023-10-13 12:00:00 | 2023-10-13 17:45:00 |  |  | BULLISH | Marked only (code has this break, no order block) |
| 17 |  |  | 2023-10-13 23:45:00 | 2023-10-16 01:00:00 | BEARISH | Code only (break marked, no order block marked) |
| 18 | 2023-10-16 11:45:00 | 2023-10-16 15:15:00 | 2023-10-16 11:45:00 | 2023-10-16 15:15:00 | BULLISH | Match |
| 19 | 2023-10-17 11:45:00 | 2023-10-17 13:00:00 | 2023-10-17 09:30:00 | 2023-10-17 13:00:00 | BULLISH | Same break, different k |
| 20 |  |  | 2023-10-17 16:15:00 | 2023-10-17 16:45:00 | BULLISH | Code only (break marked, no order block marked) |
| 21 | 2023-10-17 21:30:00 | 2023-10-18 04:15:00 | 2023-10-17 21:30:00 | 2023-10-18 04:15:00 | BULLISH | Match |
| 22 | 2023-10-18 11:45:00 | 2023-10-18 12:30:00 | 2023-10-18 11:45:00 | 2023-10-18 12:30:00 | BULLISH | Match |
| 23 | 2023-10-19 17:45:00 | 2023-10-19 20:15:00 | 2023-10-19 17:45:00 | 2023-10-19 20:15:00 | BULLISH | Match |
| 24 | 2023-10-20 04:00:00 | 2023-10-20 05:30:00 | 2023-10-20 04:00:00 | 2023-10-20 05:15:00 | BULLISH | Same k, different break candle |
| 25 | 2023-10-20 09:30:00 | 2023-10-20 11:15:00 | 2023-10-20 09:30:00 | 2023-10-20 11:15:00 | BULLISH | Match |
| 26 |  |  | 2023-10-20 16:15:00 | 2023-10-20 16:45:00 | BULLISH | Code only (break marked, no order block marked) |
| 27 | 2023-10-20 19:15:00 | 2023-10-23 01:00:00 | 2023-10-20 19:15:00 | 2023-10-23 02:45:00 | BEARISH | Same k, different break candle |
| 28 |  |  | 2023-10-24 11:45:00 | 2023-10-24 13:30:00 | BEARISH | Code only (this break candle is not marked) |
| 29 | 2023-10-24 18:00:00 | 2023-10-25 16:45:00 | 2023-10-25 12:45:00 | 2023-10-25 16:45:00 | BULLISH | Same break, different k |
| 30 | 2023-10-25 23:30:00 | 2023-10-26 07:30:00 | 2023-10-25 23:30:00 | 2023-10-26 07:00:00 | BULLISH | Same k, different break candle |
| 31 | 2023-10-26 13:00:00 | 2023-10-26 15:30:00 | 2023-10-26 13:00:00 | 2023-10-26 15:15:00 | BEARISH | Same k, different break candle |
| 32 | 2023-10-27 19:15:00 | 2023-10-27 20:30:00 | 2023-10-26 17:15:00 | 2023-10-27 20:30:00 | BULLISH | Same break, different k |
