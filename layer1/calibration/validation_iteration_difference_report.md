# Layer 1: Validation Marks, First and Second Iteration

Written by `layer1/calibration/validation_iteration_difference.py`. Scores: `validation_first_report.md`, `validation_second_report.md`.

- **Window:** the second window, at c = 0.2, g = 0.4, B = 0.1, P = 5. The code and its values are the same in both iterations; only the marks differ.
- **First iteration:** marked without the code's output, so it is the blind result.
- **Second iteration:** the first marks re-checked against rules S1 to S8 and O1 to O5, after the first score and after the code's marks for this window were available. It is not blind.

## Scores

| Measure | First: found | Marked | Matched | F1 | Second: found | Marked | Matched | F1 | F1 change |
|---|---|---|---|---|---|---|---|---|---|
| Breaks (any g) | 57 | 56 | 43 | 0.761 | 57 | 55 | 45 | 0.804 | +0.043 |
| Order blocks, g = 0.4 | 26 | 21 | 7 | 0.298 | 26 | 20 | 12 | 0.522 | +0.224 |
| Order blocks, g = 0.2 (comparison only) | 30 | 21 | 8 | 0.314 | 30 | 20 | 13 | 0.520 | +0.206 |

## Order block marks that changed

| Break | First: k | Second: k | The first mark against the rules | The second mark against the rules |
|---|---|---|---|---|
| 09-28 17:30 bearish | 09-27 18:45 | 09-28 17:00 | before the move start (O3) | passes O1 to O5 |
| 10-09 01:00 bullish | 10-06 17:45 | 10-06 23:00 | before the move start (O3) | passes O1 to O5 |
| 10-13 17:45 bullish | 10-13 12:00 | removed | before the move start (O3) | mark removed; no candle of this move passes O1 to O5 |
| 10-17 13:00 bullish | 10-17 11:45 | 10-17 09:30 | passes O1 to O4, but 10-17 09:30 also passes and is earlier (O5) | passes O1 to O5 |
| 10-23 01:00 → 10-23 02:45 bearish | 10-20 19:15 | 10-20 19:15 | k unchanged; 10-23 01:00 is not a break (see below) | passes O1 to O5 |
| 10-27 20:30 bullish | 10-27 19:15 | 10-26 17:15 | passes O1 to O4, but 10-26 17:15 also passes and is earlier (O5) | passes O1 to O5 |

## Break marks that changed

| Iteration | Candle | Close | Level before the candle | Close past the level | Against S3, S7, S8 |
|---|---|---|---|---|---|
| First (removed) | 10-13 01:00 bearish | 1869.65 | SL 1867.90 | -1.23 × ATR | The close does not pass SL: not a break (S3) |
| First (removed) | 10-13 03:45 bullish | 1872.57 | SH 1873.69 | -0.84 × ATR | The close does not pass SH: not a break (S3) |
| First (removed) | 10-23 01:00 bearish | 1975.65 | SL 1973.30 | -0.80 × ATR | The close does not pass SL: not a break (S3) |
| First (removed) | 10-24 14:00 bearish | 1958.73 | SL 1960.99 | +0.98 × ATR | Not a rule error: the old SL is first closed past by C at 10-24 13:30; this mark waits for a clearer close |
| Second (added) | 10-13 07:00 bullish | 1874.38 | SH 1873.69 | +0.64 × ATR | The first close past SH by at least C (S3) |
| Second (added) | 10-23 02:45 bearish | 1971.60 | SL 1973.30 | +0.52 × ATR | The first close past SL by at least C (S3) |
| Second (added) | 10-24 13:45 bearish | 1961.84 | SL 1963.80 | +0.88 × ATR | Not a rule error: the old SL is first closed past by C at 10-24 13:30; this mark waits for a clearer close |

## Causes of the first iteration's order block mismatches

The first iteration has 30 order block rows at g = 0.4: 7 match and 23 do not.

| Cause | Rows | After the second iteration |
|---|---|---|
| Marking error, corrected | 6 | Corrected |
| Valid order block not marked | 7 | Remains |
| Marked gap below G | 5 | Remains |
| Break on a different candle | 5 | Remains |
| **Total** | **23** | |

## Every mismatch

| # | Marked k | Marked break | Code k | Code break | Direction | Cause | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | 09-27 18:45 | 09-28 17:30 | 09-28 17:00 | 09-28 17:30 | bearish | Marking error, corrected | marked k: before the move start (O3) |
| 2 | 10-06 17:45 | 10-09 01:00 | 10-06 23:00 | 10-09 01:00 | bullish | Marking error, corrected | marked k: before the move start (O3) |
| 3 | 10-13 12:00 | 10-13 17:45 |  |  | bullish | Marking error, corrected | marked k: before the move start (O3) |
| 4 | 10-17 11:45 | 10-17 13:00 | 10-17 09:30 | 10-17 13:00 | bullish | Marking error, corrected | marked k: passes O1 to O4, but 10-17 09:30 also passes and is earlier (O5) |
| 5 | 10-20 19:15 | 10-23 01:00 | 10-20 19:15 | 10-23 02:45 | bearish | Marking error, corrected | k is right; the marked break 10-23 01:00 is a wick (S3), see the break table |
| 6 | 10-27 19:15 | 10-27 20:30 | 10-26 17:15 | 10-27 20:30 | bullish | Marking error, corrected | marked k: passes O1 to O4, but 10-26 17:15 also passes and is earlier (O5) |
| 7 |  |  | 09-29 17:30 | 09-29 18:00 | bearish | Valid order block not marked | code k: passes O1 to O5, gap 0.73 × ATR |
| 8 |  |  | 10-03 04:30 | 10-03 05:15 | bearish | Valid order block not marked | code k: passes O1 to O5, gap 1.28 × ATR |
| 9 |  |  | 10-04 13:30 | 10-04 14:00 | bullish | Valid order block not marked | code k: passes O1 to O5, gap 0.62 × ATR |
| 10 |  |  | 10-05 14:45 | 10-05 15:30 | bearish | Valid order block not marked | code k: passes O1 to O5, gap 1.00 × ATR |
| 11 |  |  | 10-13 06:30 | 10-13 07:00 | bullish | Valid order block not marked | code k: passes O1 to O5, gap 0.45 × ATR |
| 12 |  |  | 10-13 23:45 | 10-16 01:00 | bearish | Valid order block not marked | code k: passes O1 to O5, gap 1.69 × ATR |
| 13 |  |  | 10-20 16:15 | 10-20 16:45 | bullish | Valid order block not marked | code k: passes O1 to O5, gap 2.62 × ATR |
| 14 | 09-27 11:45 | 09-27 12:15 |  |  | bearish | Marked gap below G | largest gap 0.10 × ATR, below g = 0.4; code chooses this k at g = 0.09 |
| 15 | 10-02 21:00 | 10-03 02:00 | 10-03 01:45 | 10-03 02:00 | bearish | Marked gap below G | largest gap 0.14 × ATR, below g = 0.4; code chooses this k at g = 0.13 |
| 16 | 10-18 11:45 | 10-18 12:30 |  |  | bullish | Marked gap below G | largest gap 0.34 × ATR, below g = 0.4; code chooses this k at g = 0.33 |
| 17 | 10-20 04:00 | 10-20 05:30 |  |  | bullish | Marked gap below G | largest gap 0.26 × ATR, below g = 0.4; code chooses this k at g = 0.25 |
| 18 | 10-24 18:00 | 10-25 16:45 | 10-25 12:45 | 10-25 16:45 | bullish | Marked gap below G | largest gap 0.15 × ATR, below g = 0.4; code chooses this k at g = 0.14 |
| 19 | 10-11 09:15 | 10-11 10:30 | 10-11 09:15 | 10-11 09:30 | bullish | Break on a different candle | same k; marked break 10-11 10:30, code break 10-11 09:30 |
| 20 |  |  | 10-12 07:15 | 10-12 08:00 | bullish | Break on a different candle | code break 10-12 08:00 is not marked in either iteration |
| 21 |  |  | 10-24 11:45 | 10-24 13:30 | bearish | Break on a different candle | code break 10-24 13:30 is not marked in either iteration |
| 22 | 10-25 23:30 | 10-26 07:30 | 10-25 23:30 | 10-26 07:00 | bullish | Break on a different candle | same k; marked break 10-26 07:30, code break 10-26 07:00 |
| 23 | 10-26 13:00 | 10-26 15:30 | 10-26 13:00 | 10-26 15:15 | bearish | Break on a different candle | same k; marked break 10-26 15:30, code break 10-26 15:15 |

## Break differences left in the second iteration

The close of the code's break candle against its level. The code breaks when the close is past the level by at least C = 0.2 × ATR.

| # | Marked candle | Code candle | Direction | Code's close past the level | Result |
|---|---|---|---|---|---|
| 1 | 10-02 03:45 | 10-02 03:30 | bearish | +0.24 × ATR | Code 1 candle earlier |
| 2 | 10-02 08:30 | 10-02 07:45 | bearish | +0.24 × ATR | Code 3 candles earlier |
| 3 | 10-10 04:15 | 10-10 03:45 | bullish | +0.37 × ATR | Code 2 candles earlier |
| 4 |  | 10-10 15:45 | bearish | +0.36 × ATR | Code only |
| 5 |  | 10-10 18:45 | bullish | +0.60 × ATR | Code only |
| 6 | 10-11 10:30 | 10-11 09:30 | bullish | +0.31 × ATR | Code 4 candles earlier, type differs |
| 7 | 10-12 08:15 | 10-12 08:00 | bullish | +0.40 × ATR | Code 1 candle earlier |
| 8 | 10-20 05:30 | 10-20 05:15 | bullish | +0.28 × ATR | Code 1 candle earlier |
| 9 | 10-24 13:45 | 10-24 13:30 | bearish | +0.25 × ATR | Code 1 candle earlier |
| 10 | 10-26 07:30 | 10-26 07:00 | bullish | +0.27 × ATR | Code 2 candles earlier |
| 11 | 10-26 11:30 | 10-26 10:45 | bullish | +0.27 × ATR | Code 3 candles earlier |
| 12 | 10-26 15:30 | 10-26 15:15 | bearish | +0.25 × ATR | Code 1 candle earlier |
