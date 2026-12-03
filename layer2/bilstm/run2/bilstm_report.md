# Layer 2: Bi-LSTM Report, run 2

Written by `layer2/bilstm/run_bilstm.py`. Bi-LSTM filter (Section 3.4.4, Algorithm 3.7, Table 3.2), run 2, trained once per seed and frozen. Run 1 is kept unchanged in `layer2/bilstm/run1/`. The test split is not read. Tests: `../bilstm_test_report.md`. Settings: `config.json`. Loss curves: `loss_curves.png`.

**Result:** on the 32 validation orders, the 5-seed average accepts 19 and rejects 13; accepted win rate 10/19 (0.526) against 1/2 (0.500) for all validation orders; AUROC 149/256 (0.582).

## Setup

- **The only change from run 1:** after each seed's model is built, the dense layer's bias is set to ln(train wins / train losses) = ln(52/100) = -0.653926 (sigmoid = 52/152 = 0.3421), in place and without a random draw. Every other starting weight, the dropout masks and the batch order follow the same random stream as run 1.
- Input: `layer2/bilstm_features/bilstm_features.csv`: 152 train orders (52 wins), 32 validation orders (16 wins). Step t of the sequence is (z_dxy_t, z_spx_t, z_tnx_t); statics: direction, origin, x2, z_zone_size_atr.
- Model: bidirectional LSTM (3 inputs, hidden 16, 1 layer); final forward and backward states joined (32) plus the 4 statics (36), dropout 0.3, one dense layer, sigmoid. 2,725 weights.
- Training: BCE (no class weighting), Adam lr 0.001, batch 32, weights updated on train only. Early stopping on validation loss: strictly lower is an improvement, patience 10, max 100 epochs, best epoch's weights restored. Seeds [1, 2, 3, 4, 5], CPU, deterministic; torch 2.15.0+cpu.
- Losses are measured in eval mode (no dropout) over the full set, train and validation alike, from epoch 0 (before any training). Epoch 0 is logged only; it is never a candidate for the best epoch.
- Filter: P(win) = 64-bit average of the 5 seeds; ACCEPT when P ≥ float(1/3) = 0.3333333333333333. Measures are Baseline B's own (`layer2/baseline_b/naive_bayes.py`), with the same threshold value; AUROC counts a tied pair as half.
- Validation chose each seed's best epoch, so the validation measures are not from untouched data.

## Epoch 0 (before training)

| Seed | Train loss | Validation loss | Mean P(win), train | Mean P(win), validation |
|---|---|---|---|---|
| 1 | 0.638577 | 0.748580 | 0.3353 | 0.3234 |
| 2 | 0.643457 | 0.739963 | 0.3643 | 0.3662 |
| 3 | 0.646577 | 0.764573 | 0.3236 | 0.3125 |
| 4 | 0.638286 | 0.744398 | 0.3439 | 0.3488 |
| 5 | 0.644097 | 0.755100 | 0.3418 | 0.3405 |

## Training per seed

| Seed | Best epoch | Stopping epoch | Best validation loss | Train loss at the best epoch |
|---|---|---|---|---|
| 1 | 26 | 36 | 0.738770 | 0.616115 |
| 2 | 1 | 11 | 0.742290 | 0.642667 |
| 3 | 38 | 48 | 0.741570 | 0.607544 |
| 4 | 1 | 11 | 0.741145 | 0.637879 |
| 5 | 30 | 40 | 0.749914 | 0.621531 |

Every epoch of every seed, with the mean P(win) on train and validation: `epoch_log_seed_<seed>.csv`.

## Validation (32 orders, 16 wins)

| Run | Accepted | Rejected | Accepted win rate | Precision | Recall | F1 | AUROC |
|---|---|---|---|---|---|---|---|
| seed 1 | 13 | 19 | 9/13 = 9/13 (0.692) | 9/13 (0.692) | 9/16 = 9/16 (0.562) | 18/29 (0.621) | 157/256 (0.613) |
| seed 2 | 28 | 4 | 13/28 = 13/28 (0.464) | 13/28 (0.464) | 13/16 = 13/16 (0.812) | 13/22 (0.591) | 25/64 (0.391) |
| seed 3 | 12 | 20 | 7/12 = 7/12 (0.583) | 7/12 (0.583) | 7/16 = 7/16 (0.438) | 1/2 (0.500) | 155/256 (0.605) |
| seed 4 | 25 | 7 | 11/25 = 11/25 (0.440) | 11/25 (0.440) | 11/16 = 11/16 (0.688) | 22/41 (0.537) | 69/128 (0.539) |
| seed 5 | 19 | 13 | 9/19 = 9/19 (0.474) | 9/19 (0.474) | 9/16 = 9/16 (0.562) | 18/35 (0.514) | 113/256 (0.441) |
| **5-seed average** | 19 | 13 | 10/19 = 10/19 (0.526) | 10/19 (0.526) | 10/16 = 5/8 (0.625) | 4/7 (0.571) | 149/256 (0.582) |

Confusion matrix of the 5-seed average:

|  | Win | Loss | Total |
|---|---|---|---|
| Accepted | 10 | 9 | 19 |
| Rejected | 6 | 7 | 13 |
| **Total** | 16 | 16 | 32 |

## Spread across seeds

Mean and population std (divide by n) over the 5 seeds.

| Measure | Mean | Std | Per seed (1 to 5) |
|---|---|---|---|
| AUROC | 0.518 | 0.089 | 0.613, 0.391, 0.605, 0.539, 0.441 |
| Accepted | 19.4 | 6.3 | 13, 28, 12, 25, 19 |

## P(win) of the 5-seed average

| Split | Orders | Min | Median | Max | At or above 1/3 |
|---|---|---|---|---|---|
| train | 152 | 0.2909 | 0.3441 | 0.4558 | 105 of 152 |
| validation | 32 | 0.3196 | 0.3413 | 0.4104 | 19 of 32 |

Every validation order's probabilities and decision: `validation_predictions.csv`.

## Run 1 vs run 2

Run 1's figures are read from its own files in `layer2/bilstm/run1/`.

| Seed | Best epoch, run 1 | Best epoch, run 2 | Stopping epoch, run 1 | Stopping epoch, run 2 | Best validation loss, run 1 | Best validation loss, run 2 | Accepted, run 1 | Accepted, run 2 |
|---|---|---|---|---|---|---|---|---|
| seed 1 | 1 | 26 | 11 | 36 | 0.689275 | 0.738770 | 32 | 13 |
| seed 2 | 1 | 1 | 11 | 11 | 0.703569 | 0.742290 | 32 | 28 |
| seed 3 | 1 | 38 | 11 | 48 | 0.691591 | 0.741570 | 32 | 12 |
| seed 4 | 2 | 1 | 12 | 11 | 0.696818 | 0.741145 | 32 | 25 |
| seed 5 | 1 | 30 | 11 | 40 | 0.701718 | 0.749914 | 32 | 19 |

| 5-seed average | Accepted | Accepted win rate | AUROC |
|---|---|---|---|
| Run 1 | 32 | 16/32 = 1/2 (0.500) | 127/256 (0.496) |
| Run 2 | 19 | 10/19 = 10/19 (0.526) | 149/256 (0.582) |
