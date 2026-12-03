# Layer 2: Bi-LSTM Report

Written by `layer2/bilstm/run_bilstm.py`. Bi-LSTM filter (Section 3.4.4, Algorithm 3.7, Table 3.2), trained once per seed and frozen. The test split is not read. Tests: `bilstm_test_report.md`. Settings: `config.json`. Loss curves: `loss_curves.png`.

> **Warning:** the 5-seed average accepts every one of the 32 validation orders. As instructed, no setting was changed.

**Result:** on the 32 validation orders, the 5-seed average accepts 32 and rejects 0; accepted win rate 1/2 (0.500) against 1/2 (0.500) for all validation orders; AUROC 127/256 (0.496).

## Setup

- Input: `layer2/bilstm_features/bilstm_features.csv`: 152 train orders (52 wins), 32 validation orders (16 wins). Step t of the sequence is (z_dxy_t, z_spx_t, z_tnx_t); statics: direction, origin, x2, z_zone_size_atr.
- Model: bidirectional LSTM (3 inputs, hidden 16, 1 layer); final forward and backward states joined (32) plus the 4 statics (36), dropout 0.3, one dense layer, sigmoid. 2,725 weights.
- Training: BCE (no class weighting), Adam lr 0.001, batch 32, weights updated on train only. Early stopping on validation loss: strictly lower is an improvement, patience 10, max 100 epochs, best epoch's weights restored. Seeds [1, 2, 3, 4, 5], CPU, deterministic; torch 2.15.0+cpu.
- Losses are measured after each epoch in eval mode (no dropout) over the full set, train and validation alike.
- Filter: P(win) = 64-bit average of the 5 seeds; ACCEPT when P ≥ float(1/3) = 0.3333333333333333. Measures are Baseline B's own (`layer2/baseline_b/naive_bayes.py`), with the same threshold value; AUROC counts a tied pair as half.
- Validation chose each seed's best epoch, so the validation measures are not from untouched data.

## Training per seed

| Seed | Best epoch | Stopping epoch | Best validation loss | Train loss at the best epoch |
|---|---|---|---|---|
| 1 | 1 | 11 | 0.689275 | 0.662838 |
| 2 | 1 | 11 | 0.703569 | 0.680518 |
| 3 | 1 | 11 | 0.691591 | 0.680871 |
| 4 | 2 | 12 | 0.696818 | 0.691161 |
| 5 | 1 | 11 | 0.701718 | 0.685076 |

Every epoch of every seed: `epoch_log_seed_<seed>.csv`.

## Validation (32 orders, 16 wins)

| Run | Accepted | Rejected | Accepted win rate | Precision | Recall | F1 | AUROC |
|---|---|---|---|---|---|---|---|
| seed 1 | 32 | 0 | 16/32 = 1/2 (0.500) | 1/2 (0.500) | 16/16 = 1 (1.000) | 2/3 (0.667) | 161/256 (0.629) |
| seed 2 | 32 | 0 | 16/32 = 1/2 (0.500) | 1/2 (0.500) | 16/16 = 1 (1.000) | 2/3 (0.667) | 49/128 (0.383) |
| seed 3 | 32 | 0 | 16/32 = 1/2 (0.500) | 1/2 (0.500) | 16/16 = 1 (1.000) | 2/3 (0.667) | 151/256 (0.590) |
| seed 4 | 32 | 0 | 16/32 = 1/2 (0.500) | 1/2 (0.500) | 16/16 = 1 (1.000) | 2/3 (0.667) | 135/256 (0.527) |
| seed 5 | 32 | 0 | 16/32 = 1/2 (0.500) | 1/2 (0.500) | 16/16 = 1 (1.000) | 2/3 (0.667) | 57/128 (0.445) |
| **5-seed average** | 32 | 0 | 16/32 = 1/2 (0.500) | 1/2 (0.500) | 16/16 = 1 (1.000) | 2/3 (0.667) | 127/256 (0.496) |

Confusion matrix of the 5-seed average:

|  | Win | Loss | Total |
|---|---|---|---|
| Accepted | 16 | 16 | 32 |
| Rejected | 0 | 0 | 0 |
| **Total** | 16 | 16 | 32 |

## Spread across seeds

Mean and population std (divide by n) over the 5 seeds.

| Measure | Mean | Std | Per seed (1 to 5) |
|---|---|---|---|
| AUROC | 0.515 | 0.091 | 0.629, 0.383, 0.590, 0.527, 0.445 |
| Accepted | 32.0 | 0.0 | 32, 32, 32, 32, 32 |

## P(win) of the 5-seed average

| Split | Orders | Min | Median | Max | At or above 1/3 |
|---|---|---|---|---|---|
| train | 152 | 0.4426 | 0.4768 | 0.5392 | 152 of 152 |
| validation | 32 | 0.4504 | 0.4716 | 0.5281 | 32 of 32 |

Every validation order's probabilities and decision: `validation_predictions.csv`.
