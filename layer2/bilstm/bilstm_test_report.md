# Layer 2: Bi-LSTM Test Report

Written by `layer2/bilstm/bilstm_tests.py`. Bi-LSTM training (Section 3.4.4, Algorithm 3.7). Every expected output was worked out by hand and fixed in the plan before the first run; none was changed to match the code.

**Result: 13 of 13 tests pass.**

## Setup

- BL-06 to BL-08 train on made-up data (40 train and 10 validation orders from a fixed generator), never on real orders. Settings there: hidden 16, 1 layer, dropout 0.3, lr 0.001, batch 32.
- BCE: loss = −[y·ln P + (1 − y)·ln(1 − P)], mean over the batch, rounded to 4 decimals.
- Early stopping: epochs count from 1; only a strictly lower validation loss is an improvement; stop at best epoch + patience, or at the maximum.
- Threshold: float(1/3) = 0.3333333333333333; ACCEPT when P is at or above it.

## Summary

| ID | Group | Case | Result |
|---|---|---|---|
| BL-01 | Data | Reshape: step t = (z_dxy_t, z_spx_t, z_tnx_t), and the 4 statics | PASS |
| BL-02 | Model | Weight count by hand | PASS |
| BL-03 | Training | BCE by hand | PASS |
| BL-04 | Training | Early stopping, patience 3: ties do not count, an improvement resets | PASS |
| BL-05 | Training | Early stopping at the maximum | PASS |
| BL-06 | Training | The best epoch's weights are restored | PASS |
| BL-07 | Training | Same seed twice gives identical probabilities; a different seed does not | PASS |
| BL-08 | Training | Validation labels changed: the weights after an epoch are unchanged | PASS |
| BL-09 | Filter | Averaging and the threshold, equality counts as ACCEPT | PASS |
| BL-10 | Run 2 bias | The starting bias by hand | PASS |
| BL-11 | Run 2 bias | With the bias set and nothing trained, sigmoid(bias) = the train win rate | PASS |
| BL-12 | Run 2 bias | The other starting weights are identical with and without the bias step | PASS |
| BL-13 | Run 2 bias | With the bias switched off, the code reproduces run 1 exactly | PASS |

## All checks

| ID | Input | Check | Expected | Actual | Result |
|---|---|---|---|---|---|
| BL-01 | z_dxy_t = 100 + t, z_spx_t = 200 + t, z_tnx_t = 300 + t; raw columns -1; direction 1, origin 0, x2 1, z_zone_size_atr -0.5 | shape | 20 x 3 | 20 x 3 | PASS |
|  |  | step 1 | (101, 201, 301) | (101, 201, 301) | PASS |
|  |  | step 2 | (102, 202, 302) | (102, 202, 302) | PASS |
|  |  | step 20 | (120, 220, 320) | (120, 220, 320) | PASS |
|  |  | statics | (1, 0, 1, -0.5) | (1, 0, 1, -0.5) | PASS |
| BL-02 | Per direction 4·16·3 + 4·16·16 + 64 + 64 = 1,344; two directions 2,688; dense 36 + 1 = 37 | LSTM | 2688 | 2688 | PASS |
|  |  | dense layer | 37 | 37 | PASS |
|  |  | total | 2725 | 2725 | PASS |
| BL-03 | (0.5, 1), (0.8, 1), (0.8, 0), (0.25, 0) | (0.5, 1) | 0.6931 | 0.6931 | PASS |
|  |  | (0.8, 1) | 0.2231 | 0.2231 | PASS |
|  |  | (0.8, 0) | 1.6094 | 1.6094 | PASS |
|  |  | (0.25, 0) | 0.2877 | 0.2877 | PASS |
|  |  | batch mean of the four | 0.7034 | 0.7034 | PASS |
| BL-04 | Validation losses 0.70, 0.65, 0.66, 0.65, 0.64, 0.64, 0.67, 0.66 (max 10 epochs) | result | best epoch 5, best loss 0.64, stop epoch 8 | best epoch 5, best loss 0.64, stop epoch 8 | PASS |
| BL-05 | Patience 3, max 5 epochs; losses 0.9, 0.8, 0.7, 0.6, 0.5 | result | best epoch 5, best loss 0.50, stop epoch 5 | best epoch 5, best loss 0.50, stop epoch 5 | PASS |
| BL-06 | Made-up data, seed 1, patience 2, max 6 epochs | restored model's validation loss vs logged best | equal | equal | PASS |
| BL-07 | Made-up data, 2 epochs, seeds 1, 1 and 2 | seed 1 twice | identical | identical | PASS |
|  |  | seed 1 vs seed 2 | different | different | PASS |
| BL-08 | Made-up data, seed 1, 1 epoch, validation labels as given and flipped | weights after the epoch | identical | identical | PASS |
|  |  | validation loss | different | different | PASS |
| BL-09 | Five runs' P: 0.30, 0.35, 0.40, 0.30, 0.35 and 0.30, 0.30, 0.35, 0.35, 0.30; threshold float(1/3) | average above | 0.3400, ACCEPT | 0.3400, ACCEPT | PASS |
|  |  | average below | 0.3200, REJECT | 0.3200, REJECT | PASS |
|  |  | exactly at the threshold (0.3333333333333333) | ACCEPT | ACCEPT | PASS |
|  |  | the next decimal below it | REJECT | REJECT | PASS |
| BL-10 | 52 wins and 100 losses: ln(52/100) = ln 0.52 | ln(52/100) | -0.6539 | -0.6539 | PASS |
| BL-11 | Seed 1 starting model; sigmoid(ln r) = r / (1 + r) = 0.52 / 1.52 = 52/152 | dense bias | -0.6539 | -0.6539 | PASS |
|  |  | sigmoid(bias) | 0.3421 | 0.3421 | PASS |
| BL-12 | Seed 1 starting model, built without and with the bias step | other starting weights | identical (2724 values) | identical (2724 values) | PASS |
|  |  | random generator state afterwards | identical | identical | PASS |
|  |  | dense bias | different | different | PASS |
| BL-13 | Seed 1, real train and validation orders, init_bias=None, epoch-0 logging on; against run1/bilstm_seed_1.pt | weights vs run1/bilstm_seed_1.pt | identical | identical | PASS |
|  |  | validation probabilities | identical | identical | PASS |
