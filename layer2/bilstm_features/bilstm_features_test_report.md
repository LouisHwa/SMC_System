# Layer 2: Bi-LSTM Features Test Report

Written by `layer2/bilstm_features/bilstm_features_tests.py`. Bi-LSTM features (Section 3.4.3). Every expected output was worked out by hand and fixed in the plan before the first run; none was changed to match the code. BF-08b was added before the first run, because BF-08 cannot tell Wilder smoothing from a plain 14-candle average (both give 142/14 there).

**Result: 14 of 14 tests pass.**

## Setup

- Sequence tests shorten SEQ_DAYS to 2 (3 closes, 2 steps) unless stated. Each series is a list of closes, each with its date and available_from time: SPX at 23:00 and TNX at 22:00 the same day, DXY at 00:00 the next day (server time, all in 2025). A close is used only when its available_from is at or before the open of the confirmation candle.
- A step is (DXY %, SPX %, TNX points), oldest first, rounded to 4 decimals. Close dates are shown as month-day per series. A mismatched step is one whose start and end dates differ between the series.
- Static tests use Layer 1's own `update_atr` (Wilder smoothing). Candles are open/high/low/close.
- Normalisation: population std (divide by n), pooled over every step of every train order.

## Summary

| ID | Group | Case | Result |
|---|---|---|---|
| BF-01 | Sequence | A close that arrives after the confirmation is excluded | PASS |
| BF-02 | Sequence | A close that arrives exactly at the open is included | PASS |
| BF-03 | Sequence | Weekend between two closes | PASS |
| BF-04 | Sequence | A US holiday where one series has no row | PASS |
| BF-05 | Sequence | % change and point change on real-sized values (SEQ_DAYS = 1) | PASS |
| BF-06 | Sequence | Not enough history | PASS |
| BF-06b | Sequence | Look-ahead: rows arriving after the confirmation are changed | PASS |
| BF-07 | Static | Binary flags | PASS |
| BF-08 | Static | zone_size_atr by hand | PASS |
| BF-08b | Static | Wilder smoothing, not a plain 14-candle average | PASS |
| BF-09 | Static | Look-ahead: candles after k leave zone_size_atr unchanged | PASS |
| BF-10 | Normalisation | Fit by hand: pooled over steps, population std | PASS |
| BF-11 | Normalisation | Validation rows added, then changed: parameters unchanged | PASS |
| BF-12 | Normalisation | Applying the fit; binary features not scaled | PASS |

## All checks

| ID | Input | Check | Expected | Actual | Result |
|---|---|---|---|---|---|
| BF-01 | Confirmation opens Wed 03-05 14:00. DXY 100.00, 101.00, 101.505, then 999 (03-06 00:00); SPX 5000, 5100, 4998, then 9999 (03-05 23:00); TNX 4.00, 4.10, 4.05, then 9.99 (03-05 22:00) | close dates | DXY 02-28, 03-03, 03-04 | SPX 02-28, 03-03, 03-04 | TNX 02-28, 03-03, 03-04 | DXY 02-28, 03-03, 03-04 | SPX 02-28, 03-03, 03-04 | TNX 02-28, 03-03, 03-04 | PASS |
|  |  | steps | (+1.0000, +2.0000, +0.1000); (+0.5000, -2.0000, -0.0500) | (+1.0000, +2.0000, +0.1000); (+0.5000, -2.0000, -0.0500) | PASS |
|  |  | mismatched steps | 0 | 0 | PASS |
| BF-02 | Confirmation opens Tue 03-04 23:00:00. DXY 100.00, 101.00, 102.01 (03-04 close not known until 00:00); SPX 5000, 5100, 5049 (03-04 close at 03-04 23:00); TNX 4.00, 4.10, 4.30 | close dates | DXY 02-27, 02-28, 03-03 | SPX 02-28, 03-03, 03-04 | TNX 02-28, 03-03, 03-04 | DXY 02-27, 02-28, 03-03 | SPX 02-28, 03-03, 03-04 | TNX 02-28, 03-03, 03-04 | PASS |
|  |  | steps | (+1.0000, +2.0000, +0.1000); (+1.0000, -1.0000, +0.2000) | (+1.0000, +2.0000, +0.1000); (+1.0000, -1.0000, +0.2000) | PASS |
|  |  | mismatched steps | 2 | 2 | PASS |
| BF-03 | Thu 03-06, Fri 03-07, Mon 03-10; confirmation opens Tue 03-11 10:00. DXY 100, 102, 103.02; SPX 5000, 4900, 4949; TNX 4.00, 4.20, 4.20 | close dates | DXY 03-06, 03-07, 03-10 | SPX 03-06, 03-07, 03-10 | TNX 03-06, 03-07, 03-10 | DXY 03-06, 03-07, 03-10 | SPX 03-06, 03-07, 03-10 | TNX 03-06, 03-07, 03-10 | PASS |
|  |  | steps | (+2.0000, -2.0000, +0.2000); (+1.0000, +1.0000, +0.0000) | (+2.0000, -2.0000, +0.2000); (+1.0000, +1.0000, +0.0000) | PASS |
|  |  | mismatched steps | 0 | 0 | PASS |
| BF-04 | SPX has no row on Thu 06-19; confirmation opens Fri 06-20 14:00. DXY 100, 101, 99.99 (06-17 to 06-19); SPX 5000, 5100, 5049 (06-16 to 06-18); TNX 4.00, 4.10, 4.05 (06-17 to 06-19) | close dates | DXY 06-17, 06-18, 06-19 | SPX 06-16, 06-17, 06-18 | TNX 06-17, 06-18, 06-19 | DXY 06-17, 06-18, 06-19 | SPX 06-16, 06-17, 06-18 | TNX 06-17, 06-18, 06-19 | PASS |
|  |  | steps | (+1.0000, +2.0000, +0.1000); (-1.0000, -1.0000, -0.0500) | (+1.0000, +2.0000, +0.1000); (-1.0000, -1.0000, -0.0500) | PASS |
|  |  | mismatched steps | 2 | 2 | PASS |
| BF-05 | 03-03 to 03-04: DXY 106.75 to 106.00, SPX 5849.72 to 5778.15, TNX 4.18 to 4.21; confirmation opens Wed 03-05 14:00 | steps | (-0.7026, -1.2235, +0.0300) | (-0.7026, -1.2235, +0.0300) | PASS |
|  |  | mismatched steps | 0 | 0 | PASS |
| BF-06 | BF-01 with SPX holding only its 03-03 and 03-04 rows | sequence | no sequence | no sequence | PASS |
| BF-06b | BF-01 with every 03-05 row set to 1 and Thursday 03-06 rows (500, 500, 5.00) added | close dates | DXY 02-28, 03-03, 03-04 | SPX 02-28, 03-03, 03-04 | TNX 02-28, 03-03, 03-04 | DXY 02-28, 03-03, 03-04 | SPX 02-28, 03-03, 03-04 | TNX 02-28, 03-03, 03-04 | PASS |
|  |  | steps | (+1.0000, +2.0000, +0.1000); (+0.5000, -2.0000, -0.0500) | (+1.0000, +2.0000, +0.1000); (+0.5000, -2.0000, -0.0500) | PASS |
|  |  | mismatched steps | 0 | 0 | PASS |
| BF-07 | BULLISH, BEARISH, CHoCH, BOS, UP, DOWN | BULLISH | 1 | 1 | PASS |
|  |  | BEARISH | 0 | 0 | PASS |
|  |  | CHoCH | 1 | 1 | PASS |
|  |  | BOS | 0 | 0 | PASS |
|  |  | UP | 1 | 1 | PASS |
|  |  | DOWN | 0 | 0 | PASS |
| BF-08 | Candles 0-13: 105/110/100/105 (TR 10); k = 14: 105/112/100/106 (TR 12); ATR14(k) = 142/14 | zone_size_atr | 1.1831 | 1.1831 | PASS |
| BF-08b | As BF-08 but candle 0 is 105/120/100/105 (TR 20); ATR14(k) = 1059/98 | zone_size_atr | 1.1105 | 1.1105 | PASS |
| BF-09 | BF-08 plus candles 15 and 16 at high 200, low 50 | zone_size_atr | 1.1831 | 1.1831 | PASS |
| BF-10 | Train A: dxy 1, 3; spx 0, 10; tnx 0.1, 0.1; zone 1.0. Train B: dxy 5, 7; spx 20, 30; tnx 0.3, 0.3; zone 3.0 | dxy mean, std | 4.0000, 2.2361 | 4.0000, 2.2361 | PASS |
|  |  | spx mean, std | 15.0000, 11.1803 | 15.0000, 11.1803 | PASS |
|  |  | tnx mean, std | 0.2000, 0.1000 | 0.2000, 0.1000 | PASS |
|  |  | zone_size_atr mean, std | 2.0000, 1.0000 | 2.0000, 1.0000 | PASS |
| BF-11 | BF-10 plus a validation row (dxy 100, 200; spx -50, 50; tnx 9, 9; zone 50), then the same row set to 0 | with validation rows: dxy mean, std | 4.0000, 2.2361 | 4.0000, 2.2361 | PASS |
|  |  | with validation rows: spx mean, std | 15.0000, 11.1803 | 15.0000, 11.1803 | PASS |
|  |  | with validation rows: tnx mean, std | 0.2000, 0.1000 | 0.2000, 0.1000 | PASS |
|  |  | with validation rows: zone_size_atr mean, std | 2.0000, 1.0000 | 2.0000, 1.0000 | PASS |
|  |  | validation values changed: dxy mean, std | 4.0000, 2.2361 | 4.0000, 2.2361 | PASS |
|  |  | validation values changed: spx mean, std | 15.0000, 11.1803 | 15.0000, 11.1803 | PASS |
|  |  | validation values changed: tnx mean, std | 0.2000, 0.1000 | 0.2000, 0.1000 | PASS |
|  |  | validation values changed: zone_size_atr mean, std | 2.0000, 1.0000 | 2.0000, 1.0000 | PASS |
| BF-12 | BF-10 fit; row dxy 6, spx 5, tnx 0.4, zone 3.0, direction 1, origin 0, x2 1 | z dxy, spx, tnx | +0.8944, -0.8944, +2.0000 | +0.8944, -0.8944, +2.0000 | PASS |
|  |  | z zone_size_atr | +1.0000 | +1.0000 | PASS |
|  |  | direction, origin, x2 | 1, 0, 1 | 1, 0, 1 | PASS |
