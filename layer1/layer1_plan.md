# Layer 1: Plan

CP2, Objective 1: the SMC multi-timeframe signal layer (methodology Section 3.3). Updated 1 Nov 2026.

- **Goal:** turn the cleaned gold candles into a stream of candidate trades, each with an entry, a stop-loss and a take-profit. Layer 1 makes no forecast and no judgement on quality; that is Layer 2's job.
- **Input:** the interim files, used as they are:
  - `data/interim/data_interim/XAUUSD_M15_20220701_20260930.csv` (100,519 candles)
  - `data/interim/data_interim/XAUUSD_H4_20220701_20260930.csv` (6,579 candles)
  - Only `time, open, high, low, close` are read. The cross-market columns and tick volume belong to Layer 2.
- **Clock:** broker server time (New York + 7). Each candle is identified by its open time. Every rule uses closed candles only.
- **Code:** `layer1/scripts/`, one file per algorithm (3.1 to 3.5), plus `params.py` (Table 3.1) and `main.py`.
- **Output:** `layer1/output/`: the breaks, the order blocks (zones) and the orders, one CSV each.

## Files

Python file names cannot contain a dot, so "Algorithm 3.1" becomes `algo3_1_...py`.

| File | Algorithm | What it does | Rules |
|---|---|---|---|
| `params.py` | Table 3.1 | Every tunable value in one place: ATR period, c, P, g, B, E, sl-buffer, rr-ratio, point size | |
| `algo3_1_atr_swings.py` | 3.1 | The state of one timeframe (candles, ATR, SH, SL, trend), and its four procedures: update-atr, update-initial-range, update-forming-level, set-levels-after-break | S1, S4, S7, S8 |
| `algo3_2_structure.py` | 3.2 | on-candle-close: on each closed candle, finds a First, BOS or CHoCH, or nothing. Runs on M15 and on H4 separately | S1–S8 |
| `algo3_3_order_blocks.py` | 3.3 | on-m15-close, select-ob, find-gap, is-opposing, is-push, is-untouched, update-zone: finds the order block of each M15 BOS or CHoCH and tracks each zone until it is touched, expires or retires | O1–O6 |
| `algo3_4_h4_bias.py` | 3.4 | on-h4-close and is-aligned: keeps the H4 bias and checks a new zone against it | O6 (alignment) |
| `algo3_5_orders.py` | 3.5 | build-order and update-order: the limit order of an aligned zone, and its end (filled, cancelled or expired unfilled) | O6 (order) |
| `main.py` | | Loads the two files, runs every candle through the algorithms in order, writes the output | |

## How main.py runs the candles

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

## Parameters (Table 3.1)

| Symbol | Value | Note |
|---|---|---|
| ATR period | 14 | Wilder smoothing |
| c | **0 for now**, to be calibrated (Section 3.3.1) | Break cushion, C = c × ATR(14). One value, used on M15 and H4 |
| P | 5 | Candles to fix a forming level. Same on M15 and H4 |
| g | **0 for now**, to be calibrated after c | Minimum gap, G = g × ATR(14) at candle k |
| B | 10% | Minimum body share of the OB candle (set 8 Nov 2026, to remove doji-like candidates) |
| E | 276 M15 candles | Zone and order lifetime |
| sl-buffer | 250 points | Stop-loss beyond the zone |
| rr-ratio | 2 | Take-profit as a multiple of risk |
| point size | 0.01 USD | Tickmill XAUUSD, 2 decimals |

## Output (`layer1/output/`)

| File | One row per | Columns |
|---|---|---|
| `breaks_m15.csv`, `breaks_h4.csv` | Break | break candle time, type (FIRST, BOS, CHoCH), direction, broken level, the candle that set it, move start, C |
| `zones.csv` | Order block | candle k time, top, bottom, direction, break candle time, confirmation candle time, pattern (A or B), gap, aligned with H4 (yes or no), final status (MITIGATED, EXPIRED, RETIRED, or ACTIVE at the end of the data), end candle time |
| `orders.csv` | Order (aligned zones only) | zone (candle k time), direction, entry, stop-loss, take-profit, placed (confirmation candle time), final status (FILLED, CANCELLED, EXPIRED-UNFILLED, or PENDING at the end of the data), fill or end candle time |

All times are candle open times, server time.

## Not in this build

- **Algorithm 3.6** (triple-barrier outcome of a filled order) and **Layer 2's accept/reject**: Section 3.4, later. A filled order only records its fill candle here.
- **Calibrating c and g** (Section 3.3.1: sweep 0 to 1.0 in steps of 0.1 against the first marking window, best F1).
- **Validation** (Section 3.3.7: rule tests, the second marking window, directional consistency). The rule tests are done: `layer1/ruletest/` (plan `layer1/layer1_ruletest_plan.md`), 45 of 45 sequences pass.

These use the algorithms built here, so they come next. The hand-marking files in `layer1/manual/` are kept for them.

## Clean-up before building

- **Delete the old Layer 1 code:** `layer1/candles.py, params.py, structure.py, swings.py, zones.py` and `layer1/__pycache__/`. They are the CP1 proof of concept and follow the old rules. They stay in the git history (commit `ce60c8b`).
- **Keep** `layer1/manual/` (hand-marking tool and marks, needed for calibration and validation).
- **One dependency to move:** the raw check V9 imports `POINT` from `layer1/params.py`. Its import is pointed to `layer1/scripts/params.py`, and the steps doc line is updated to match. V9's result does not change.
- **Delete the old proof-of-concept scripts that import the old Layer 1:** `backtest/runner.py`, `labeling/triple_barrier.py`, `scripts/run_backtest.py`, `scripts/run_live.py`, `scripts/test_order.py`, `scripts/verify_visual.py` (decision 3).

## Decisions (settled 1 Nov 2026)

1. **c and g start at 0** (no threshold, the bottom of the calibration range) until calibration fixes them.
2. **c and P are the same on M15 and H4**: one c, and P = 5 on both. Where Table 3.1 ("5 (check on H4)") and Section 3.3.3 ("its own values of c and P") read otherwise, this is the rule.
3. **The old proof-of-concept scripts are deleted** with the old Layer 1 code.
