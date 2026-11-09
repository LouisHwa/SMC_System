# Layer 1: Plan

CP2, Objective 1: the SMC multi-timeframe signal layer (methodology Section 3.3). Updated 9 Nov 2026.

- **Goal:** turn the cleaned gold candles into a stream of candidate trades, each with an entry, a stop-loss and a take-profit. Layer 1 makes no forecast and no judgement on quality; that is Layer 2's job.
- **Input:** the interim files, used as they are:
  - `data/interim/data_interim/XAUUSD_M15_20220701_20260930.csv` (100,519 candles)
  - `data/interim/data_interim/XAUUSD_H4_20220701_20260930.csv` (6,579 candles)
  - Only `time, open, high, low, close` are read. The cross-market columns and tick volume belong to Layer 2.
- **Clock:** broker server time (New York + 7). Each candle is identified by its open time. Every rule uses closed candles only.
- **Output:** `layer1/output/`: the breaks, the order blocks (zones) and the orders, one CSV each.

## The whole process

| Step | Stage | What it does | Plan or report | Status |
|---|---|---|---|---|
| 1 | Build | Algorithms 3.1 to 3.5 and `main.py` | This plan | Done |
| 2 | Rule tests | Show the code follows S1 to S8 and O1 to O6 | `layer1_ruletest_plan.md`, `ruletest/ruletest_report.md` | Done: 45 of 45 pass |
| 3 | Calibration | Choose c and g on the first marking window | `layer1_calibration_plan.md`, `calibration/calibration_report.md` | Done: c = 0.2, g = 0.4 |
| 4 | Full run | Run `main.py` on the full data at the chosen values | This plan | Done, 9 Nov 2026 |
| 5 | Validation: second marking window | Score the chosen values on the second window, two iterations of marks | `calibration/validation_first_report.md`, `validation_second_report.md`, `validation_iteration_difference_report.md` | Done |
| 6 | Validation: directional consistency | Check every order against the H4 bias, and report the zones the alignment check removes (Section 3.3.7, third check) | `calibration/directional_consistency_report.md` | Done: PASS, 0 orders against the bias |
| 7 | Algorithm 3.6 and Layer 2 | Triple-barrier outcome of a filled order, accept or reject | Section 3.4 | **Later** |

The order matters. The rule tests come first because calibration only means something once the code follows the rules. c comes before g because breaks decide where order blocks can form. The second window is used last and plays no part in choosing c or g (Pardo, 2008).

## How to run it

From the repo root in PowerShell, with `.venv` active:

```powershell
.venv\Scripts\Activate.ps1
python layer1/ruletest/run_ruletests.py                       # step 2: writes ruletest_report.md
python layer1/calibration/calibrate.py                        # step 3: writes calibration_report.md
python layer1/calibration/ob_selection_report.py              # step 3: why each order block was chosen
python layer1/scripts/main.py                                 # step 4: writes layer1/output/
python layer1/calibration/validate.py first                   # step 5: first iteration of marks
python layer1/calibration/validate.py second                  # step 5: second iteration of marks
python layer1/calibration/ob_selection_report.py validation_first
python layer1/calibration/ob_selection_report.py validation_second
python layer1/calibration/validation_iteration_difference.py  # step 5: what changed between the iterations
python layer1/calibration/directional_consistency.py          # step 6: reads layer1/output/, writes its report
```

Each script can be run on its own. Without activating `.venv`, call its Python directly: `.venv\Scripts\python.exe layer1/scripts/main.py`.

**If c or g ever change:**
1. `calibrate.py` does not write the values, so set them by hand in `layer1/scripts/params.py`.
2. Set them in `C, G_MULT` at the top of `ob_selection_report.py`, which keeps its own copy.
3. Re-run every script from `main.py` downwards.

## Step 1: Build

### Files

Python file names cannot contain a dot, so "Algorithm 3.1" becomes `algo3_1_...py`. All are in `layer1/scripts/`.

| File | Algorithm | What it does | Rules |
|---|---|---|---|
| `params.py` | Table 3.1 | Every tunable value in one place: ATR period, c, P, g, B, E, sl-buffer, rr-ratio, point size | |
| `algo3_1_atr_swings.py` | 3.1 | The state of one timeframe (candles, ATR, SH, SL, trend), and its four procedures: update-atr, update-initial-range, update-forming-level, set-levels-after-break | S1, S4, S7, S8 |
| `algo3_2_structure.py` | 3.2 | on-candle-close: on each closed candle, finds a First, BOS or CHoCH, or nothing. Runs on M15 and on H4 separately | S1–S8 |
| `algo3_3_order_blocks.py` | 3.3 | on-m15-close, select-ob, find-gap, is-opposing, is-push, is-untouched, update-zone: finds the order block of each M15 BOS or CHoCH and tracks each zone until it is touched, expires or retires | O1–O6 |
| `algo3_4_h4_bias.py` | 3.4 | on-h4-close and is-aligned: keeps the H4 bias and checks a new zone against it | O6 (alignment) |
| `algo3_5_orders.py` | 3.5 | build-order and update-order: the limit order of an aligned zone, and its end (filled, cancelled or expired unfilled) | O6 (order) |
| `main.py` | | Loads the two files, runs every candle through the algorithms in order, writes the output. The loop is `run()`, which the rule tests and calibration also call | |

### How main.py runs the candles

M15 candles are processed one by one in time order. Before each M15 candle, every H4 candle that has closed by then is processed first (Section 3.3.5: when both close at the same moment, H4 goes first).

For each M15 candle j:
1. **H4 first:** every H4 candle whose close time (open time + 4 hours) is at or before j's close goes through Algorithm 3.4 (which calls 3.2 on H4).
2. **M15 structure:** candle j goes through Algorithm 3.2 on M15 and returns its break, or none.
3. **Order blocks:** Algorithm 3.3 updates the active zones with candle j, then completes a waiting break, then looks for an order block for a new BOS or CHoCH.
4. **Orders:** Algorithm 3.5 updates every pending order with candle j (after its zone was updated).
5. **New zones:** each zone that became active at j's close is checked with is-aligned (3.4). If aligned, build-order (3.5) places its limit order.

Example, Monday 3 Jul 2023 (server time):

```
M15 candle 03:45 closes at 04:00
H4  candle 00:00 closes at 04:00   -> processed first (step 1)
then M15 03:45 (steps 2-5) already sees the new H4 bias
```

An H4 candle that ends early (a holiday close, Friday's last slot) is processed at its open time + 4 hours, on the next M15 candle. That is late, never early.

### Parameters (Table 3.1)

| Symbol | Value | Note |
|---|---|---|
| ATR period | 14 | Wilder smoothing |
| c | **0.2** | Break cushion, C = c × ATR(14). Chosen by calibration. One value, used on M15 and H4 |
| P | 5 | Candles to fix a forming level. Same on M15 and H4 |
| g | **0.4** | Minimum gap, G = g × ATR(14) at candle k. Chosen by calibration, with c fixed |
| B | **10%** | Minimum body share of the order block candle (set 8 Nov 2026, to remove doji-like candidates) |
| E | 276 M15 candles | Zone and order lifetime |
| sl-buffer | 250 points | Stop-loss beyond the zone |
| rr-ratio | 2 | Take-profit as a multiple of risk |
| point size | 0.01 USD | Tickmill XAUUSD, 2 decimals |

### Decisions

1. **c and g started at 0** (no threshold, the bottom of the calibration range) until calibration fixed them at 0.2 and 0.4.
2. **c and P are the same on M15 and H4**: one c, and P = 5 on both. Where Table 3.1 ("5 (check on H4)") and Section 3.3.3 ("its own values of c and P") read otherwise, this is the rule.
3. **The old proof-of-concept code was deleted before the build:** the old Layer 1 files (`layer1/candles.py, params.py, structure.py, swings.py, zones.py`) and the scripts that imported them (`backtest/runner.py`, `labeling/triple_barrier.py`, `scripts/run_backtest.py`, `scripts/run_live.py`, `scripts/test_order.py`, `scripts/verify_visual.py`). They stay in the git history (commit `ce60c8b`). The raw check V9 now imports `POINT` from `layer1/scripts/params.py`; its result did not change.

## Step 2: Rule tests

Short candle sequences built by hand, each with its correct output worked out from the rule text before the code was run. Full detail: `layer1_ruletest_plan.md`.

| Group | Algorithms | Rules | Sequences | Passed |
|---|---|---|---|---|
| Structure | 3.1, 3.2 | S1 to S8 | 19 | 19 |
| Order blocks | 3.3 | O1 to O5 | 18 | 18 |
| Zones and orders | 3.3 to 3.5 | O6, Section 3.3.5 | 8 | 8 |
| **Total** | | | **45** | **45** |

## Step 3: Calibration

c and g are chosen on the first marking window (19 May to 20 Jun 2023, 2,096 M15 candles, 34 marked breaks, 9 marked order blocks), each swept from 0 to 1.0 in steps of 0.1. The value with the best F1 wins; on a tie, the smaller. Full detail and the status log: `layer1_calibration_plan.md`.

| Value | Against | Found | Marked | Matched | F1 |
|---|---|---|---|---|---|
| c = 0.2 (g = 0) | Breaks | 43 | 34 | 27 | 0.701 |
| g = 0.4 (c = 0.2) | Order blocks | 14 | 9 | 6 | 0.522 |

g = 0.2 is a near tie (F1 0.519). The break marks and the order block marks were corrected during calibration, some after seeing the code's output; the status log records each change.

## Step 4: Full run

`main.py` on the full data at the values above (9 Nov 2026).

| Output | Total | Breakdown |
|---|---|---|
| M15 breaks | 1,791 | 1 First, 1,177 BOS, 613 CHoCH |
| H4 breaks | 153 | 1 First, 102 BOS, 50 CHoCH |
| Zones | 817 | 446 mitigated, 316 expired, 55 retired |
| Zones aligned with H4 | 442 | Each one places an order |
| Orders | 442 | 237 filled, 180 cancelled, 25 expired unfilled |

The first order block's candle k is 4 Jul 2022 05:30 and the last is 30 Sep 2026 15:15.

### Output files (`layer1/output/`)

| File | One row per | Columns |
|---|---|---|
| `breaks_m15.csv`, `breaks_h4.csv` | Break | `time`, `type` (FIRST, BOS, CHoCH), `direction`, `level` (the broken level), `level_time` (the candle that set it), `move_start`, `C` |
| `zones.csv` | Order block | `k_time`, `top`, `bottom`, `direction`, `break_time`, `confirm_time`, `pattern` (A or B), `gap`, `aligned` (with H4), `status` (MITIGATED, EXPIRED, RETIRED, or ACTIVE at the end of the data), `end_time` |
| `orders.csv` | Order (aligned zones only) | `k_time`, `direction`, `entry`, `stop_loss`, `take_profit`, `placed_time`, `status` (FILLED, CANCELLED, EXPIRED-UNFILLED, or PENDING at the end of the data), `end_time` (the fill or end candle) |

All times are candle open times, server time. No zone is ACTIVE and no order is PENDING at the end of this run.

## Step 5: Validation on the second marking window

The second window (26 Sep to 27 Oct 2023, 2,208 M15 candles) is scored at c = 0.2, g = 0.4, B = 10%, with nothing swept or chosen. The values were not changed by these results, and no pass mark has been set.

| Measure | Iteration | Found | Marked | Matched | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| Breaks | First | 57 | 56 | 43 | 0.754 | 0.768 | 0.761 |
| Breaks | Second | 57 | 55 | 45 | 0.789 | 0.818 | 0.804 |
| Order blocks | First | 26 | 21 | 7 | 0.269 | 0.333 | 0.298 |
| Order blocks | Second | 26 | 20 | 12 | 0.462 | 0.600 | 0.522 |

- **First iteration:** the blind result, marked without the code's output.
- **Second iteration:** the first marks re-checked against the rules, after the first score and after the code's marks for this window were available. It is not blind.
- **The 23 first-iteration order block mismatches:**

| Cause | Rows | After the second iteration |
|---|---|---|
| A mark broke a rule (three O3, two O5, one S3) | 6 | Corrected |
| An order block that passes O1 to O5 was not marked | 7 | Remains |
| A marked gap is below G (0.10 to 0.34 × ATR) | 5 | Remains |
| The break is on a different candle (code one to four candles earlier) | 5 | Remains |

Every row is listed in `calibration/validation_iteration_difference_report.md`.

### Files

| File (`layer1/`) | What it holds |
|---|---|
| `manual/first_manual_M15_calibration.csv`, `second_manual_M15_validation.csv` | The two windows |
| `manual/first_manual_M15_calibration_marks.csv` | The hand marks of the first window |
| `manual/second_manual_M15_validation_first_marks.csv`, `second_manual_M15_validation_second_marks.csv` | The hand marks of the second window, both iterations |
| `manual/mark_tool.html`, `mark_tool_guide.md` | The marking tool and how to use it |
| `calibration/code_breaks_c0.2_marks.csv`, `code_c0.2_g0.4_marks.csv`, `code_validation_marks.csv` | The code's output in the marks format, to load into the tool |

## Step 6: Directional consistency

The third check of Section 3.3.7: no order may point against the H4 bias at the close of its confirmation candle, and the zones removed by the alignment check are reported so that their effect on trade frequency is visible.

`directional_consistency.py` rebuilds the bias from `breaks_h4.csv` alone, importing no Layer 1 code: the direction of the latest H4 break whose candle (open + 4 hours) has closed by the M15 close (open + 15 minutes). At the same moment H4 counts first (Section 3.3.5), and before the first H4 break the bias is UNDEFINED. It only reads `layer1/output/`.

| Measure | Count |
|---|---|
| Orders checked | 442 |
| Orders against the bias | 0 |
| Orders with UNDEFINED bias | 0 |
| Zones checked | 817 |
| Aligned by the rebuilt bias | 442 |
| Zones that received an order | 442 |
| Disagreements | 0 |
| Zones removed: bias opposite | 373 |
| Zones removed: bias UNDEFINED | 2 |
| Zones removed: total | 375 (45.9% of 817) |

`main.py` builds an order only when the zone is aligned at that moment, so 0 confirms the build; it does not test the strategy. The PASS covers this check only.

## Step 7: Still to do

- **Algorithm 3.6** (triple-barrier outcome of a filled order) and **Layer 2's accept or reject** (Section 3.4). A filled order only records its fill candle here.
