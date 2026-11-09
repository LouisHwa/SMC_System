# Layer 1: Validation Order Block Selection Report, First Iteration

Written by `layer1/calibration/ob_selection_report.py validation_first`. It explains the order blocks behind `validation_first_report.md`.

- **Window:** `layer1/manual/second_manual_M15_validation.csv`, run on its own, M15 only.
- **Values:** c = 0.2, g = 0.4 (chosen by calibration), B = 0.1, P = 5.
- **Marks:** `layer1/manual/second_manual_M15_validation_first_marks.csv`.

## How a candle is checked

Each break's move runs from its move start to the candle before the break (O3). The candles are checked from the earliest, and the first that passes every step is the order block (O5):

1. **Opposing (O1):** a bearish candle for a bullish break, a bullish candle for a bearish break.
2. **Not used (O5):** a candle already chosen for an earlier break is skipped.
3. **Body (O1):** the body, |close − open|, is at least B × (high − low) of candle k. The Body column gives the body as a share of the range.
4. **Gap (O1):** pattern A from k to k+2, then pattern B from k+1 to k+3. The candles in between must not be opposing, and the gap must be above 0 and at least G = g × ATR(k). For a bullish break gap A = low(k+2) − high(k); for a bearish one, low(k) − high(k+2). Pattern B also needs k+2 to push away from k: for a bullish break it closes above high(k) and its low is not below low(k+1); for a bearish one it closes below low(k) and its high is not above high(k+1). The gap must complete by the break candle, or one candle after it if none completes by then.
5. **Untouched (O4):** no candle from the one that completes the gap (k+2 for A, k+3 for B) to the confirmation candle reaches candle k (a low at or below its high for a bullish break, a high at or above its low for a bearish one). The candles inside the gap are exempt. This is checked only when a gap qualifies.

**Passes up to g** is the largest gap of the two patterns divided by ATR(k): the candle meets the gap rule for any g up to that value. Only opposing candles are listed, plus your k. ★ = the code's order block, ◆ = yours. Times are server time (MM-DD HH:MM).

## Summary

| Break (code) | Your k | Code's k | Result |
|---|---|---|---|
| 09-27 12:15 bearish BOS | 09-27 11:45 | none | yours only |
| 09-28 17:30 bearish BOS | 09-27 18:45 | 09-28 17:00 | different k |
| 09-29 18:00 bearish BOS | none | 09-29 17:30 | code only |
| 10-02 12:00 bearish BOS | 10-02 11:15 | 10-02 11:15 | ✓ match |
| 10-03 02:00 bearish BOS | 10-02 21:00 | 10-03 01:45 | different k |
| 10-03 05:15 bearish BOS | none | 10-03 04:30 | code only |
| 10-04 14:00 bullish CHoCH | none | 10-04 13:30 | code only |
| 10-05 15:30 bearish CHoCH | none | 10-05 14:45 | code only |
| 10-09 01:00 bullish BOS | 10-06 17:45 | 10-06 23:00 | different k |
| 10-09 21:45 bullish BOS | 10-09 16:45 | 10-09 16:45 | ✓ match |
| 10-11 09:30 bullish BOS | 10-11 09:15 | 10-11 09:15 | same k, your break differs |
| 10-12 08:00 bullish BOS | none | 10-12 07:15 | code only |
| 10-12 16:00 bearish CHoCH | 10-12 15:15 | 10-12 15:15 | ✓ match |
| 10-13 07:00 bullish CHoCH | none | 10-13 06:30 | code only |
| 10-13 17:45 bullish BOS | 10-13 12:00 | none | yours only |
| 10-16 01:00 bearish CHoCH | none | 10-13 23:45 | code only |
| 10-16 15:15 bullish CHoCH | 10-16 11:45 | 10-16 11:45 | ✓ match |
| 10-17 13:00 bullish BOS | 10-17 11:45 | 10-17 09:30 | different k |
| 10-18 04:15 bullish BOS | 10-17 21:30 | 10-17 21:30 | ✓ match |
| 10-18 12:30 bullish BOS | 10-18 11:45 | none | yours only |
| 10-19 20:15 bullish CHoCH | 10-19 17:45 | 10-19 17:45 | ✓ match |
| 10-20 05:15 bullish BOS | 10-20 04:00 | none | yours only |
| 10-20 11:15 bullish BOS | 10-20 09:30 | 10-20 09:30 | ✓ match |
| 10-20 16:45 bullish BOS | none | 10-20 16:15 | code only |
| 10-23 02:45 bearish CHoCH | 10-20 19:15 | 10-20 19:15 | same k, your break differs |
| 10-24 13:30 bearish BOS | none | 10-24 11:45 | code only |
| 10-25 16:45 bullish CHoCH | 10-24 18:00 | 10-25 12:45 | different k |
| 10-26 07:00 bullish BOS | 10-25 23:30 | 10-25 23:30 | same k, your break differs |
| 10-26 15:15 bearish CHoCH | 10-26 13:00 | 10-26 13:00 | same k, your break differs |
| 10-27 20:30 bullish CHoCH | 10-27 19:15 | 10-26 17:15 | different k |

Marked breaks the code does not have:

- Your break 10-11 10:30 (bullish) is not a code break. Your k 10-11 09:15 lies in the move of the code break 10-11 09:30, shown below.
- Your break 10-20 05:30 (bullish) is not a code break. Your k 10-20 04:00 lies in the move of the code break 10-20 05:15, shown below.
- Your break 10-23 01:00 (bearish) is not a code break. Your k 10-20 19:15 lies in the move of the code break 10-23 02:45, shown below.
- Your break 10-26 07:30 (bullish) is not a code break. Your k 10-25 23:30 lies in the move of the code break 10-26 07:00, shown below.
- Your break 10-26 15:30 (bearish) is not a code break. Your k 10-26 13:00 lies in the move of the code break 10-26 15:15, shown below.

## Each break

### 09-27 12:15 bearish BOS

- **Broken level:** SL 1895.65, set by 09-27 08:15.
- **Move start (O3):** the highest high from 09-27 08:30 to the break candle: 1899.09 at 09-27 10:00. The move is 9 candles before the break.
- **Gap search ends at:** 09-27 12:30 (the candle after the break).
- **Code's order block:** none.
- **Your order block:** 09-27 11:45 (your break 09-27 12:15).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 09-27 10:15 | 1897.26 / 1898.51 / 1897.05 / 1897.29 | yes | 2% | -0.15 < 0.55 ✗ | -1.30 < 0.55 ✗ | none |  | body below B = 10% (O1) |
| 09-27 11:30 | 1896.12 / 1896.63 / 1895.87 / 1896.50 | yes | 50% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 09-27 11:45 ◆ | 1896.51 / 1897.11 / 1896.34 / 1896.64 | yes | 17% | 0.13 < 0.50 ✗ | -0.43 < 0.50 ✗ | 0.10 |  | no qualifying gap (O1) |

### 09-28 17:30 bearish BOS

- **Broken level:** SL 1872.54, set by 09-27 21:00.
- **Move start (O3):** the highest high from 09-27 21:15 to the break candle: 1879.55 at 09-28 15:30. The move is 8 candles before the break.
- **Gap search ends at:** 09-28 17:45 (the candle after the break).
- **Code's order block:** 09-28 17:00 (pattern B).
- **Your order block:** 09-27 18:45 (your break 09-28 17:30).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 09-27 18:45 ◆ | 1881.28 / 1882.45 / 1881.15 / 1881.50 |  |  |  |  |  |  | before the move start (O3) |
| 09-28 16:00 | 1872.40 / 1876.55 / 1872.37 / 1873.86 | yes | 35% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 09-28 16:15 | 1873.85 / 1875.23 / 1872.38 / 1874.81 | yes | 34% | -1.42 < 0.78 ✗ | -3.65, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 09-28 17:00 ★ | 1873.05 / 1876.49 / 1872.86 / 1875.36 | yes | 64% | 0.43 < 0.90 ✗ | 3.55 ≥ 0.90 ✓ | 1.57 | yes | **chosen** (pattern B) |

### 09-29 18:00 bearish BOS

- **Broken level:** SL 1857.67, set by 09-28 18:15.
- **Move start (O3):** the highest high from 09-28 18:30 to the break candle: 1879.87 at 09-29 16:15. The move is 7 candles before the break.
- **Gap search ends at:** 09-29 18:15 (the candle after the break).
- **Code's order block:** 09-29 17:30 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 09-29 17:30 ★ | 1859.42 / 1861.95 / 1859.11 / 1861.29 | yes | 66% | -1.96 < 1.23 ✗ | 2.25 ≥ 1.23 ✓ | 0.73 | yes | **chosen** (pattern B) |

### 10-02 12:00 bearish BOS

- **Broken level:** SL 1839.27, set by 10-02 08:45.
- **Move start (O3):** the highest high from 10-02 09:00 to the break candle: 1846.26 at 10-02 09:30. The move is 10 candles before the break.
- **Gap search ends at:** 10-02 12:00 (the break candle).
- **Code's order block:** 10-02 11:15 (pattern B).
- **Your order block:** 10-02 11:15 (your break 10-02 12:00).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-02 09:30 | 1843.60 / 1846.26 / 1843.60 / 1844.77 | yes | 44% | -2.47 < 0.65 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-02 10:00 | 1844.61 / 1846.07 / 1843.73 / 1844.80 | yes | 8% | 0.52 < 0.67 ✗ | 1.70 ≥ 0.67 ✓ | 1.02 | yes | body below B = 10% (O1) |
| 10-02 11:00 | 1839.81 / 1842.85 / 1839.72 / 1842.09 | yes | 73% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-02 11:15 ★ ◆ | 1842.09 / 1842.87 / 1841.52 / 1842.40 | yes | 23% | -0.64 < 0.73 ✗ | 2.46 ≥ 0.73 ✓ | 1.34 | yes | **chosen** (pattern B) |

### 10-03 02:00 bearish BOS

- **Broken level:** SL 1827.18, set by 10-02 17:30.
- **Move start (O3):** the highest high from 10-02 17:45 to the break candle: 1834.66 at 10-02 18:30. The move is 26 candles before the break.
- **Gap search ends at:** 10-03 02:15 (the candle after the break).
- **Code's order block:** 10-03 01:45 (pattern A).
- **Your order block:** 10-02 21:00 (your break 10-03 02:00).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-02 19:15 | 1831.24 / 1832.21 / 1830.54 / 1831.72 | yes | 29% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-02 19:30 | 1831.77 / 1833.24 / 1830.50 / 1832.45 | yes | 25% | -3.02 < 1.20 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-02 20:00 | 1831.65 / 1833.52 / 1831.35 / 1832.50 | yes | 39% | -1.37 < 1.14 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-02 20:30 | 1831.61 / 1832.72 / 1831.31 / 1832.23 | yes | 44% | -2.10 < 1.09 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-02 21:00 ◆ | 1831.94 / 1833.41 / 1831.21 / 1833.25 | yes | 60% | -0.69 < 1.03 ✗ | 0.36 < 1.03 ✗ | 0.14 |  | no qualifying gap (O1) |
| 10-02 22:30 | 1829.42 / 1830.50 / 1829.31 / 1829.74 | yes | 27% | -0.36 < 0.82 ✗ | 0.21 < 0.82 ✗ | 0.10 |  | no qualifying gap (O1) |
| 10-02 23:45 | 1827.85 / 1828.26 / 1827.73 / 1827.99 | yes | 26% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-03 01:00 | 1828.38 / 1829.57 / 1828.34 / 1828.94 | yes | 46% | -0.37 < 0.67 ✗ | -0.17 < 0.67 ✗ | none |  | no qualifying gap (O1) |
| 10-03 01:45 ★ | 1827.73 / 1828.75 / 1827.38 / 1828.18 | yes | 33% | 4.20 ≥ 0.62 ✓ | not closed by confirmation | 2.70 | yes | **chosen** (pattern A) |

### 10-03 05:15 bearish BOS

- **Broken level:** SL 1820.47, set by 10-03 02:15.
- **Move start (O3):** the highest high from 10-03 02:30 to the break candle: 1826.93 at 10-03 02:45. The move is 10 candles before the break.
- **Gap search ends at:** 10-03 05:15 (the break candle).
- **Code's order block:** 10-03 04:30 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-03 02:45 | 1824.41 / 1826.93 / 1824.41 / 1825.00 | yes | 23% | 0.09 < 0.80 ✗ | k+1 or k+2 also opposing | 0.04 |  | no qualifying gap (O1) |
| 10-03 03:15 | 1823.08 / 1824.32 / 1822.92 / 1823.10 | yes | 1% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-03 03:30 | 1823.10 / 1824.35 / 1822.17 / 1824.12 | yes | 47% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-03 03:45 | 1824.08 / 1825.09 / 1823.87 / 1824.74 | yes | 54% | -1.20 < 0.80 ✗ | -0.46 < 0.80 ✗ | none |  | no qualifying gap (O1) |
| 10-03 04:30 ★ | 1822.95 / 1823.70 / 1822.64 / 1823.50 | yes | 52% | -0.60 < 0.77 ✗ | 2.47 ≥ 0.77 ✓ | 1.28 | yes | **chosen** (pattern B) |

### 10-04 14:00 bullish CHoCH

- **Broken level:** SH 1823.85, set by 10-04 07:45.
- **Move start (O3):** the lowest low from 10-04 08:00 to the break candle: 1816.71 at 10-04 09:30. The move is 18 candles before the break.
- **Gap search ends at:** 10-04 14:15 (the candle after the break).
- **Code's order block:** 10-04 13:30 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-04 11:00 | 1823.09 / 1823.49 / 1822.20 / 1822.89 | yes | 16% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-04 11:15 | 1822.93 / 1823.23 / 1821.73 / 1821.73 | yes | 80% | -1.38 < 0.68 ✗ | -0.24, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-04 12:15 | 1823.13 / 1823.28 / 1821.89 / 1822.03 | yes | 79% | -1.84 < 0.70 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-04 12:45 | 1822.58 / 1823.54 / 1821.44 / 1822.15 | yes | 20% | -1.39 < 0.70 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-04 13:15 | 1822.69 / 1823.07 / 1822.15 / 1822.63 | yes | 7% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-04 13:30 ★ | 1822.59 / 1822.82 / 1821.85 / 1822.18 | yes | 42% | 0.05 < 0.66 ✗ | 1.03 ≥ 0.66 ✓ | 0.62 | yes | **chosen** (pattern B) |

### 10-05 15:30 bearish CHoCH

- **Broken level:** SL 1816.71, set by 10-04 09:30.
- **Move start (O3):** the highest high from 10-04 09:45 to the break candle: 1830.58 at 10-04 15:15. The move is 93 candles before the break.
- **Gap search ends at:** 10-05 15:30 (the break candle).
- **Code's order block:** 10-05 14:45 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-04 15:15 | 1825.25 / 1830.58 / 1825.25 / 1826.50 | yes | 23% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-04 15:30 | 1826.50 / 1828.31 / 1825.16 / 1827.88 | yes | 44% | -2.29 < 0.90 ✗ | -0.83, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-04 17:00 | 1820.36 / 1821.89 / 1817.16 / 1820.71 | yes | 7% | -4.35 < 1.10 ✗ | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-04 17:30 | 1819.03 / 1821.51 / 1817.75 / 1819.43 | yes | 11% | -6.09 < 1.14 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-04 18:00 | 1818.43 / 1823.84 / 1817.34 / 1822.91 | yes | 69% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-04 18:15 | 1822.89 / 1826.35 / 1822.76 / 1824.30 | yes | 39% | -2.68 < 1.24 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-04 18:45 | 1823.66 / 1825.44 / 1823.17 / 1823.84 | yes | 8% | -0.27 < 1.19 ✗ | -1.27 < 1.19 ✗ | none |  | body below B = 10% (O1) |
| 10-04 21:45 | 1817.18 / 1818.34 / 1816.79 / 1817.59 | yes | 26% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-04 22:00 | 1817.60 / 1818.85 / 1817.44 / 1818.82 | yes | 87% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-04 22:15 | 1818.81 / 1820.60 / 1818.68 / 1820.58 | yes | 92% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-04 22:30 | 1820.59 / 1823.23 / 1820.49 / 1822.81 | yes | 81% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-04 22:45 | 1822.81 / 1823.67 / 1822.72 / 1823.30 | yes | 52% | 0.84 ≥ 0.80 ✓ | 0.44 < 0.80 ✗ | 0.42 | touched at 10-05 02:00 | touched before confirmation (O4) |
| 10-04 23:45 | 1820.76 / 1821.36 / 1820.45 / 1821.24 | yes | 53% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 01:00 | 1821.05 / 1822.37 / 1821.05 / 1822.16 | yes | 84% | -1.19 < 0.68 ✗ | -0.80, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-05 01:45 | 1821.93 / 1822.38 / 1821.87 / 1822.36 | yes | 84% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 02:00 | 1822.36 / 1822.90 / 1822.35 / 1822.89 | yes | 96% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 02:15 | 1822.90 / 1823.68 / 1822.83 / 1823.66 | yes | 89% | -0.58 < 0.55 ✗ | -0.71 < 0.55 ✗ | none |  | no qualifying gap (O1) |
| 10-05 03:00 | 1822.58 / 1823.31 / 1822.44 / 1822.90 | yes | 37% | -1.47 < 0.53 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 03:30 | 1822.43 / 1823.91 / 1821.80 / 1823.46 | yes | 49% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 03:45 | 1823.46 / 1825.70 / 1823.28 / 1825.64 | yes | 90% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 04:00 | 1825.64 / 1827.38 / 1825.62 / 1827.15 | yes | 86% | -1.15 < 0.59 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 04:30 | 1826.16 / 1826.77 / 1825.81 / 1826.59 | yes | 45% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 04:45 | 1826.59 / 1828.17 / 1826.28 / 1828.08 | yes | 79% | -0.84 < 0.59 ✗ | 0.09, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-05 05:30 | 1826.35 / 1826.78 / 1826.10 / 1826.50 | yes | 22% | -0.57 < 0.55 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 06:00 | 1826.18 / 1826.67 / 1825.89 / 1826.66 | yes | 62% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 06:15 | 1826.66 / 1827.38 / 1826.41 / 1827.36 | yes | 72% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 06:30 | 1827.43 / 1828.47 / 1827.12 / 1828.41 | yes | 73% | -2.06 < 0.51 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 07:00 | 1828.36 / 1829.18 / 1828.20 / 1828.92 | yes | 57% | -0.61 < 0.48 ✗ | -0.46, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-05 08:15 | 1827.49 / 1828.21 / 1827.47 / 1828.02 | yes | 72% | -0.16 < 0.44 ✗ | -0.05 < 0.44 ✗ | none |  | no qualifying gap (O1) |
| 10-05 09:30 | 1823.54 / 1824.27 / 1823.30 / 1823.82 | yes | 29% | 0.46 < 0.49 ✗ | 0.08 < 0.49 ✗ | 0.38 |  | no qualifying gap (O1) |
| 10-05 10:30 | 1821.49 / 1822.46 / 1821.23 / 1821.55 | yes | 5% | -1.15 < 0.52 ✗ | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-05 11:00 | 1820.81 / 1822.38 / 1820.61 / 1822.21 | yes | 79% | -1.49 < 0.55 ✗ | 0.50, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-05 12:00 | 1819.87 / 1820.90 / 1819.65 / 1820.81 | yes | 75% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 12:15 | 1820.81 / 1822.22 / 1820.34 / 1821.88 | yes | 57% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 12:30 | 1821.88 / 1823.05 / 1821.74 / 1822.42 | yes | 41% | -0.47 < 0.55 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 13:00 | 1822.10 / 1822.21 / 1820.72 / 1822.21 | yes | 7% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-05 13:15 | 1822.21 / 1823.45 / 1822.21 / 1823.32 | yes | 90% | -1.21 < 0.55 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 13:45 | 1822.98 / 1823.42 / 1822.42 / 1823.23 | yes | 25% | 0.18 < 0.54 ✗ | -0.95 < 0.54 ✗ | 0.13 |  | no qualifying gap (O1) |
| 10-05 14:30 | 1821.20 / 1822.73 / 1820.25 / 1822.73 | yes | 62% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-05 14:45 ★ | 1822.73 / 1823.16 / 1821.88 / 1823.05 | yes | 25% | -1.35 < 0.57 ✗ | 1.42 ≥ 0.57 ✓ | 1.00 | yes | **chosen** (pattern B) |

### 10-09 01:00 bullish BOS

- **Broken level:** SH 1834.90, set by 10-06 18:45.
- **Move start (O3):** the lowest low from 10-06 19:00 to the break candle: 1828.81 at 10-06 20:00. The move is 16 candles before the break.
- **Gap search ends at:** 10-09 01:00 (the break candle).
- **Code's order block:** 10-06 23:00 (pattern B).
- **Your order block:** 10-06 17:45 (your break 10-09 01:00).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-06 17:45 ◆ | 1826.80 / 1827.75 / 1822.74 / 1823.59 |  |  |  |  |  |  | before the move start (O3) |
| 10-06 20:30 | 1831.29 / 1831.99 / 1830.65 / 1830.71 | yes | 43% | -0.50 < 1.29 ✗ | 0.24 < 1.29 ✗ | 0.07 |  | no qualifying gap (O1) |
| 10-06 21:30 | 1833.68 / 1834.01 / 1832.87 / 1832.96 | yes | 63% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-06 21:45 | 1832.96 / 1833.35 / 1831.66 / 1831.91 | yes | 62% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-06 22:00 | 1831.92 / 1832.03 / 1830.69 / 1831.00 | yes | 69% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-06 22:15 | 1831.15 / 1831.30 / 1830.08 / 1830.80 | yes | 29% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-06 22:30 | 1830.85 / 1831.40 / 1830.11 / 1830.46 | yes | 30% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-06 22:45 | 1830.46 / 1830.94 / 1829.16 / 1829.45 | yes | 57% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-06 23:00 ★ | 1829.44 / 1829.96 / 1829.13 / 1829.32 | yes | 14% | 0.20 < 0.91 ✗ | 1.08 ≥ 0.91 ✓ | 0.48 | yes | **chosen** (pattern B) |
| 10-06 23:45 | 1831.98 / 1832.14 / 1831.29 / 1831.75 | yes | 27% | not closed by confirmation | not closed by confirmation | none |  | no qualifying gap (O1) |

### 10-09 21:45 bullish BOS

- **Broken level:** SH 1855.24, set by 10-09 01:00.
- **Move start (O3):** the lowest low from 10-09 01:15 to the break candle: 1844.21 at 10-09 16:15. The move is 22 candles before the break.
- **Gap search ends at:** 10-09 21:45 (the break candle).
- **Code's order block:** 10-09 16:45 (pattern B).
- **Your order block:** 10-09 16:45 (your break 10-09 21:45).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-09 16:15 | 1846.35 / 1846.43 / 1844.21 / 1845.52 | yes | 37% | -1.56 < 0.78 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-09 16:45 ★ ◆ | 1847.89 / 1847.98 / 1844.87 / 1845.33 | yes | 82% | -0.75 < 0.85 ✗ | 2.34 ≥ 0.85 ✓ | 1.10 | yes | **chosen** (pattern B) |
| 10-09 18:45 | 1852.82 / 1853.24 / 1851.03 / 1851.60 | yes | 55% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-09 19:00 | 1851.60 / 1851.80 / 1849.37 / 1849.39 | yes | 91% | -2.94 < 0.90 ✗ | -0.92, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-09 19:45 | 1850.06 / 1850.43 / 1849.55 / 1850.05 | yes | 1% | 0.01 < 0.83 ✗ | k+1 or k+2 also opposing | 0.00 |  | body below B = 10% (O1) |
| 10-09 20:15 | 1850.72 / 1851.80 / 1850.44 / 1850.64 | yes | 6% | 2.20 ≥ 0.78 ✓ | k+1 or k+2 also opposing | 1.13 | yes | body below B = 10% (O1) |
| 10-09 20:45 | 1854.94 / 1855.48 / 1854.00 / 1854.50 | yes | 30% | -0.83 < 0.84 ✗ | -0.51, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-09 21:30 | 1855.37 / 1855.50 / 1854.96 / 1855.19 | yes | 33% | not closed by confirmation | not closed by confirmation | none |  | no qualifying gap (O1) |

### 10-11 09:30 bullish BOS

- **Broken level:** SH 1862.80, set by 10-10 20:00.
- **Move start (O3):** the lowest low from 10-10 20:15 to the break candle: 1858.13 at 10-10 21:00. The move is 46 candles before the break.
- **Gap search ends at:** 10-11 09:45 (the candle after the break).
- **Code's order block:** 10-11 09:15 (pattern A).
- **Your order block:** 10-11 09:15 (your break 10-11 10:30).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-10 21:30 | 1860.09 / 1860.20 / 1859.54 / 1859.96 | yes | 20% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-10 21:45 | 1859.96 / 1860.23 / 1858.90 / 1859.39 | yes | 43% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-10 22:00 | 1859.41 / 1859.81 / 1859.02 / 1859.05 | yes | 46% | -0.34 < 0.76 ✗ | -0.02 < 0.76 ✗ | none |  | no qualifying gap (O1) |
| 10-10 23:15 | 1860.68 / 1860.75 / 1860.37 / 1860.41 | yes | 71% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-10 23:30 | 1860.41 / 1860.54 / 1859.84 / 1859.93 | yes | 69% | -1.09 < 0.60 ✗ | -0.14, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-11 01:15 | 1860.36 / 1860.45 / 1859.98 / 1860.02 | yes | 72% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-11 01:30 | 1860.03 / 1860.03 / 1859.34 / 1859.44 | yes | 86% | -0.25 < 0.51 ✗ | 0.18 < 0.51 ✗ | 0.14 |  | no qualifying gap (O1) |
| 10-11 02:15 | 1860.43 / 1860.74 / 1859.99 / 1860.27 | yes | 21% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-11 02:30 | 1860.28 / 1860.50 / 1860.00 / 1860.10 | yes | 36% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-11 02:45 | 1860.10 / 1860.25 / 1859.65 / 1859.68 | yes | 70% | 0.35 < 0.43 ✗ | k+1 or k+2 also opposing | 0.33 |  | no qualifying gap (O1) |
| 10-11 03:15 | 1861.04 / 1861.45 / 1860.60 / 1860.77 | yes | 32% | -0.46 < 0.44 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-11 03:45 | 1861.36 / 1861.67 / 1860.99 / 1861.04 | yes | 47% | -1.37 < 0.43 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-11 04:15 | 1861.58 / 1861.76 / 1860.30 / 1860.77 | yes | 55% | -0.62 < 0.46 ✗ | -1.70, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-11 05:00 | 1861.63 / 1861.64 / 1859.85 / 1859.93 | yes | 95% | -1.23 < 0.46 ✗ | -0.16, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-11 06:00 | 1861.44 / 1861.50 / 1860.54 / 1860.71 | yes | 76% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-11 06:15 | 1860.71 / 1861.05 / 1860.21 / 1860.64 | yes | 8% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-11 06:30 | 1860.64 / 1860.92 / 1860.38 / 1860.40 | yes | 44% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-11 06:45 | 1860.40 / 1860.40 / 1859.75 / 1860.11 | yes | 45% | -0.65 < 0.42 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-11 07:15 | 1860.22 / 1860.70 / 1859.75 / 1859.78 | yes | 46% | -1.17 < 0.40 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-11 07:45 | 1859.95 / 1860.16 / 1859.53 / 1859.71 | yes | 38% | -0.87 < 0.39 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-11 08:15 | 1860.18 / 1860.47 / 1859.29 / 1859.77 | yes | 35% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-11 08:30 | 1859.77 / 1860.65 / 1858.72 / 1858.85 | yes | 48% | -1.86 < 0.41 ✗ | 0.43, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-11 09:15 ★ ◆ | 1860.37 / 1860.73 / 1859.99 / 1860.26 | yes | 15% | 1.70 ≥ 0.42 ✓ | not closed by confirmation | 1.61 | yes | **chosen** (pattern A) |

### 10-12 08:00 bullish BOS

- **Broken level:** SH 1878.78, set by 10-12 04:30.
- **Move start (O3):** the lowest low from 10-12 04:45 to the break candle: 1875.64 at 10-12 05:30. The move is 10 candles before the break.
- **Gap search ends at:** 10-12 08:00 (the break candle).
- **Code's order block:** 10-12 07:15 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-12 06:45 | 1877.75 / 1877.92 / 1876.71 / 1877.70 | yes | 4% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-12 07:00 | 1877.70 / 1877.79 / 1877.16 / 1877.31 | yes | 62% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-12 07:15 ★ | 1877.31 / 1877.68 / 1877.20 / 1877.21 | yes | 21% | -0.37 < 0.46 ✗ | 0.71 ≥ 0.46 ✓ | 0.62 | yes | **chosen** (pattern B) |

### 10-12 16:00 bearish CHoCH

- **Broken level:** SL 1878.63, set by 10-12 11:00.
- **Move start (O3):** the highest high from 10-12 11:15 to the break candle: 1885.00 at 10-12 15:15. The move is 3 candles before the break.
- **Gap search ends at:** 10-12 16:00 (the break candle).
- **Code's order block:** 10-12 15:15 (pattern A).
- **Your order block:** 10-12 15:15 (your break 10-12 16:00).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-12 15:15 ★ ◆ | 1883.39 / 1885.00 / 1882.60 / 1884.32 | yes | 39% | 2.43 ≥ 0.62 ✓ | k+1 or k+2 also opposing | 1.57 | yes | **chosen** (pattern A) |
| 10-12 15:45 | 1878.84 / 1880.17 / 1877.35 / 1879.07 | yes | 8% | not closed by confirmation | not closed by confirmation | none |  | body below B = 10% (O1) |

### 10-13 07:00 bullish CHoCH

- **Broken level:** SH 1873.69, set by 10-12 19:00.
- **Move start (O3):** the lowest low from 10-12 19:15 to the break candle: 1865.25 at 10-13 01:00. The move is 24 candles before the break.
- **Gap search ends at:** 10-13 07:15 (the candle after the break).
- **Code's order block:** 10-13 06:30 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-13 01:15 | 1869.65 / 1869.71 / 1869.16 / 1869.50 | yes | 27% | -0.10 < 0.63 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-13 01:45 | 1871.14 / 1871.14 / 1869.61 / 1869.69 | yes | 95% | -0.82 < 0.63 ✗ | -0.03, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-13 02:30 | 1870.90 / 1871.25 / 1870.65 / 1870.81 | yes | 15% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-13 02:45 | 1870.81 / 1871.13 / 1870.55 / 1870.59 | yes | 38% | -0.29 < 0.54 ✗ | -1.44 < 0.54 ✗ | none |  | no qualifying gap (O1) |
| 10-13 04:00 | 1872.57 / 1872.98 / 1871.83 / 1871.92 | yes | 57% | -1.53 < 0.53 ✗ | -1.69, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-13 04:45 | 1872.18 / 1872.20 / 1871.35 / 1871.98 | yes | 24% | 0.33 < 0.51 ✗ | -0.21 < 0.51 ✗ | 0.26 |  | no qualifying gap (O1) |
| 10-13 05:30 | 1873.12 / 1873.65 / 1872.50 / 1872.92 | yes | 17% | -0.55 < 0.50 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-13 06:00 | 1873.40 / 1874.02 / 1873.10 / 1873.10 | yes | 33% | -0.63 < 0.47 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-13 06:30 ★ | 1873.64 / 1873.96 / 1873.39 / 1873.51 | yes | 23% | -0.38 < 0.45 ✗ | 0.51 ≥ 0.45 ✓ | 0.45 | yes | **chosen** (pattern B) |

### 10-13 17:45 bullish BOS

- **Broken level:** SH 1919.18, set by 10-13 15:30.
- **Move start (O3):** the lowest low from 10-13 15:45 to the break candle: 1905.56 at 10-13 16:30. The move is 5 candles before the break.
- **Gap search ends at:** 10-13 18:00 (the candle after the break).
- **Code's order block:** none.
- **Your order block:** 10-13 12:00 (your break 10-13 17:45).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-13 12:00 ◆ | 1883.78 / 1884.07 / 1882.47 / 1882.96 |  |  |  |  |  |  | before the move start (O3) |
| 10-13 16:30 | 1907.46 / 1910.78 / 1905.56 / 1905.83 | yes | 31% | -2.73 < 1.59 ✗ | -0.17 < 1.59 ✗ | none |  | no qualifying gap (O1) |

### 10-16 01:00 bearish CHoCH

- **Broken level:** SL 1927.66, set by 10-13 21:30.
- **Move start (O3):** the highest high from 10-13 21:45 to the break candle: 1932.39 at 10-13 23:45. The move is 1 candles before the break.
- **Gap search ends at:** 10-16 01:15 (the candle after the break).
- **Code's order block:** 10-13 23:45 (pattern A).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-13 23:45 ★ | 1928.88 / 1932.39 / 1928.74 / 1932.39 | yes | 96% | 3.65 ≥ 0.86 ✓ | not closed by confirmation | 1.69 | yes | **chosen** (pattern A) |

### 10-16 15:15 bullish CHoCH

- **Broken level:** SH 1920.43, set by 10-16 07:00.
- **Move start (O3):** the lowest low from 10-16 07:15 to the break candle: 1908.20 at 10-16 10:00. The move is 21 candles before the break.
- **Gap search ends at:** 10-16 15:15 (the break candle).
- **Code's order block:** 10-16 11:45 (pattern B).
- **Your order block:** 10-16 11:45 (your break 10-16 15:15).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-16 10:30 | 1911.27 / 1912.23 / 1910.06 / 1910.51 | yes | 35% | -0.81 < 0.85 ✗ | -1.90 < 0.85 ✗ | none |  | no qualifying gap (O1) |
| 10-16 11:15 | 1912.73 / 1913.39 / 1909.95 / 1910.37 | yes | 69% | -2.19 < 0.87 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-16 11:45 ★ ◆ | 1912.87 / 1913.10 / 1911.20 / 1911.61 | yes | 66% | -0.13 < 0.88 ✗ | 0.90 ≥ 0.88 ✓ | 0.41 | yes | **chosen** (pattern B) |
| 10-16 13:00 | 1916.17 / 1916.95 / 1914.52 / 1915.64 | yes | 22% | -0.97 < 0.85 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-16 13:30 | 1917.31 / 1917.67 / 1915.98 / 1916.15 | yes | 69% | -1.41 < 0.84 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-16 14:00 | 1918.02 / 1918.30 / 1916.26 / 1916.94 | yes | 53% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-16 14:15 | 1916.94 / 1917.22 / 1915.30 / 1916.13 | yes | 42% | -2.42 < 0.85 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-16 14:45 | 1916.18 / 1916.21 / 1914.80 / 1915.62 | yes | 40% | 0.33 < 0.81 ✗ | not closed by confirmation | 0.16 |  | no qualifying gap (O1) |

### 10-17 13:00 bullish BOS

- **Broken level:** SH 1924.61, set by 10-16 15:15.
- **Move start (O3):** the lowest low from 10-16 15:30 to the break candle: 1912.40 at 10-17 05:15. The move is 31 candles before the break.
- **Gap search ends at:** 10-17 13:00 (the break candle).
- **Code's order block:** 10-17 09:30 (pattern B).
- **Your order block:** 10-17 11:45 (your break 10-17 13:00).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-17 05:15 | 1914.17 / 1914.30 / 1912.40 / 1912.50 | yes | 88% | -0.63 < 0.64 ✗ | -0.21 < 0.64 ✗ | none |  | no qualifying gap (O1) |
| 10-17 06:15 | 1915.59 / 1915.70 / 1914.33 / 1915.19 | yes | 29% | -0.08 < 0.63 ✗ | -0.91 < 0.63 ✗ | none |  | no qualifying gap (O1) |
| 10-17 07:00 | 1916.88 / 1916.99 / 1915.37 / 1915.45 | yes | 88% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-17 07:15 | 1915.45 / 1915.97 / 1914.52 / 1915.06 | yes | 27% | -1.42 < 0.62 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-17 07:45 | 1915.43 / 1915.89 / 1914.55 / 1914.68 | yes | 56% | -0.14 < 0.59 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-17 08:15 | 1916.13 / 1916.35 / 1915.75 / 1915.76 | yes | 62% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-17 08:30 | 1915.74 / 1915.77 / 1914.91 / 1915.12 | yes | 72% | 0.41 < 0.57 ✗ | -1.08 < 0.57 ✗ | 0.29 |  | no qualifying gap (O1) |
| 10-17 09:15 | 1917.81 / 1918.06 / 1915.72 / 1917.52 | yes | 12% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-17 09:30 ★ | 1917.52 / 1917.69 / 1916.70 / 1917.33 | yes | 19% | -0.52 < 0.60 ✗ | 1.24 ≥ 0.60 ✓ | 0.82 | yes | **chosen** (pattern B) |
| 10-17 10:30 | 1919.74 / 1920.27 / 1918.12 / 1919.55 | yes | 9% | -1.63 < 0.65 ✗ | -2.38, but k+2 does not push ✗ | none |  | body below B = 10% (O1) |
| 10-17 11:15 | 1920.11 / 1920.15 / 1919.01 / 1919.73 | yes | 33% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-17 11:30 | 1919.81 / 1920.55 / 1918.70 / 1919.65 | yes | 9% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-17 11:45 ◆ | 1919.66 / 1919.73 / 1918.67 / 1919.27 | yes | 37% | 0.82 ≥ 0.64 ✓ | 0.98 ≥ 0.64 ✓ | 0.61 | yes | passes, but a candle before it was chosen |
| 10-17 12:30 | 1922.81 / 1923.66 / 1922.03 / 1922.46 | yes | 21% | -1.09 < 0.69 ✗ | not closed by confirmation | none |  | no qualifying gap (O1) |

### 10-18 04:15 bullish BOS

- **Broken level:** SH 1931.61, set by 10-17 16:45.
- **Move start (O3):** the lowest low from 10-17 17:00 to the break candle: 1919.17 at 10-17 21:15. The move is 24 candles before the break.
- **Gap search ends at:** 10-18 04:15 (the break candle).
- **Code's order block:** 10-17 21:30 (pattern B).
- **Your order block:** 10-17 21:30 (your break 10-18 04:15).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-17 21:15 | 1920.77 / 1921.01 / 1919.17 / 1920.35 | yes | 23% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-17 21:30 ★ ◆ | 1920.36 / 1921.05 / 1919.67 / 1919.87 | yes | 36% | 0.81 < 0.96 ✗ | 1.68 ≥ 0.96 ✓ | 0.70 | yes | **chosen** (pattern B) |
| 10-17 22:30 | 1924.53 / 1924.57 / 1923.51 / 1923.64 | yes | 84% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-17 22:45 | 1923.65 / 1923.79 / 1922.62 / 1922.62 | yes | 88% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-17 23:00 | 1922.64 / 1922.98 / 1922.16 / 1922.31 | yes | 40% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-17 23:15 | 1922.28 / 1922.64 / 1922.23 / 1922.24 | yes | 10% | 0.19 < 0.77 ✗ | k+1 or k+2 also opposing | 0.10 |  | body below B = 10% (O1) |
| 10-17 23:45 | 1923.27 / 1923.28 / 1922.83 / 1923.14 | yes | 29% | 0.33 < 0.71 ✗ | 0.86 ≥ 0.71 ✓ | 0.49 | yes | passes, but a candle before it was chosen |
| 10-18 01:45 | 1925.22 / 1925.54 / 1924.81 / 1924.86 | yes | 49% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-18 02:00 | 1924.90 / 1925.23 / 1924.11 / 1924.38 | yes | 46% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-18 02:15 | 1924.38 / 1924.41 / 1924.09 / 1924.21 | yes | 53% | -0.05 < 0.57 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-18 02:45 | 1924.98 / 1925.24 / 1924.36 / 1924.72 | yes | 30% | 0.40 < 0.56 ✗ | -0.29 < 0.56 ✗ | 0.29 |  | no qualifying gap (O1) |
| 10-18 03:45 | 1927.93 / 1928.21 / 1926.86 / 1927.40 | yes | 39% | 0.91 ≥ 0.61 ✓ | not closed by confirmation | 0.60 | yes | passes, but a candle before it was chosen |

### 10-18 12:30 bullish BOS

- **Broken level:** SH 1942.71, set by 10-18 05:00.
- **Move start (O3):** the lowest low from 10-18 05:15 to the break candle: 1935.11 at 10-18 09:45. The move is 11 candles before the break.
- **Gap search ends at:** 10-18 12:45 (the candle after the break).
- **Code's order block:** none.
- **Your order block:** 10-18 11:45 (your break 10-18 12:30).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-18 09:45 | 1936.42 / 1936.46 / 1935.11 / 1936.11 | yes | 23% | -0.87 < 0.74 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-18 10:15 | 1938.56 / 1938.73 / 1935.59 / 1936.42 | yes | 68% | -1.37 < 0.80 ✗ | -0.99 < 0.80 ✗ | none |  | no qualifying gap (O1) |
| 10-18 11:00 | 1939.64 / 1939.73 / 1937.30 / 1938.25 | yes | 57% | -1.53 < 0.84 ✗ | -0.96, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-18 11:45 ◆ | 1938.74 / 1939.74 / 1938.04 / 1938.43 | yes | 18% | -0.98 < 0.79 ✗ | 0.66 < 0.79 ✗ | 0.34 |  | no qualifying gap (O1) |

### 10-19 20:15 bullish CHoCH

- **Broken level:** SH 1962.66, set by 10-18 16:45.
- **Move start (O3):** the lowest low from 10-18 17:00 to the break candle: 1938.30 at 10-18 18:00. The move is 101 candles before the break.
- **Gap search ends at:** 10-19 20:15 (the break candle).
- **Code's order block:** 10-19 17:45 (pattern A).
- **Your order block:** 10-19 17:45 (your break 10-19 20:15).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-18 18:00 | 1946.99 / 1947.44 / 1938.30 / 1941.32 | yes | 62% | -4.94 < 1.66 ✗ | -1.42, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-18 20:30 | 1955.32 / 1955.68 / 1953.84 / 1954.46 | yes | 47% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-18 20:45 | 1954.46 / 1955.15 / 1953.99 / 1954.04 | yes | 36% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-18 21:00 | 1954.05 / 1954.19 / 1950.02 / 1950.26 | yes | 91% | -4.52 < 1.32 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-18 21:30 | 1950.69 / 1950.95 / 1949.67 / 1950.60 | yes | 7% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-18 21:45 | 1950.61 / 1951.52 / 1949.90 / 1950.58 | yes | 2% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-18 22:00 | 1950.56 / 1951.23 / 1948.59 / 1950.32 | yes | 9% | -1.02 < 1.18 ✗ | -0.69 < 1.18 ✗ | none |  | body below B = 10% (O1) |
| 10-18 22:45 | 1951.27 / 1951.66 / 1950.27 / 1950.38 | yes | 64% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-18 23:00 | 1950.47 / 1950.65 / 1948.60 / 1949.25 | yes | 60% | -2.35 < 1.02 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-18 23:30 | 1949.28 / 1949.76 / 1948.30 / 1948.77 | yes | 35% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-18 23:45 | 1948.78 / 1948.98 / 1947.45 / 1947.53 | yes | 82% | 0.77 < 0.91 ✗ | -0.60 < 0.91 ✗ | 0.34 |  | no qualifying gap (O1) |
| 10-19 01:30 | 1950.58 / 1950.67 / 1949.85 / 1949.85 | yes | 89% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 01:45 | 1949.83 / 1949.92 / 1949.46 / 1949.71 | yes | 26% | 0.01 < 0.82 ✗ | k+1 or k+2 also opposing | 0.00 |  | no qualifying gap (O1) |
| 10-19 02:15 | 1951.14 / 1951.15 / 1949.93 / 1949.97 | yes | 96% | -1.24 < 0.78 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 02:45 | 1950.99 / 1951.65 / 1949.91 / 1950.82 | yes | 10% | 0.22 < 0.76 ✗ | k+1 or k+2 also opposing | 0.12 |  | body below B = 10% (O1) |
| 10-19 03:15 | 1952.14 / 1953.33 / 1951.87 / 1951.95 | yes | 13% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 03:30 | 1951.95 / 1952.68 / 1948.70 / 1949.07 | yes | 72% | -3.24 < 0.79 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 04:00 | 1950.24 / 1951.29 / 1949.44 / 1950.07 | yes | 9% | -5.00 < 0.79 ✗ | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-19 04:30 | 1950.53 / 1950.56 / 1946.29 / 1947.85 | yes | 63% | -2.77 < 0.85 ✗ | -0.39, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-19 05:30 | 1948.99 / 1949.14 / 1947.75 / 1948.69 | yes | 22% | 0.00 < 0.76 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 06:00 | 1949.63 / 1950.71 / 1949.14 / 1949.18 | yes | 29% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 06:15 | 1949.18 / 1949.40 / 1947.32 / 1947.63 | yes | 75% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 06:30 | 1947.67 / 1948.08 / 1945.80 / 1945.80 | yes | 82% | -2.74 < 0.75 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 07:00 | 1946.35 / 1946.41 / 1945.34 / 1946.08 | yes | 25% | -0.69 < 0.71 ✗ | -0.11 < 0.71 ✗ | none |  | no qualifying gap (O1) |
| 10-19 08:00 | 1948.17 / 1948.18 / 1946.93 / 1948.00 | yes | 14% | -1.32 < 0.69 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 08:30 | 1948.24 / 1949.30 / 1946.86 / 1946.93 | yes | 54% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 08:45 | 1946.92 / 1947.89 / 1945.93 / 1946.90 | yes | 1% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-19 09:00 | 1946.91 / 1947.20 / 1945.64 / 1945.80 | yes | 71% | -1.53 < 0.70 ✗ | -1.60 < 0.70 ✗ | none |  | no qualifying gap (O1) |
| 10-19 10:30 | 1951.72 / 1951.73 / 1950.37 / 1951.30 | yes | 31% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 10:45 | 1951.33 / 1952.81 / 1949.40 / 1949.50 | yes | 54% | -3.41 < 0.78 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 11:15 | 1953.36 / 1953.57 / 1949.40 / 1950.07 | yes | 79% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 11:30 | 1950.07 / 1950.69 / 1948.06 / 1948.69 | yes | 52% | -1.22 < 0.94 ✗ | -2.06, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-19 12:15 | 1950.12 / 1950.15 / 1947.87 / 1948.15 | yes | 86% | -1.43 < 0.89 ✗ | 0.00 < 0.89 ✗ | none |  | no qualifying gap (O1) |
| 10-19 13:00 | 1950.72 / 1951.05 / 1949.93 / 1950.32 | yes | 36% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 13:15 | 1950.37 / 1950.49 / 1949.00 / 1949.86 | yes | 34% | 0.25 < 0.82 ✗ | -0.82 < 0.82 ✗ | 0.12 |  | no qualifying gap (O1) |
| 10-19 14:15 | 1951.13 / 1951.32 / 1949.62 / 1949.87 | yes | 74% | -0.66 < 0.74 ✗ | -0.22 < 0.74 ✗ | none |  | no qualifying gap (O1) |
| 10-19 15:00 | 1952.21 / 1953.82 / 1951.10 / 1951.22 | yes | 36% | -2.48 < 0.76 ✗ | -0.91 < 0.76 ✗ | none |  | no qualifying gap (O1) |
| 10-19 15:45 | 1955.23 / 1956.66 / 1954.27 / 1954.84 | yes | 16% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 16:00 | 1954.85 / 1954.85 / 1951.65 / 1951.65 | yes | 100% | -4.82 < 0.96 ✗ | -1.34, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-19 17:00 | 1954.42 / 1955.19 / 1950.72 / 1952.31 | yes | 47% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 17:15 | 1952.29 / 1952.69 / 1950.78 / 1952.15 | yes | 7% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-19 17:30 | 1952.05 / 1953.22 / 1949.84 / 1950.97 | yes | 32% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 17:45 ★ ◆ | 1950.96 / 1951.45 / 1949.81 / 1950.34 | yes | 38% | 2.83 ≥ 1.10 ✓ | 1.15 ≥ 1.10 ✓ | 1.03 | yes | **chosen** (pattern A) |
| 10-19 18:45 | 1959.65 / 1959.87 / 1955.19 / 1956.20 | yes | 74% | -4.69 < 1.22 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-19 19:15 | 1959.41 / 1960.41 / 1955.18 / 1956.25 | yes | 60% | -4.20 < 1.41 ✗ | 3.38 ≥ 1.41 ✓ | 0.96 | yes | passes, but a candle before it was chosen |

### 10-20 05:15 bullish BOS

- **Broken level:** SH 1977.72, set by 10-19 22:15.
- **Move start (O3):** the lowest low from 10-19 22:30 to the break candle: 1972.03 at 10-20 04:00. The move is 5 candles before the break.
- **Gap search ends at:** 10-20 05:30 (the candle after the break).
- **Code's order block:** none.
- **Your order block:** 10-20 04:00 (your break 10-20 05:30).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-20 04:00 ◆ | 1974.97 / 1975.64 / 1972.03 / 1973.24 | yes | 48% | -1.93 < 1.24 ✗ | 0.82 < 1.24 ✗ | 0.26 |  | no qualifying gap (O1) |

### 10-20 11:15 bullish BOS

- **Broken level:** SH 1981.95, set by 10-20 05:45.
- **Move start (O3):** the lowest low from 10-20 06:00 to the break candle: 1974.11 at 10-20 09:30. The move is 7 candles before the break.
- **Gap search ends at:** 10-20 11:15 (the break candle).
- **Code's order block:** 10-20 09:30 (pattern A).
- **Your order block:** 10-20 09:30 (your break 10-20 11:15).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-20 09:30 ★ ◆ | 1976.55 / 1976.95 / 1974.11 / 1976.11 | yes | 15% | 1.45 ≥ 0.86 ✓ | k+1 or k+2 also opposing | 0.68 | yes | **chosen** (pattern A) |
| 10-20 10:00 | 1979.35 / 1980.20 / 1978.40 / 1978.92 | yes | 24% | -0.52 < 0.91 ✗ | -1.01 < 0.91 ✗ | none |  | no qualifying gap (O1) |
| 10-20 10:45 | 1981.27 / 1981.43 / 1979.49 / 1980.17 | yes | 57% | 0.57 < 0.90 ✗ | not closed by confirmation | 0.25 |  | no qualifying gap (O1) |

### 10-20 16:45 bullish BOS

- **Broken level:** SH 1985.37, set by 10-20 12:15.
- **Move start (O3):** the lowest low from 10-20 12:30 to the break candle: 1973.30 at 10-20 15:30. The move is 5 candles before the break.
- **Gap search ends at:** 10-20 17:00 (the candle after the break).
- **Code's order block:** 10-20 16:15 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-20 15:45 | 1978.87 / 1980.17 / 1977.60 / 1978.36 | yes | 20% | -3.00 < 1.12 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-20 16:15 ★ | 1978.59 / 1979.11 / 1977.17 / 1978.19 | yes | 21% | 0.17 < 1.11 ✗ | 7.24 ≥ 1.11 ✓ | 2.62 | yes | **chosen** (pattern B) |

### 10-23 02:45 bearish CHoCH

- **Broken level:** SL 1973.30, set by 10-20 15:30.
- **Move start (O3):** the highest high from 10-20 15:45 to the break candle: 1997.17 at 10-20 18:15. The move is 30 candles before the break.
- **Gap search ends at:** 10-23 02:45 (the break candle).
- **Code's order block:** 10-20 19:15 (pattern B).
- **Your order block:** 10-20 19:15 (your break 10-23 01:00).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-20 18:15 | 1993.88 / 1997.17 / 1993.30 / 1996.74 | yes | 74% | -2.73 < 1.41 ✗ | 0.44 < 1.41 ✗ | 0.13 |  | no qualifying gap (O1) |
| 10-20 19:15 ★ ◆ | 1988.30 / 1990.84 / 1987.63 / 1990.76 | yes | 77% | -2.15 < 1.48 ✗ | 2.58 ≥ 1.48 ✓ | 0.70 | yes | **chosen** (pattern B) |
| 10-20 20:00 | 1982.64 / 1986.72 / 1981.75 / 1986.06 | yes | 69% | -2.94 < 1.61 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-20 20:30 | 1982.66 / 1984.69 / 1981.31 / 1983.86 | yes | 36% | -1.42 < 1.80 ✗ | 2.66 ≥ 1.80 ✓ | 0.59 | touched at 10-20 22:00 | touched before confirmation (O4) |
| 10-20 21:15 | 1976.49 / 1979.00 / 1976.26 / 1978.66 | yes | 79% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-20 21:30 | 1978.69 / 1980.06 / 1978.64 / 1979.58 | yes | 63% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-20 21:45 | 1979.58 / 1981.25 / 1979.40 / 1980.26 | yes | 37% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-20 22:00 | 1980.26 / 1982.11 / 1978.91 / 1981.12 | yes | 27% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-20 22:15 | 1981.12 / 1981.76 / 1980.83 / 1981.62 | yes | 54% | -0.11 < 1.50 ✗ | 0.13 < 1.50 ✗ | 0.03 |  | no qualifying gap (O1) |
| 10-20 23:00 | 1979.65 / 1980.41 / 1979.58 / 1979.76 | yes | 13% | -1.55 < 1.31 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-20 23:30 | 1978.99 / 1981.13 / 1978.99 / 1980.17 | yes | 55% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-20 23:45 | 1980.24 / 1981.32 / 1979.64 / 1980.85 | yes | 36% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 01:00 | 1961.93 / 1976.43 / 1961.93 / 1975.65 | yes | 95% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 01:15 | 1975.65 / 1978.21 / 1975.65 / 1977.81 | yes | 84% | -1.75 < 1.59 ✗ | -1.72, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-23 02:00 | 1976.30 / 1978.12 / 1976.30 / 1977.52 | yes | 67% | 0.28 < 1.41 ✗ | 0.52 < 1.41 ✗ | 0.15 |  | no qualifying gap (O1) |

### 10-24 13:30 bearish BOS

- **Broken level:** SL 1964.38, set by 10-23 03:45.
- **Move start (O3):** the highest high from 10-23 04:00 to the break candle: 1982.80 at 10-23 12:00. The move is 98 candles before the break.
- **Gap search ends at:** 10-24 13:30 (the break candle).
- **Code's order block:** 10-24 11:45 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-23 12:15 | 1980.54 / 1982.29 / 1980.18 / 1982.28 | yes | 82% | 1.03 ≥ 0.86 ✓ | 0.60 < 0.86 ✗ | 0.48 | touched at 10-23 15:15 | touched before confirmation (O4) |
| 10-23 13:45 | 1976.29 / 1977.87 / 1976.28 / 1977.51 | yes | 77% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 14:00 | 1977.48 / 1979.20 / 1977.11 / 1978.80 | yes | 63% | -2.05 < 0.84 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 14:30 | 1976.31 / 1979.16 / 1976.25 / 1978.99 | yes | 92% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 14:45 | 1979.03 / 1979.91 / 1977.62 / 1979.37 | yes | 15% | -4.07 < 0.90 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 15:15 | 1976.94 / 1981.69 / 1976.37 / 1981.52 | yes | 86% | -2.87 < 1.02 ✗ | -3.09, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-23 16:00 | 1977.57 / 1980.09 / 1977.27 / 1978.30 | yes | 26% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 16:15 | 1978.30 / 1979.86 / 1977.16 / 1978.74 | yes | 16% | 1.47 ≥ 1.09 ✓ | k+1 or k+2 also opposing | 0.54 | touched at 10-23 17:30 | touched before confirmation (O4) |
| 10-23 16:45 | 1970.28 / 1975.69 / 1970.13 / 1974.76 | yes | 81% | -6.69 < 1.32 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 17:15 | 1973.66 / 1976.82 / 1972.96 / 1975.99 | yes | 60% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 17:30 | 1976.04 / 1977.48 / 1975.62 / 1977.15 | yes | 60% | -3.25 < 1.28 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 18:00 | 1976.17 / 1978.87 / 1976.17 / 1977.44 | yes | 47% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 18:15 | 1977.44 / 1978.61 / 1976.41 / 1977.73 | yes | 13% | -0.02 < 1.22 ✗ | -1.07 < 1.22 ✗ | none |  | no qualifying gap (O1) |
| 10-23 19:00 | 1975.35 / 1976.44 / 1973.73 / 1976.03 | yes | 25% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 19:15 | 1976.03 / 1978.62 / 1974.73 / 1978.59 | yes | 66% | -3.02 < 1.24 ✗ | 0.61 < 1.24 ✗ | 0.20 |  | no qualifying gap (O1) |
| 10-23 20:00 | 1974.50 / 1976.14 / 1972.37 / 1976.12 | yes | 43% | -5.32 < 1.25 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 20:30 | 1976.17 / 1977.69 / 1975.04 / 1977.13 | yes | 36% | -1.80 < 1.24 ✗ | -1.91, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-23 21:15 | 1976.16 / 1977.96 / 1975.94 / 1977.02 | yes | 43% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 21:30 | 1977.07 / 1978.14 / 1976.70 / 1977.48 | yes | 28% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 21:45 | 1977.51 / 1977.78 / 1977.18 / 1977.55 | yes | 7% | 0.84 < 1.02 ✗ | 2.49 ≥ 1.02 ✓ | 0.98 | touched at 10-24 04:00 | body below B = 10% (O1) |
| 10-23 22:45 | 1971.44 / 1973.46 / 1971.29 / 1973.21 | yes | 82% | -1.99 < 1.01 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-23 23:15 | 1972.27 / 1973.28 / 1972.16 / 1973.12 | yes | 76% | -0.94 < 0.95 ✗ | -0.97, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-24 01:00 | 1971.07 / 1973.76 / 1971.07 / 1973.68 | yes | 97% | -2.43 < 0.88 ✗ | -0.18, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-24 02:00 | 1972.99 / 1973.54 / 1972.95 / 1973.03 | yes | 7% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-24 02:15 | 1973.03 / 1973.58 / 1973.03 / 1973.51 | yes | 87% | -0.66 < 0.67 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 02:45 | 1972.37 / 1973.69 / 1971.43 / 1973.56 | yes | 53% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 03:00 | 1973.56 / 1974.01 / 1973.43 / 1973.72 | yes | 28% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 03:15 | 1973.71 / 1975.72 / 1973.34 / 1975.01 | yes | 55% | -1.04 < 0.67 ✗ | -4.61, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-24 04:00 | 1973.84 / 1978.12 / 1973.84 / 1977.86 | yes | 94% | -4.21 < 0.77 ✗ | -0.94, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-24 05:00 | 1976.59 / 1977.73 / 1975.73 / 1977.70 | yes | 56% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 05:15 | 1977.70 / 1980.84 / 1977.64 / 1979.44 | yes | 54% | -2.25 < 0.80 ✗ | 0.00, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-24 06:15 | 1975.74 / 1978.05 / 1975.44 / 1977.34 | yes | 61% | -1.78 < 0.84 ✗ | 0.07, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-24 07:15 | 1975.76 / 1976.13 / 1975.35 / 1975.84 | yes | 10% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 07:30 | 1975.84 / 1976.07 / 1975.65 / 1976.02 | yes | 43% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 07:45 | 1976.02 / 1977.43 / 1975.61 / 1976.18 | yes | 9% | -0.80 < 0.68 ✗ | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-24 08:15 | 1975.47 / 1976.41 / 1975.47 / 1976.16 | yes | 73% | -1.21 < 0.65 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 08:45 | 1975.81 / 1976.68 / 1974.49 / 1976.56 | yes | 34% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 09:00 | 1976.53 / 1977.58 / 1975.72 / 1977.22 | yes | 37% | -2.17 < 0.66 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 09:30 | 1977.19 / 1977.89 / 1976.02 / 1977.48 | yes | 16% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 09:45 | 1977.49 / 1977.95 / 1976.42 / 1977.56 | yes | 5% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-24 10:00 | 1977.72 / 1979.19 / 1977.48 / 1977.80 | yes | 5% | -0.01 < 0.67 ✗ | -0.80 < 0.67 ✗ | none |  | body below B = 10% (O1) |
| 10-24 10:45 | 1975.28 / 1976.81 / 1974.91 / 1975.36 | yes | 4% | -0.31 < 0.71 ✗ | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-24 11:15 | 1973.96 / 1975.22 / 1973.47 / 1974.51 | yes | 31% | 0.05 < 0.72 ✗ | k+1 or k+2 also opposing | 0.03 |  | no qualifying gap (O1) |
| 10-24 11:45 ★ | 1971.77 / 1973.42 / 1970.00 / 1972.29 | yes | 15% | -1.51 < 0.81 ✗ | 2.94 ≥ 0.81 ✓ | 1.45 | yes | **chosen** (pattern B) |

### 10-25 16:45 bullish CHoCH

- **Broken level:** SH 1982.80, set by 10-23 12:00.
- **Move start (O3):** the lowest low from 10-23 12:15 to the break candle: 1953.62 at 10-24 14:00. The move is 103 candles before the break.
- **Gap search ends at:** 10-25 16:45 (the break candle).
- **Code's order block:** 10-25 12:45 (pattern B).
- **Your order block:** 10-24 18:00 (your break 10-25 16:45).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-24 14:00 | 1961.87 / 1961.90 / 1953.62 / 1958.73 | yes | 38% | -1.06 < 1.09 ✗ | 0.09 < 1.09 ✗ | 0.03 |  | no qualifying gap (O1) |
| 10-24 15:00 | 1963.73 / 1963.93 / 1960.75 / 1962.19 | yes | 48% | -1.40 < 1.09 ✗ | -3.69 < 1.09 ✗ | none |  | no qualifying gap (O1) |
| 10-24 16:15 | 1965.37 / 1966.05 / 1962.06 / 1963.34 | yes | 51% | -7.02 < 1.15 ✗ | -1.66, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-24 17:00 | 1964.54 / 1965.85 / 1962.84 / 1964.01 | yes | 18% | -4.11 < 1.29 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 17:30 | 1964.82 / 1965.42 / 1961.74 / 1962.77 | yes | 56% | -4.13 < 1.28 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 18:00 ◆ | 1963.81 / 1964.11 / 1961.29 / 1961.67 | yes | 76% | -1.58 < 1.26 ✗ | 0.47 < 1.26 ✗ | 0.15 |  | no qualifying gap (O1) |
| 10-24 19:45 | 1975.87 / 1975.98 / 1973.20 / 1974.30 | yes | 56% | -2.27 < 1.26 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 20:15 | 1974.88 / 1975.21 / 1973.71 / 1974.78 | yes | 7% | 0.66 < 1.18 ✗ | -1.96 < 1.18 ✗ | 0.22 |  | body below B = 10% (O1) |
| 10-24 21:00 | 1975.92 / 1976.22 / 1974.05 / 1974.53 | yes | 64% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 21:15 | 1974.53 / 1974.98 / 1973.97 / 1974.12 | yes | 41% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 21:30 | 1974.14 / 1974.37 / 1971.87 / 1972.26 | yes | 75% | -1.36 < 1.05 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 22:00 | 1973.68 / 1973.83 / 1973.01 / 1973.34 | yes | 41% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 22:15 | 1973.33 / 1973.98 / 1971.66 / 1971.93 | yes | 60% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 22:30 | 1971.93 / 1972.07 / 1971.25 / 1971.77 | yes | 20% | 0.23 < 0.92 ✗ | -0.61 < 0.92 ✗ | 0.10 |  | no qualifying gap (O1) |
| 10-24 23:15 | 1972.75 / 1973.17 / 1972.19 / 1972.19 | yes | 57% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 23:30 | 1972.19 / 1972.26 / 1971.48 / 1971.60 | yes | 76% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-24 23:45 | 1971.60 / 1971.62 / 1970.87 / 1970.91 | yes | 92% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 01:00 | 1971.28 / 1971.49 / 1969.90 / 1970.35 | yes | 58% | -1.15 < 0.74 ✗ | -0.40, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-25 01:45 | 1970.88 / 1970.99 / 1970.47 / 1970.49 | yes | 75% | -0.19 < 0.64 ✗ | 0.27 < 0.64 ✗ | 0.17 |  | no qualifying gap (O1) |
| 10-25 04:00 | 1974.54 / 1975.47 / 1974.03 / 1974.38 | yes | 11% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 04:15 | 1974.40 / 1975.19 / 1973.37 / 1973.46 | yes | 52% | -1.25 < 0.62 ✗ | 0.38 < 0.62 ✗ | 0.25 |  | no qualifying gap (O1) |
| 10-25 05:30 | 1976.55 / 1976.55 / 1974.56 / 1974.77 | yes | 89% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 05:45 | 1974.76 / 1974.94 / 1971.35 / 1972.66 | yes | 58% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 06:00 | 1972.67 / 1973.33 / 1972.17 / 1972.31 | yes | 31% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 06:15 | 1972.28 / 1972.93 / 1971.27 / 1971.35 | yes | 56% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 06:30 | 1971.35 / 1972.37 / 1970.96 / 1971.12 | yes | 16% | 0.54 < 0.69 ✗ | -0.19 < 0.69 ✗ | 0.32 |  | no qualifying gap (O1) |
| 10-25 07:30 | 1974.28 / 1974.53 / 1973.73 / 1973.73 | yes | 69% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 07:45 | 1973.73 / 1973.83 / 1971.86 / 1972.49 | yes | 63% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 08:00 | 1972.49 / 1972.57 / 1970.75 / 1972.18 | yes | 17% | -0.42 < 0.67 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 08:30 | 1972.84 / 1973.12 / 1972.15 / 1972.50 | yes | 35% | -0.47 < 0.63 ✗ | 0.99 ≥ 0.63 ✓ | 0.63 | touched at 10-25 09:30 | touched before confirmation (O4) |
| 10-25 09:30 | 1974.79 / 1974.90 / 1972.67 / 1973.88 | yes | 41% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 09:45 | 1973.85 / 1973.86 / 1971.26 / 1971.33 | yes | 97% | -5.55 < 0.68 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 10:15 | 1972.39 / 1972.71 / 1968.31 / 1968.70 | yes | 84% | -2.76 < 0.78 ✗ | -0.26, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-25 11:45 | 1973.92 / 1974.37 / 1971.36 / 1971.40 | yes | 84% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 12:00 | 1971.41 / 1971.98 / 1970.45 / 1970.85 | yes | 37% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 12:15 | 1970.85 / 1971.98 / 1969.69 / 1969.85 | yes | 44% | -2.48 < 0.82 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 12:45 ★ | 1970.99 / 1970.99 / 1969.50 / 1969.56 | yes | 96% | -0.01 < 0.80 ✗ | 0.83 ≥ 0.80 ✓ | 0.41 | yes | **chosen** (pattern B) |
| 10-25 13:30 | 1973.06 / 1974.00 / 1971.90 / 1972.16 | yes | 43% | -1.55 < 0.80 ✗ | -0.66, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-25 14:45 | 1976.05 / 1976.50 / 1973.93 / 1974.70 | yes | 53% | -2.71 < 0.81 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 15:15 | 1976.52 / 1976.52 / 1973.79 / 1974.27 | yes | 82% | -3.05 < 0.84 ✗ | -0.37, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |

### 10-26 07:00 bullish BOS

- **Broken level:** SH 1987.28, set by 10-25 16:45.
- **Move start (O3):** the lowest low from 10-25 17:00 to the break candle: 1963.11 at 10-25 18:00. The move is 48 candles before the break.
- **Gap search ends at:** 10-26 07:00 (the break candle).
- **Code's order block:** 10-25 23:30 (pattern B).
- **Your order block:** 10-25 23:30 (your break 10-26 07:30).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-25 18:00 | 1977.12 / 1977.60 / 1963.11 / 1975.20 | yes | 13% | -2.90 < 1.62 ✗ | 4.25 ≥ 1.62 ✓ | 1.05 | touched at 10-25 19:45 | touched before confirmation (O4) |
| 10-25 18:45 | 1981.49 / 1984.70 / 1980.92 / 1981.23 | yes | 7% | -4.37 < 1.71 ✗ | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-25 19:15 | 1982.71 / 1983.28 / 1980.33 / 1980.94 | yes | 60% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 19:30 | 1980.97 / 1981.38 / 1978.34 / 1980.24 | yes | 24% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 19:45 | 1980.23 / 1980.30 / 1977.57 / 1978.16 | yes | 76% | -0.85 < 1.58 ✗ | 2.92 ≥ 1.58 ✓ | 0.74 | touched at 10-25 23:00 | touched before confirmation (O4) |
| 10-25 20:45 | 1984.32 / 1985.69 / 1982.99 / 1983.14 | yes | 44% | -3.00 < 1.51 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 21:15 | 1983.90 / 1984.43 / 1982.69 / 1983.54 | yes | 21% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 21:30 | 1983.54 / 1983.54 / 1982.14 / 1982.27 | yes | 91% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 21:45 | 1982.27 / 1982.61 / 1980.79 / 1981.51 | yes | 42% | -1.23 < 1.29 ✗ | -1.08, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-25 22:30 | 1982.33 / 1982.64 / 1981.17 / 1981.40 | yes | 63% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 22:45 | 1981.45 / 1981.45 / 1980.41 / 1980.82 | yes | 61% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 23:00 | 1980.83 / 1980.87 / 1979.65 / 1980.55 | yes | 23% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 23:15 | 1980.55 / 1980.73 / 1979.22 / 1979.23 | yes | 87% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-25 23:30 ★ ◆ | 1979.23 / 1979.46 / 1977.68 / 1978.66 | yes | 32% | -0.21 < 0.99 ✗ | 1.31 ≥ 0.99 ✓ | 0.53 | yes | **chosen** (pattern B) |
| 10-26 01:30 | 1982.72 / 1982.72 / 1980.91 / 1981.13 | yes | 88% | -1.16 < 0.95 ✗ | -0.75, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-26 02:45 | 1983.20 / 1983.40 / 1982.68 / 1982.98 | yes | 31% | -0.67 < 0.86 ✗ | -0.91, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-26 03:45 | 1984.38 / 1984.54 / 1982.41 / 1983.42 | yes | 45% | -1.04 < 0.80 ✗ | -0.61 < 0.80 ✗ | none |  | no qualifying gap (O1) |
| 10-26 04:30 | 1984.87 / 1986.56 / 1983.81 / 1984.35 | yes | 19% | -1.74 < 0.83 ✗ | -1.10, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-26 05:15 | 1986.27 / 1986.61 / 1984.89 / 1985.20 | yes | 62% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-26 05:30 | 1985.20 / 1986.18 / 1984.54 / 1984.62 | yes | 35% | -2.71 < 0.80 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-26 06:00 | 1984.84 / 1984.94 / 1983.47 / 1984.62 | yes | 15% | -0.32 < 0.75 ✗ | 0.97 ≥ 0.75 ✓ | 0.52 | yes | passes, but a candle before it was chosen |

### 10-26 15:15 bearish CHoCH

- **Broken level:** SL 1983.98, set by 10-26 09:00.
- **Move start (O3):** the highest high from 10-26 09:15 to the break candle: 1993.46 at 10-26 11:45. The move is 14 candles before the break.
- **Gap search ends at:** 10-26 15:15 (the break candle).
- **Code's order block:** 10-26 13:00 (pattern A).
- **Your order block:** 10-26 13:00 (your break 10-26 15:30).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-26 12:15 | 1990.36 / 1992.15 / 1989.37 / 1991.63 | yes | 46% | -2.08 < 0.81 ✗ | -0.31, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-26 13:00 ★ ◆ | 1990.71 / 1991.22 / 1990.34 / 1990.80 | yes | 10% | 0.99 ≥ 0.76 ✓ | 1.46 ≥ 0.76 ✓ | 0.77 | yes | **chosen** (pattern A) |
| 10-26 13:45 | 1986.10 / 1987.54 / 1986.01 / 1986.70 | yes | 39% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-26 14:00 | 1986.70 / 1987.26 / 1986.13 / 1986.85 | yes | 13% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-26 14:15 | 1986.84 / 1987.62 / 1986.74 / 1987.15 | yes | 35% | 1.66 ≥ 0.74 ✓ | k+1 or k+2 also opposing | 0.90 | yes | passes, but a candle before it was chosen |
| 10-26 14:45 | 1984.10 / 1985.08 / 1983.60 / 1984.63 | yes | 36% | -3.10 < 0.81 ✗ | not closed by confirmation | none |  | no qualifying gap (O1) |

### 10-27 20:30 bullish CHoCH

- **Broken level:** SH 1993.46, set by 10-26 11:45.
- **Move start (O3):** the lowest low from 10-26 12:00 to the break candle: 1971.78 at 10-26 17:15. The move is 105 candles before the break.
- **Gap search ends at:** 10-27 20:30 (the break candle).
- **Code's order block:** 10-26 17:15 (pattern A).
- **Your order block:** 10-27 19:15 (your break 10-27 20:30).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 10-26 17:15 ★ | 1975.37 / 1975.80 / 1971.78 / 1973.39 | yes | 49% | 2.06 ≥ 1.33 ✓ | -0.91 < 1.33 ✗ | 0.62 | yes | **chosen** (pattern A) |
| 10-26 18:15 | 1980.18 / 1980.26 / 1976.45 / 1977.08 | yes | 81% | -1.13 < 1.37 ✗ | -0.06, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-26 19:30 | 1985.47 / 1985.56 / 1982.26 / 1982.93 | yes | 77% | -1.47 < 1.32 ✗ | 1.36 ≥ 1.32 ✓ | 0.41 | touched at 10-26 20:30 | touched before confirmation (O4) |
| 10-26 20:45 | 1987.62 / 1987.72 / 1986.35 / 1986.94 | yes | 50% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-26 21:00 | 1986.95 / 1987.13 / 1985.14 / 1985.18 | yes | 89% | -2.12 < 1.18 ✗ | -0.14, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-26 21:45 | 1986.59 / 1987.04 / 1985.85 / 1986.01 | yes | 49% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-26 22:00 | 1986.03 / 1986.88 / 1982.82 / 1982.97 | yes | 75% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-26 22:15 | 1982.97 / 1984.30 / 1982.40 / 1982.57 | yes | 21% | -1.26 < 1.07 ✗ | 0.54 < 1.07 ✗ | 0.20 |  | no qualifying gap (O1) |
| 10-26 23:30 | 1985.46 / 1985.56 / 1984.72 / 1984.75 | yes | 85% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-26 23:45 | 1984.75 / 1985.01 / 1984.30 / 1984.50 | yes | 35% | -0.98 < 0.84 ✗ | -0.19, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-27 02:15 | 1985.26 / 1985.64 / 1984.79 / 1984.79 | yes | 55% | -2.20 < 0.68 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 02:45 | 1984.84 / 1985.04 / 1983.44 / 1984.37 | yes | 29% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 03:00 | 1984.34 / 1984.74 / 1982.89 / 1982.92 | yes | 77% | -1.83 < 0.67 ✗ | -0.84, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-27 03:45 | 1983.70 / 1984.88 / 1983.49 / 1983.49 | yes | 15% | -0.39 < 0.64 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 04:15 | 1984.95 / 1986.79 / 1984.49 / 1984.50 | yes | 20% | -2.15 < 0.67 ✗ | 0.26, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-27 05:30 | 1987.81 / 1988.43 / 1986.16 / 1987.52 | yes | 13% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 05:45 | 1987.52 / 1988.41 / 1986.59 / 1986.66 | yes | 47% | -1.30 < 0.69 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 06:15 | 1987.87 / 1987.93 / 1987.11 / 1987.52 | yes | 43% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 06:30 | 1987.52 / 1987.63 / 1986.43 / 1987.01 | yes | 42% | 0.24 < 0.64 ✗ | 0.53 < 0.64 ✗ | 0.33 |  | no qualifying gap (O1) |
| 10-27 07:30 | 1989.63 / 1989.63 / 1988.70 / 1989.05 | yes | 62% | -2.43 < 0.61 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 08:00 | 1989.49 / 1989.58 / 1987.20 / 1987.39 | yes | 88% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 08:15 | 1987.39 / 1987.87 / 1986.44 / 1986.72 | yes | 47% | -0.71 < 0.61 ✗ | -0.36 < 0.61 ✗ | none |  | no qualifying gap (O1) |
| 10-27 09:00 | 1988.94 / 1989.73 / 1987.62 / 1987.82 | yes | 53% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 09:15 | 1987.82 / 1988.51 / 1986.34 / 1986.66 | yes | 53% | -1.23 < 0.65 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 09:45 | 1988.21 / 1989.24 / 1987.28 / 1987.52 | yes | 35% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 10:00 | 1987.53 / 1987.91 / 1985.83 / 1986.08 | yes | 70% | -0.72 < 0.69 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 10:30 | 1988.38 / 1988.59 / 1987.19 / 1987.48 | yes | 64% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 10:45 | 1987.48 / 1987.69 / 1986.21 / 1987.37 | yes | 7% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-27 11:00 | 1987.37 / 1987.37 / 1985.51 / 1985.72 | yes | 89% | -1.37 < 0.71 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 11:30 | 1987.00 / 1987.45 / 1986.00 / 1986.68 | yes | 22% | -0.82 < 0.70 ✗ | -0.44, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-27 12:15 | 1987.35 / 1987.93 / 1986.81 / 1987.22 | yes | 12% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 12:30 | 1987.21 / 1987.79 / 1986.53 / 1987.01 | yes | 16% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 12:45 | 1987.00 / 1987.21 / 1985.21 / 1985.86 | yes | 57% | -2.33 < 0.66 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 13:15 | 1985.94 / 1986.16 / 1984.88 / 1984.99 | yes | 74% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 13:30 | 1984.99 / 1984.99 / 1983.47 / 1983.95 | yes | 68% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 13:45 | 1983.95 / 1984.04 / 1980.63 / 1980.67 | yes | 96% | -3.54 < 0.69 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 14:15 | 1981.30 / 1982.50 / 1980.50 / 1980.53 | yes | 38% | -0.71 < 0.71 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 14:45 | 1982.21 / 1982.94 / 1981.79 / 1981.84 | yes | 32% | -1.29 < 0.71 ✗ | -1.01 < 0.71 ✗ | none |  | no qualifying gap (O1) |
| 10-27 15:45 | 1985.81 / 1986.16 / 1977.03 / 1980.42 | yes | 59% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 16:00 | 1980.33 / 1983.45 / 1976.89 / 1977.00 | yes | 51% | -1.67 < 1.14 ✗ | -3.67, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 10-27 17:15 | 1984.48 / 1985.69 / 1983.81 / 1984.37 | yes | 6% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 10-27 17:30 | 1984.41 / 1984.57 / 1981.02 / 1981.12 | yes | 93% | -3.11 < 1.31 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 18:00 | 1982.09 / 1983.44 / 1981.46 / 1981.78 | yes | 16% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 18:15 | 1981.78 / 1981.78 / 1978.78 / 1979.79 | yes | 66% | -3.18 < 1.27 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 18:45 | 1981.31 / 1981.41 / 1978.60 / 1979.93 | yes | 49% | -1.20 < 1.23 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 10-27 19:15 ◆ | 1981.06 / 1981.62 / 1980.21 / 1980.84 | yes | 16% | -0.66 < 1.17 ✗ | 1.36 ≥ 1.17 ✓ | 0.47 | yes | passes, but a candle before it was chosen |
