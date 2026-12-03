# Layer 2: Baseline B Test Report

Written by `layer2/baseline_b/baseline_b_tests.py`. Baseline B (Section 3.5.2). Every expected output was worked out by hand and fixed in the plan before the first run; none was changed to match the code.

**Result: 13 of 13 tests pass.**

## Setup

- X2 tests use a 3-candle window so the sums can be checked by eye (the rule is the same at VOL_MA = 20). Rows are counted from 0; both windows end at, and include, their candle.
- Naive Bayes: alpha = 1, threshold 1/3, P(win) as an exact fraction. With W wins, L losses and N = W + L: P(x | win) = W/N × (n_x1 + 1)/(W + 4) × (n_x2 + 1)/(W + 2), the same for losses, and P(win) = P(x | win) / (P(x | win) + P(x | loss)).
- Measures: a positive is a win, a predicted positive is an accepted order; AUROC counts a tied (win, loss) pair as half.

## Summary

| ID | Group | Case | Result |
|---|---|---|---|
| BB-01 | X1 | Bullish BOS | PASS |
| BB-02 | X1 | Bearish BOS | PASS |
| BB-03 | X1 | Bullish CHoCH | PASS |
| BB-04 | X1 | Bearish CHoCH | PASS |
| BB-05 | X2 | Average rising | PASS |
| BB-06 | X2 | Average falling | PASS |
| BB-07 | X2 | Exactly equal is DOWN | PASS |
| BB-08 | X2 | Move-start candle included | PASS |
| BB-09 | X2 | Break candle included | PASS |
| BB-10 | X2 | Not enough history | PASS |
| BB-11 | Naive Bayes | Dataset 1, all 8 combinations; zero-order combinations and P(win) exactly 1/3 | PASS |
| BB-12 | Naive Bayes | Dataset 2, unequal prior; one zero-order combination | PASS |
| BB-13 | Measures | Validation measures with a tied score | PASS |

## All checks

| ID | Input | Check | Expected | Actual | Result |
|---|---|---|---|---|---|
| BB-01 | BULLISH, BOS | X1 | BULLISH_BOS | BULLISH_BOS | PASS |
| BB-02 | BEARISH, BOS | X1 | BEARISH_BOS | BEARISH_BOS | PASS |
| BB-03 | BULLISH, CHoCH | X1 | BULLISH_CHOCH | BULLISH_CHOCH | PASS |
| BB-04 | BEARISH, CHoCH | X1 | BEARISH_CHOCH | BEARISH_CHOCH | PASS |
| BB-05 | tickvol 10, 10, 10, 20, 20, 20; move start 2, break 5 | ma_start, ma_break, X2 | 10.00, 20.00, UP | 10.00, 20.00, UP | PASS |
| BB-06 | tickvol 20, 20, 20, 10, 10, 10; move start 2, break 5 | ma_start, ma_break, X2 | 20.00, 10.00, DOWN | 20.00, 10.00, DOWN | PASS |
| BB-07 | tickvol 10, 20, 30, 30, 20, 10; move start 2, break 5 | ma_start, ma_break, X2 | 20.00, 20.00, DOWN | 20.00, 20.00, DOWN | PASS |
| BB-08 | tickvol 1, 1, 1, 30, 10, 10, 10; move start 3, break 6 | ma_start, ma_break, X2 | 10.67, 10.00, DOWN | 10.67, 10.00, DOWN | PASS |
| BB-09 | tickvol 10, 10, 10, 1, 1, 40; move start 2, break 5 | ma_start, ma_break, X2 | 10.00, 14.00, UP | 10.00, 14.00, UP | PASS |
| BB-10 | tickvol 10, 10, 10, 20; move start 1, break 3 | ma_start, ma_break, X2 | no X2 | no X2 | PASS |
| BB-11 | BULLISH_BOS UP win; BULLISH_BOS UP win; BULLISH_BOS DOWN loss; BEARISH_BOS UP loss | BULLISH_BOS, UP | 9/13, ACCEPT | 9/13, ACCEPT | PASS |
|  |  | BULLISH_BOS, DOWN | 3/7, ACCEPT | 3/7, ACCEPT | PASS |
|  |  | BEARISH_BOS, UP | 3/7, ACCEPT | 3/7, ACCEPT | PASS |
|  |  | BEARISH_BOS, DOWN | 1/5, REJECT | 1/5, REJECT | PASS |
|  |  | BULLISH_CHOCH, UP | 3/5, ACCEPT | 3/5, ACCEPT | PASS |
|  |  | BULLISH_CHOCH, DOWN | 1/3, ACCEPT | 1/3, ACCEPT | PASS |
|  |  | BEARISH_CHOCH, UP | 3/5, ACCEPT | 3/5, ACCEPT | PASS |
|  |  | BEARISH_CHOCH, DOWN | 1/3, ACCEPT | 1/3, ACCEPT | PASS |
| BB-12 | BULLISH_BOS UP win; BULLISH_BOS UP loss; BEARISH_BOS DOWN loss; BEARISH_BOS DOWN loss | BULLISH_BOS, UP | 7/16, ACCEPT | 7/16, ACCEPT | PASS |
|  |  | BEARISH_BOS, DOWN | 7/88, REJECT | 7/88, REJECT | PASS |
|  |  | BEARISH_CHOCH, DOWN | 7/34, REJECT | 7/34, REJECT | PASS |
| BB-13 | (3/5, win), (3/5, loss), (2/5, win), (1/5, loss); threshold 1/3 | accepted | 3 | 3 | PASS |
|  |  | rejected | 1 | 1 | PASS |
|  |  | accepted_win_rate | 2/3 | 2/3 | PASS |
|  |  | overall_win_rate | 1/2 | 1/2 | PASS |
|  |  | precision | 2/3 | 2/3 | PASS |
|  |  | recall | 1 | 1 | PASS |
|  |  | f1 | 4/5 | 4/5 | PASS |
|  |  | auroc | 5/8 | 5/8 | PASS |
