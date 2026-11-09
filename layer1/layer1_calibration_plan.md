# Layer 1: Calibration Plan

CP2, methodology Section 3.3.1. Updated 9 Nov 2026.

- **Goal:** choose the break cushion multiplier c and the minimum gap multiplier g, the two values Table 3.1 leaves to calibration. The rule tests (45 of 45 pass, `layer1/ruletest/`) show the code follows the rules, so the only open choice is how large a break and a gap must be.
- **Reference:** the first marking window, with every M15 break and order block marked by eye following rules S1 to S8 and O1 to O6. The only judgement left to the marker is the one c and g stand for: is a close beyond a level large enough to be a real break, and is a gap large enough to be a real displacement.
- **Method (Pardo, 2008):** choose each value on the first window; it is confirmed later on the second window (validation, Section 3.3.7), which plays no part in the choice.
- **Output:** `layer1/calibration/calibration_report.md` with both sensitivity tables and the chosen c and g, which are then written into `layer1/scripts/params.py`.

## The windows

Both are taken from the interim M15 file (`data/interim/data_interim/XAUUSD_M15_20220701_20260930.csv`), columns `time, open, high, low, close`, and both lie inside the training set.

| File (`layer1/manual/`) | Use | From | To | Days | Candles |
|---|---|---|---|---|---|
| `first_manual_M15_calibration.csv` | Calibration (this plan) | Fri 19 May 2023 01:00 | Tue 20 Jun 2023 23:45 | 23 | 2,096 |
| `second_manual_M15_validation.csv` | Validation (Section 3.3.7, later) | Tue 26 Sep 2023 01:00 | Fri 27 Oct 2023 23:45 | 24 | 2,208 |

- **Each window is run on its own.** Its first day sets SH and SL with no break (S4), and ATR starts from its first candle (S1). The marker starts from the same blank state, so the code and the marks are comparable.
- **M15 only.** c is calibrated on M15 breaks and g on M15 order blocks. The H4 bias only decides which zones get an order, not which breaks or order blocks exist, and the window has too few H4 breaks to calibrate c on H4. The same c is used on H4.
- **The earlier files** were cut from the raw data before the interim stage, so they are replaced. They are kept, renamed from "manual" to "old": `old_M15_window.csv`, `old_H4_window.csv`, `old_M15_window_marks.csv`, `old_M15_window_marks_new.csv`, `old_mark.py`.

## Marking

The window is marked with `layer1/manual/mark_tool.html` (instructions: `mark_tool_guide.md`), without looking at the code's output. The export, `first_manual_M15_calibration_marks.csv`, has one row per mark:

```
time,type,direction,break_time
2023-05-31 05:15:00,OB,BULLISH,2023-05-31 08:45:00
2023-05-31 08:45:00,BREAK,BULLISH,
2023-05-31 16:30:00,BREAK,BULLISH,
```

(An example of the layout, not real marks.)

- **A break row** gives the break candle and the direction.
- **An order block row** gives candle k, the direction and `break_time`, the break candle it belongs to. This has to be marked: in the example the 05:15 order block could belong to either break, and under O5 a break's order block is searched for from its move start, which can lie before an earlier break.
- **The type is not marked; it follows from the order of the breaks** (S5, S6: after a break the trend is that break's direction). The first break is FIRST; each later one is a BOS if it has the direction of the break before it, a CHoCH if not:

  | Break | Direction | Break before | Type |
  |---|---|---|---|
  | 22 May 09:00 | BULLISH | none | FIRST |
  | 23 May 13:00 | BEARISH | bullish | CHoCH |
  | 25 May 15:30 | BEARISH | bearish | BOS |

  (Illustration.)

## Steps

1. **Mark** the first window and save the export in `layer1/manual/`.
2. **Run** `python layer1/calibration/calibrate.py`. It first checks that the marks can be scored: no break on the first day, and each order block linked to a later break of the same direction, not the First break, and at most one per break. If one fails, it lists it and stops.
3. **Calibrate c first**, because breaks decide where order blocks can form: c = 0, 0.1 … 1.0 with g = 0, M15 breaks against the marked breaks.
4. **Then g**, with c fixed at its chosen value: g = 0, 0.1 … 1.0, M15 order blocks against the marked order blocks.
5. **Choose** the value with the highest F1; if two tie, the smaller one. Including 0 shows whether a threshold improves on having none.
6. **Write** c and g into `params.py` after reviewing the report, and re-run `main.py` on the full data.

## Scoring

- **Matching** (the same rules as validation, Section 3.3.7):
  - a found break matches a marked one when both have the **same break candle, direction and type**;
  - a found order block matches a marked one when both have the **same candle k and the same break candle**.
- **Precision:** matched ÷ found by the code. **Recall:** matched ÷ marked by hand. **F1:** 2 × precision × recall ÷ (precision + recall). A value that matches nothing scores F1 = 0.
- **A missed or extra break can cost two matches**, because it also changes the type of the break after it. From a test run: one extra bullish mark on 5 Jun 10:00 turned the next mark (17:00, bullish) from a CHoCH into a BOS, so the code's 17:00 CHoCH no longer matched either.

Example of one row of the c table (made-up numbers, to show the layout):

| c | Found | Marked | Matched | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| 0.3 | 40 | 38 | 33 | 0.825 | 0.868 | 0.846 |

## Files

| File | What it does |
|---|---|
| `layer1/manual/first_manual_M15_calibration.csv`, `second_manual_M15_validation.csv` | The two windows |
| `layer1/manual/mark_tool.html`, `mark_tool_guide.md` | The marking tool (each order block linked to its break) and how to use it |
| `layer1/calibration/calibrate.py` | Checks the marks, runs the two sweeps, picks c and g, writes the report |
| `layer1/calibration/calibration_report.md` | The two sensitivity tables, the chosen values, and every unmatched break and order block at the chosen values (found but not marked, and marked but not found) |
| `layer1/calibration/ob_selection_report.py`, `ob_selection_report.md` | For each break with an order block on either side: the move, every opposing candle checked against O1 to O5, and why the code's k was chosen and the marked k was or was not |
| `layer1/calibration/code_breaks_c0.2_marks.csv`, `code_c0.2_g0.4_marks.csv` | The code's breaks (and order blocks) at the chosen values, in the marks format, to load into `mark_tool.html` for checking |
| `layer1/manual/second_manual_M15_validation_first_marks.csv`, `second_manual_M15_validation_second_marks.csv` | The hand marks of the second window: first iteration (blind), and second iteration (re-checked against the rules) |
| `layer1/calibration/validate.py`, `validation_first_report.md`, `validation_second_report.md` | `validate.py first` or `second` scores that iteration's marks at the values in `params.py` and lists every break and order block side by side with the marks |
| `layer1/calibration/validation_first_ob_selection_report.md`, `validation_second_ob_selection_report.md` | The same explanation as `ob_selection_report.md`, for each iteration. Written by `ob_selection_report.py validation_first` and `validation_second` |
| `layer1/calibration/validation_iteration_difference.py`, `validation_iteration_difference_report.md` | Both iterations' scores, every mark that changed and the rule behind it, the cause of each first-iteration order block mismatch, and the break differences left |
| `layer1/calibration/code_validation_marks.csv` | The code's breaks and order blocks on the second window, in the marks format. It is the same for both iterations |

## Status

- `calibrate.py` is built. It was tested with marks made from the code's own output at c = 0.3 and g = 0.2: it chose exactly those values with F1 = 1, the types worked out from the order of the marks equalled the code's types, and the checks in step 2 caught a first-day break, an empty `break_time`, an order block on the First break and a second order block on one break. The test files were deleted.
- **First run** (marks of 5 Nov 2026, 30 breaks, 12 order blocks): c = 0.2 (break F1 0.575), g = 0.2 (order block F1 0.417). The marker then found counting mistakes and rule slips in the break marks, corrected them after seeing the code's output, and kept the same file name.
- **Second run** (34 breaks, 12 order blocks): c = 0.2 (break F1 0.701). The remaining break differences are mostly one or two candles apart and do not change the trend.
- **Order block rules refined (7 Nov 2026):** pattern B also needs k+2 to push away from k (O1), and the touch check starts at the candle that completes the gap, so k+2 is exempt in pattern B (O4). Rule tests RT-O1i and RT-O4c added (45 of 45 pass). Calibration re-run with the same marks: c = 0.2 (break F1 0.701, unchanged, as breaks do not depend on the order block rules), g = 0.2 (order block F1 0.387: 6 of 12 matched, 19 found).
- **Order block marks corrected and B = 10% (8 Nov 2026):** the marker re-checked the order block marks against O1 to O5 (now 9: three removed, 2 Jun moved to 15:00), and B was set to 10% in `params.py` to remove doji-like candidates. Calibration re-run: c = 0.2 (break F1 0.701, unchanged), g = 0.4 (order block F1 0.522: 6 of 9 matched, 14 found). g = 0.2 is a near tie (F1 0.519).
- **Written into `params.py` (8 Nov 2026):** c = 0.2, g = 0.4, and `main.py` re-run on the full data.
- **Validation, first iteration (8 Nov 2026, marks of 56 breaks, 21 order blocks):** at c = 0.2, g = 0.4 the second window gives break F1 0.761 (43 of 56 matched, 57 found) and order block F1 0.298 (7 of 21 matched, 26 found). c and g were not changed by this result. No pass mark has been set.
- **Validation, second iteration (9 Nov 2026, marks of 55 breaks, 20 order blocks):** the marker re-checked the first marks against the rules, after the first score and after the code's marks for this window were available, so this iteration is not blind. Six order block rows were corrected (three k before the move start, two k not the earliest, one break on a wick), and four break marks were removed and three added. At the same c = 0.2, g = 0.4: break F1 0.804 (45 of 55 matched, 57 found) and order block F1 0.522 (12 of 20 matched, 26 found). Of the 23 first-iteration mismatches, 17 remain: 7 order blocks that pass O1 to O5 but are not marked, 5 marked gaps below G, and 5 that follow from a break on a different candle. c and g were not changed.
