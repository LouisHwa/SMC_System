# Back-test: Main Report

Written by `backtest/run_backtest.py`, run once on the test split (2026-02-24 to 2026-09-30, 35 filled orders). Configurations: A = Layer 1 alone (accepts every order), B = Baseline B (Naive Bayes on X1 and X2), C = the Bi-LSTM filter (run 2, 5-seed average). Everything is frozen; the Bi-LSTM is not retrained, and 16 and 24 points change outcomes only. Checks: `reports/check_report.md` (all passed). Tests: `reports/backtest_test_report.md`.

## Setup

- Start 10,000 USD; each trade risks 1% of the balance at its fill (including every trade closed by then). TP +2R, SL or BOTH −1R, VERTICAL (close − entry − spread) ÷ R for longs and (entry − close − spread) ÷ R for shorts. Overlapping trades allowed; at one timestamp, closes of earlier fills are booked before fills, and a trade closing on its own fill candle after them.
- Outcomes: Algorithm 3.6 with each spread (8, 16, 24 points). The spread moves the barriers only: a win is always +2R and a loss −1R, and a fill does not depend on the spread.
- Sharpe: mean ÷ population std of per-trade returns × √(trades per year), risk-free 0, 0.6 years (2026-02-24 to 2026-09-30, both days). Maximum drawdown from the running peak of the balance after each closed trade, 10,000 being the first peak.

## Table 1: Performance per configuration and spread

| Config | Spread | Trades | Wins | Win rate | Profit factor | Expectancy (R) | Total return | Max drawdown | Sharpe | Final balance |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 8 | 35 | 8 | 0.2286 | 0.5879 | -0.3143 | -10.68% | 14.98% | -1.905 | 8,932.06 |
| A | 16 | 35 | 8 | 0.2286 | 0.5879 | -0.3143 | -10.68% | 14.98% | -1.905 | 8,932.06 |
| A | 24 | 35 | 8 | 0.2286 | 0.5879 | -0.3143 | -10.68% | 14.98% | -1.905 | 8,932.06 |
| B | 8 | 5 | 1 | 0.2000 | 0.4976 | -0.4000 | -2.02% | 3.94% | -0.962 | 9,798.08 |
| B | 16 | 5 | 1 | 0.2000 | 0.4976 | -0.4000 | -2.02% | 3.94% | -0.962 | 9,798.08 |
| B | 24 | 5 | 1 | 0.2000 | 0.4976 | -0.4000 | -2.02% | 3.94% | -0.962 | 9,798.08 |
| C | 8 | 22 | 6 | 0.2727 | 0.7389 | -0.1818 | -4.11% | 8.73% | -0.824 | 9,588.80 |
| C | 16 | 22 | 6 | 0.2727 | 0.7389 | -0.1818 | -4.11% | 8.73% | -0.824 | 9,588.80 |
| C | 24 | 22 | 6 | 0.2727 | 0.7389 | -0.1818 | -4.11% | 8.73% | -0.824 | 9,588.80 |

### Classifier measures of B and C (labels from each spread's outcomes)

| Config | Spread | Accepted | Rejected | Accepted win rate | Precision | Recall | F1 | AUROC |
|---|---|---|---|---|---|---|---|---|
| B | 8 | 5 | 30 | 1/5 = 1/5 (0.200) | 1/5 (0.200) | 1/8 = 1/8 (0.125) | 2/13 (0.154) | 13/24 (0.542) |
| B | 16 | 5 | 30 | 1/5 = 1/5 (0.200) | 1/5 (0.200) | 1/8 = 1/8 (0.125) | 2/13 (0.154) | 13/24 (0.542) |
| B | 24 | 5 | 30 | 1/5 = 1/5 (0.200) | 1/5 (0.200) | 1/8 = 1/8 (0.125) | 2/13 (0.154) | 13/24 (0.542) |
| C | 8 | 22 | 13 | 6/22 = 3/11 (0.273) | 3/11 (0.273) | 6/8 = 3/4 (0.750) | 2/5 (0.400) | 59/108 (0.546) |
| C | 16 | 22 | 13 | 6/22 = 3/11 (0.273) | 3/11 (0.273) | 6/8 = 3/4 (0.750) | 2/5 (0.400) | 59/108 (0.546) |
| C | 24 | 22 | 13 | 6/22 = 3/11 (0.273) | 3/11 (0.273) | 6/8 = 3/4 (0.750) | 2/5 (0.400) | 59/108 (0.546) |

## Table 2: C against each baseline, 8 points

Difference = C − baseline. Win rate: two-proportion z-test (pooled), two-sided p, significant when p < 0.025. Sharpe, maximum drawdown and profit factor: paired bootstrap, 10,000 rounds, seed 1, 97.5% percentile interval of the difference, significant when it does not include 0. A lower maximum drawdown is better, so a negative difference favours C.

| Measure | Comparison | C | Baseline | Difference | Test | p or interval | Significant |
|---|---|---|---|---|---|---|---|
| Win rate | C vs A | 0.2727 | 0.2286 | 0.0442 | two-proportion z-test | z = 0.377, p = 0.7062 | no |
| Sharpe | C vs A | -0.824 | -1.905 | 1.081 | paired bootstrap | [-1.273, 3.341] (9,985 rounds) | no |
| Maximum drawdown | C vs A | 8.7299% | 14.9810% | -6.2511% | paired bootstrap | [-13.1731%, -0.1131%] (10,000 rounds) | **yes** |
| Profit factor | C vs A | 0.7389 | 0.5879 | 0.1510 | paired bootstrap | [-0.2421, 0.8684] (10,000 rounds) | no |
| Win rate | C vs B | 0.2727 | 0.2000 | 0.0727 | two-proportion z-test | z = 0.335, p = 0.7376 | no |
| Sharpe | C vs B | -0.824 | -0.962 | 0.138 | paired bootstrap | [-4.052, 2.880] (6,210 rounds) | no |
| Maximum drawdown | C vs B | 8.7299% | 3.9404% | 4.7895% | paired bootstrap | [-0.7526%, 14.7183%] (10,000 rounds) | no |
| Profit factor | C vs B | 0.7389 | 0.4976 | 0.2413 | paired bootstrap | [-3.1290, 1.4511] (9,850 rounds) | no |

At least one difference is significant at α = 0.025; see Table 2.

## Decision check

C collapses if it trades fewer than half of A's trades (35 ÷ 2 = 17.5). C trades 22, B trades 5.

**C does not collapse.**

## Limitations

- The z-test assumes independent groups, but C's trades are a subset of A's and overlap with B's, so its p-values are approximate.
- The spread only moves the barriers (Algorithm 3.6): it changes which barrier is hit, not what a hit pays, and it never stops a limit order from filling.
- 35 orders is a small sample: the intervals are wide.
- Bootstrap rounds where a measure is undefined are left out of that measure; the counts are in `reports/check_report.md`.

## Charts

- `charts/equity_curves.png`, `charts/drawdown.png`: A, B and C at 8 points.
- `charts/order_strip.png`: every test order, accepted or rejected by each configuration, win or loss.
- `charts/spread_check.png`: Sharpe and maximum drawdown at 8, 16 and 24 points.
