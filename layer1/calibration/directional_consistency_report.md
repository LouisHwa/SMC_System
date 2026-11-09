# Layer 1: Directional Consistency Report

Written by `layer1/calibration/directional_consistency.py`. Methodology Section 3.3.7, third check. The H4 bias is rebuilt from `breaks_h4.csv` alone. Times are server time.

**Result: PASS.** Orders against the bias: 0. Disagreements: 0.

## Input files

| File | Rows |
|---|---|
| `layer1/output/breaks_h4.csv` | 153 |
| `layer1/output/zones.csv` | 817 |
| `layer1/output/orders.csv` | 442 |

## Orders

| Measure | Count |
|---|---|
| Orders checked | 442 |
| Orders against the bias | 0 |
| Orders with UNDEFINED bias | 0 |

## Zones

| Measure | Count |
|---|---|
| Zones checked | 817 |
| Aligned by the rebuilt bias | 442 |
| Zones that received an order | 442 |
| Disagreements | 0 |

## Zones removed by the alignment check

| Reason | Zones | Share of all zones |
|---|---|---|
| Bias opposite to the zone | 373 | 45.7% |
| Bias UNDEFINED (before the first H4 break) | 2 | 0.2% |
| **Total removed** | **375** | **45.9%** |
