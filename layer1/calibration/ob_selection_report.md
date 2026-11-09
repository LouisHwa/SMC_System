# Layer 1: Order Block Selection Report

Written by `layer1/calibration/ob_selection_report.py`. It explains the order blocks behind `calibration_report.md`.

- **Window:** `layer1/manual/first_manual_M15_calibration.csv`, run on its own, M15 only.
- **Values:** c = 0.2, g = 0.4 (chosen by calibration), B = 0.1, P = 5.
- **Marks:** `layer1/manual/first_manual_M15_calibration_marks.csv`.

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
| 05-30 14:30 bullish CHoCH | 05-30 10:15 | 05-30 10:15 | ✓ match |
| 05-30 19:00 bullish BOS | 05-30 18:00 | 05-30 18:00 | ✓ match |
| 06-01 11:30 bearish CHoCH | none | 05-31 18:15 | code only |
| 06-02 19:45 bearish CHoCH | 06-02 15:00 | 06-02 15:00 | ✓ match |
| 06-05 17:00 bullish CHoCH | 06-05 15:30 | 06-05 15:30 | ✓ match |
| 06-05 22:15 bullish BOS | 06-05 20:15 | none | yours only |
| 06-06 14:30 bullish BOS | none | 06-06 11:15 | code only |
| 06-07 16:45 bullish CHoCH | none | 06-07 16:15 | code only |
| 06-07 18:30 bearish CHoCH | none | 06-07 16:45 | code only |
| 06-08 06:30 bullish CHoCH | 06-08 02:00 | 06-08 02:00 | same k, your break differs |
| 06-13 18:30 bearish CHoCH | 06-13 17:45 | 06-13 17:45 | same k, your break differs |
| 06-14 23:30 bearish BOS | none | 06-14 21:45 | code only |
| 06-15 04:00 bearish BOS | 06-15 02:45 | 06-15 02:45 | ✓ match |
| 06-20 10:30 bullish CHoCH | none | 06-20 08:45 | code only |
| 06-20 15:45 bearish CHoCH | 06-20 15:00 | 06-20 15:00 | ✓ match |

Marked breaks the code does not have:

- Your break 06-08 08:15 (bullish) is not a code break. Your k 06-08 02:00 lies in the move of the code break 06-08 06:30, shown below.
- Your break 06-13 21:15 (bearish) is not a code break. Your k 06-13 17:45 lies in the move of the code break 06-13 18:30, shown below.

## Each break

### 05-30 14:30 bullish CHoCH

- **Broken level:** SH 1957.26, set by 05-26 10:45.
- **Move start (O3):** the lowest low from 05-26 11:00 to the break candle: 1932.02 at 05-30 08:45. The move is 23 candles before the break.
- **Gap search ends at:** 05-30 14:30 (the break candle).
- **Code's order block:** 05-30 10:15 (pattern B).
- **Your order block:** 05-30 10:15 (your break 05-30 14:30).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 05-30 08:45 | 1934.54 / 1934.54 / 1932.02 / 1933.34 | yes | 48% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 05-30 09:00 | 1933.33 / 1935.13 / 1932.19 / 1932.63 | yes | 24% | -0.11 < 0.76 ✗ | -0.10 < 0.76 ✗ | none |  | no qualifying gap (O1) |
| 05-30 10:15 ★ ◆ | 1938.82 / 1939.23 / 1934.90 / 1935.63 | yes | 74% | -2.62 < 0.88 ✗ | 4.75 ≥ 0.88 ✓ | 2.16 | yes | **chosen** (pattern B) |
| 05-30 11:45 | 1946.10 / 1946.90 / 1944.63 / 1944.93 | yes | 52% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 05-30 12:00 | 1944.93 / 1945.22 / 1942.39 / 1942.70 | yes | 79% | 1.80 ≥ 0.99 ✓ | -0.15 < 0.99 ✗ | 0.72 | yes | passes, but a candle before it was chosen |
| 05-30 13:15 | 1955.96 / 1956.32 / 1953.28 / 1953.35 | yes | 86% | -1.57 < 1.17 ✗ | -1.11, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 05-30 14:15 | 1955.51 / 1956.37 / 1954.66 / 1955.35 | yes | 9% | not closed by confirmation | not closed by confirmation | none |  | body below B = 10% (O1) |

### 05-30 19:00 bullish BOS

- **Broken level:** SH 1962.26, set by 05-30 15:15.
- **Move start (O3):** the lowest low from 05-30 15:30 to the break candle: 1950.66 at 05-30 17:00. The move is 8 candles before the break.
- **Gap search ends at:** 05-30 19:00 (the break candle).
- **Code's order block:** 05-30 18:00 (pattern A).
- **Your order block:** 05-30 18:00 (your break 05-30 19:00).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 05-30 18:00 ★ ◆ | 1958.49 / 1958.88 / 1957.71 / 1958.14 | yes | 30% | 1.64 ≥ 1.16 ✓ | k+1 or k+2 also opposing | 0.57 | yes | **chosen** (pattern A) |
| 05-30 18:30 | 1960.88 / 1961.96 / 1960.52 / 1960.64 | yes | 17% | -0.55 < 1.12 ✗ | not closed by confirmation | none |  | no qualifying gap (O1) |

### 06-01 11:30 bearish CHoCH

- **Broken level:** SL 1954.95, set by 05-31 12:00.
- **Move start (O3):** the highest high from 05-31 12:15 to the break candle: 1974.72 at 05-31 17:30. The move is 68 candles before the break.
- **Gap search ends at:** 06-01 11:30 (the break candle).
- **Code's order block:** 05-31 18:15 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 05-31 17:30 | 1966.18 / 1974.72 / 1966.18 / 1971.87 | yes | 67% | -5.69 < 1.53 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 05-31 18:00 | 1969.89 / 1971.87 / 1968.96 / 1971.30 | yes | 48% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 05-31 18:15 ★ | 1971.28 / 1973.43 / 1970.89 / 1972.54 | yes | 50% | -1.83 < 1.46 ✗ | 2.33 ≥ 1.46 ✓ | 0.64 | yes | **chosen** (pattern B) |
| 05-31 19:45 | 1964.34 / 1965.42 / 1964.22 / 1965.16 | yes | 68% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 05-31 20:00 | 1965.21 / 1966.32 / 1964.56 / 1965.59 | yes | 22% | -3.53 < 1.22 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 05-31 20:30 | 1963.64 / 1968.09 / 1963.11 / 1968.00 | yes | 88% | -3.98 < 1.26 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 05-31 21:00 | 1966.25 / 1967.09 / 1966.11 / 1967.07 | yes | 84% | -0.93 < 1.18 ✗ | 1.07 < 1.18 ✗ | 0.36 |  | no qualifying gap (O1) |
| 05-31 22:00 | 1964.54 / 1964.99 / 1963.43 / 1964.91 | yes | 24% | -1.14 < 1.02 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 05-31 22:30 | 1963.41 / 1964.57 / 1963.23 / 1963.60 | yes | 14% | -0.43 < 0.98 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 05-31 23:00 | 1963.10 / 1963.66 / 1962.65 / 1963.23 | yes | 13% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 05-31 23:15 | 1963.22 / 1963.51 / 1962.45 / 1963.23 | yes | 1% | -0.84 < 0.87 ✗ | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 05-31 23:45 | 1962.86 / 1963.29 / 1962.75 / 1963.06 | yes | 37% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 01:00 | 1962.32 / 1963.96 / 1962.25 / 1963.79 | yes | 86% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 01:15 | 1963.79 / 1964.46 / 1963.57 / 1964.17 | yes | 43% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 01:30 | 1964.18 / 1965.66 / 1964.18 / 1965.56 | yes | 93% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 01:45 | 1965.54 / 1966.96 / 1965.53 / 1966.35 | yes | 57% | -0.86 < 0.73 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 02:15 | 1965.93 / 1966.39 / 1965.63 / 1966.28 | yes | 46% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 02:30 | 1966.24 / 1966.53 / 1965.90 / 1966.53 | yes | 46% | -1.42 < 0.64 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 03:00 | 1966.27 / 1967.32 / 1965.54 / 1966.45 | yes | 10% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 03:15 | 1966.46 / 1967.42 / 1966.21 / 1966.73 | yes | 22% | -0.20 < 0.62 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 03:45 | 1964.91 / 1966.41 / 1964.91 / 1965.87 | yes | 64% | -1.86 < 0.62 ✗ | 0.19 < 0.62 ✗ | 0.12 |  | no qualifying gap (O1) |
| 06-01 04:45 | 1962.56 / 1966.07 / 1962.55 / 1965.57 | yes | 86% | -2.91 < 0.76 ✗ | -2.10, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-01 05:45 | 1964.24 / 1964.85 / 1963.66 / 1964.49 | yes | 21% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 06:00 | 1964.49 / 1966.15 / 1963.89 / 1965.45 | yes | 42% | -1.53 < 0.75 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 06:30 | 1964.71 / 1965.42 / 1964.38 / 1965.19 | yes | 46% | -0.11 < 0.72 ✗ | -1.10 < 0.72 ✗ | none |  | no qualifying gap (O1) |
| 06-01 07:15 | 1963.95 / 1964.99 / 1963.85 / 1964.72 | yes | 68% | -0.81 < 0.66 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 07:45 | 1963.49 / 1964.66 / 1963.42 / 1963.97 | yes | 39% | -1.37 < 0.65 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-01 08:15 | 1963.90 / 1964.79 / 1963.84 / 1964.15 | yes | 26% | 0.01 < 0.63 ✗ | -0.39 < 0.63 ✗ | 0.01 |  | no qualifying gap (O1) |
| 06-01 09:30 | 1961.59 / 1962.09 / 1960.56 / 1961.86 | yes | 18% | -1.23 < 0.64 ✗ | 1.97 ≥ 0.64 ✓ | 1.23 | yes | passes, but a candle before it was chosen |
| 06-01 10:45 | 1955.46 / 1955.97 / 1955.15 / 1955.56 | yes | 12% | -1.11 < 0.71 ✗ | -0.49, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |

### 06-02 19:45 bearish CHoCH

- **Broken level:** SL 1953.40, set by 06-01 11:30.
- **Move start (O3):** the highest high from 06-01 11:45 to the break candle: 1983.44 at 06-02 06:15. The move is 54 candles before the break.
- **Gap search ends at:** 06-02 19:45 (the break candle).
- **Code's order block:** 06-02 15:00 (pattern B).
- **Your order block:** 06-02 15:00 (your break 06-02 19:45).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-02 06:15 | 1981.87 / 1983.44 / 1981.56 / 1983.08 | yes | 64% | -1.25 < 0.60 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-02 06:45 | 1982.18 / 1982.81 / 1981.79 / 1982.46 | yes | 27% | 0.35 < 0.59 ✗ | 0.37 < 0.59 ✗ | 0.25 |  | no qualifying gap (O1) |
| 06-02 08:00 | 1979.72 / 1980.59 / 1978.95 / 1980.52 | yes | 49% | -2.95 < 0.58 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-02 08:30 | 1978.47 / 1981.90 / 1978.47 / 1980.87 | yes | 70% | -2.56 < 0.66 ✗ | 0.23, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-02 09:30 | 1977.78 / 1978.79 / 1977.08 / 1978.06 | yes | 16% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-02 09:45 | 1978.03 / 1978.76 / 1977.40 / 1978.46 | yes | 32% | -0.88 < 0.68 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-02 10:15 | 1977.83 / 1978.28 / 1977.45 / 1978.22 | yes | 47% | -0.31 < 0.66 ✗ | -0.01 < 0.66 ✗ | none |  | no qualifying gap (O1) |
| 06-02 11:15 | 1975.51 / 1977.18 / 1975.45 / 1976.67 | yes | 67% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-02 11:30 | 1976.63 / 1978.76 / 1976.62 / 1978.61 | yes | 93% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-02 11:45 | 1978.62 / 1979.87 / 1978.21 / 1979.13 | yes | 31% | -1.09 < 0.68 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-02 12:15 | 1978.46 / 1979.30 / 1978.20 / 1979.01 | yes | 50% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-02 12:30 | 1979.01 / 1980.97 / 1978.56 / 1980.66 | yes | 68% | -2.32 < 0.67 ✗ | -0.41, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-02 13:30 | 1979.20 / 1980.65 / 1979.10 / 1980.39 | yes | 77% | -0.77 < 0.62 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-02 14:00 | 1978.63 / 1979.87 / 1977.90 / 1979.04 | yes | 21% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-02 14:15 | 1979.07 / 1980.49 / 1978.17 / 1980.00 | yes | 40% | -1.51 < 0.67 ✗ | -0.95, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-02 15:00 ★ ◆ | 1978.86 / 1979.96 / 1978.44 / 1979.42 | yes | 37% | -0.25 < 0.66 ✗ | 3.20 ≥ 0.66 ✓ | 1.94 | yes | **chosen** (pattern B) |
| 06-02 16:00 | 1970.93 / 1974.78 / 1968.96 / 1973.90 | yes | 51% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-02 16:15 | 1973.93 / 1976.60 / 1972.76 / 1976.09 | yes | 56% | 4.40 ≥ 1.07 ✓ | 0.52 < 1.07 ✗ | 1.64 | yes | passes, but a candle before it was chosen |
| 06-02 17:00 | 1963.61 / 1966.61 / 1963.09 / 1963.80 | yes | 5% | -4.13 < 1.35 ✗ | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 06-02 17:30 | 1962.53 / 1967.22 / 1962.39 / 1966.45 | yes | 81% | -3.14 < 1.39 ✗ | -0.26, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |

### 06-05 17:00 bullish CHoCH

- **Broken level:** SH 1947.50, set by 06-05 06:45.
- **Move start (O3):** the lowest low from 06-05 07:00 to the break candle: 1938.15 at 06-05 15:30. The move is 6 candles before the break.
- **Gap search ends at:** 06-05 17:00 (the break candle).
- **Code's order block:** 06-05 15:30 (pattern A).
- **Your order block:** 06-05 15:30 (your break 06-05 17:00).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-05 15:30 ★ ◆ | 1940.09 / 1940.20 / 1938.15 / 1939.79 | yes | 15% | 2.48 ≥ 0.84 ✓ | 1.57 ≥ 0.84 ✓ | 1.18 | yes | **chosen** (pattern A) |
| 06-05 16:30 | 1946.50 / 1946.68 / 1944.29 / 1945.28 | yes | 51% | 0.15 < 0.90 ✗ | not closed by confirmation | 0.07 |  | no qualifying gap (O1) |

### 06-05 22:15 bullish BOS

- **Broken level:** SH 1961.93, set by 06-05 17:15.
- **Move start (O3):** the lowest low from 06-05 17:30 to the break candle: 1955.63 at 06-05 18:30. The move is 15 candles before the break.
- **Gap search ends at:** 06-05 22:30 (the candle after the break).
- **Code's order block:** none.
- **Your order block:** 06-05 20:15 (your break 06-05 22:15).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-05 18:30 | 1957.71 / 1958.40 / 1955.63 / 1957.17 | yes | 19% | -0.26 < 1.30 ✗ | 0.06 < 1.30 ✗ | 0.02 |  | no qualifying gap (O1) |
| 06-05 19:15 | 1960.31 / 1960.68 / 1958.60 / 1958.64 | yes | 80% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-05 19:30 | 1958.58 / 1959.06 / 1957.59 / 1957.67 | yes | 62% | -1.77 < 1.17 ✗ | -0.84, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-05 20:15 ◆ | 1958.86 / 1959.02 / 1957.83 / 1958.14 | yes | 61% | 0.36 < 1.05 ✗ | 0.69 < 1.05 ✗ | 0.26 |  | no qualifying gap (O1) |
| 06-05 21:45 | 1961.77 / 1962.44 / 1960.57 / 1960.79 | yes | 52% | -0.52 < 0.91 ✗ | -0.42 < 0.91 ✗ | none |  | no qualifying gap (O1) |

### 06-06 14:30 bullish BOS

- **Broken level:** SH 1964.01, set by 06-05 22:30.
- **Move start (O3):** the lowest low from 06-05 22:45 to the break candle: 1956.87 at 06-06 10:45. The move is 15 candles before the break.
- **Gap search ends at:** 06-06 14:30 (the break candle).
- **Code's order block:** 06-06 11:15 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-06 10:45 | 1957.90 / 1959.02 / 1956.87 / 1957.57 | yes | 15% | -1.76 < 0.73 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-06 11:15 ★ | 1959.51 / 1959.63 / 1957.26 / 1958.14 | yes | 58% | -1.30 < 0.77 ✗ | 1.00 ≥ 0.77 ✓ | 0.52 | yes | **chosen** (pattern B) |
| 06-06 12:15 | 1961.63 / 1962.19 / 1961.22 / 1961.45 | yes | 19% | -0.43 < 0.76 ✗ | -1.42 < 0.76 ✗ | none |  | no qualifying gap (O1) |
| 06-06 13:15 | 1963.21 / 1963.31 / 1962.01 / 1962.84 | yes | 28% | -0.16 < 0.72 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-06 13:45 | 1964.18 / 1964.60 / 1963.15 / 1963.46 | yes | 50% | -1.55 < 0.72 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-06 14:15 | 1963.51 / 1964.22 / 1963.05 / 1963.46 | yes | 4% | not closed by confirmation | not closed by confirmation | none |  | body below B = 10% (O1) |

### 06-07 16:45 bullish CHoCH

- **Broken level:** SH 1966.76, set by 06-07 04:30.
- **Move start (O3):** the lowest low from 06-07 04:45 to the break candle: 1954.97 at 06-07 10:15. The move is 26 candles before the break.
- **Gap search ends at:** 06-07 16:45 (the break candle).
- **Code's order block:** 06-07 16:15 (pattern A).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-07 10:45 | 1956.52 / 1957.27 / 1955.82 / 1956.16 | yes | 25% | 1.18 ≥ 0.62 ✓ | -0.74 < 0.62 ✗ | 0.76 | touched at 06-07 15:45 | touched before confirmation (O4) |
| 06-07 12:30 | 1963.10 / 1964.10 / 1961.90 / 1962.32 | yes | 35% | 0.32 < 0.69 ✗ | -0.88 < 0.69 ✗ | 0.19 |  | no qualifying gap (O1) |
| 06-07 13:15 | 1965.17 / 1965.42 / 1963.63 / 1964.30 | yes | 49% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-07 13:30 | 1964.32 / 1964.58 / 1962.94 / 1963.37 | yes | 58% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-07 13:45 | 1963.23 / 1963.77 / 1962.34 / 1962.66 | yes | 40% | -2.04 < 0.69 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-07 14:15 | 1962.80 / 1963.53 / 1961.73 / 1962.73 | yes | 4% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 06-07 14:30 | 1962.85 / 1963.02 / 1962.03 / 1962.37 | yes | 48% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-07 14:45 | 1962.35 / 1962.60 / 1960.85 / 1961.24 | yes | 63% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-07 15:00 | 1961.21 / 1961.30 / 1960.14 / 1960.28 | yes | 80% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-07 15:15 | 1960.33 / 1960.65 / 1957.71 / 1958.41 | yes | 65% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-07 15:30 | 1958.39 / 1960.23 / 1957.37 / 1957.85 | yes | 19% | -2.23 < 0.75 ✗ | -0.03, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-07 16:15 ★ | 1959.57 / 1960.66 / 1958.92 / 1958.99 | yes | 33% | 1.11 ≥ 0.75 ✓ | not closed by confirmation | 0.59 | yes | **chosen** (pattern A) |

### 06-07 18:30 bearish CHoCH

- **Broken level:** SL 1954.97, set by 06-07 10:15.
- **Move start (O3):** the highest high from 06-07 10:30 to the break candle: 1970.17 at 06-07 16:45. The move is 7 candles before the break.
- **Gap search ends at:** 06-07 18:30 (the break candle).
- **Code's order block:** 06-07 16:45 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-07 16:45 ★ | 1962.01 / 1970.17 / 1961.77 / 1969.56 | yes | 90% | -3.59 < 1.00 ✗ | 2.90 ≥ 1.00 ✓ | 1.16 | yes | **chosen** (pattern B) |
| 06-07 18:00 | 1957.67 / 1958.19 / 1955.68 / 1958.06 | yes | 16% | 0.16 < 1.20 ✗ | not closed by confirmation | 0.05 |  | no qualifying gap (O1) |

### 06-08 06:30 bullish CHoCH

- **Broken level:** SH 1946.55, set by 06-07 20:45.
- **Move start (O3):** the lowest low from 06-07 21:00 to the break candle: 1938.40 at 06-08 01:00. The move is 22 candles before the break.
- **Gap search ends at:** 06-08 06:30 (the break candle).
- **Code's order block:** 06-08 02:00 (pattern B).
- **Your order block:** 06-08 02:00 (your break 06-08 08:15).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-08 01:30 | 1943.27 / 1943.32 / 1941.79 / 1942.04 | yes | 80% | -1.40 < 0.79 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-08 02:00 ★ ◆ | 1942.31 / 1942.48 / 1941.92 / 1941.99 | yes | 57% | -0.42 < 0.73 ✗ | 1.37 ≥ 0.73 ✓ | 0.76 | yes | **chosen** (pattern B) |
| 06-08 03:15 | 1945.44 / 1945.85 / 1945.19 / 1945.43 | yes | 2% | -0.44 < 0.65 ✗ | -0.45, but k+2 does not push ✗ | none |  | body below B = 10% (O1) |
| 06-08 04:00 | 1946.29 / 1946.74 / 1945.62 / 1945.74 | yes | 49% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-08 04:15 | 1945.74 / 1945.99 / 1944.93 / 1945.05 | yes | 65% | -0.85 < 0.58 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-08 04:45 | 1946.05 / 1946.28 / 1945.14 / 1945.86 | yes | 17% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-08 05:00 | 1945.92 / 1947.09 / 1945.32 / 1945.35 | yes | 32% | -2.59 < 0.59 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-08 05:30 | 1945.86 / 1945.98 / 1944.50 / 1945.66 | yes | 14% | 0.20 < 0.59 ✗ | -0.66 < 0.59 ✗ | 0.14 |  | no qualifying gap (O1) |
| 06-08 06:15 | 1946.43 / 1946.92 / 1945.85 / 1946.19 | yes | 22% | not closed by confirmation | not closed by confirmation | none |  | no qualifying gap (O1) |

### 06-13 18:30 bearish CHoCH

- **Broken level:** SL 1944.89, set by 06-08 14:30.
- **Move start (O3):** the highest high from 06-08 14:45 to the break candle: 1972.95 at 06-09 15:30. The move is 196 candles before the break.
- **Gap search ends at:** 06-13 18:30 (the break candle).
- **Code's order block:** 06-13 17:45 (pattern B).
- **Your order block:** 06-13 17:45 (your break 06-13 21:15).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-09 15:30 | 1964.88 / 1972.95 / 1964.88 / 1965.39 | yes | 6% | 0.27 < 0.85 ✗ | k+1 or k+2 also opposing | 0.13 |  | body below B = 10% (O1) |
| 06-09 16:00 | 1963.00 / 1964.61 / 1962.48 / 1963.40 | yes | 19% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-09 16:15 | 1963.40 / 1965.01 / 1962.38 / 1963.44 | yes | 2% | 0.37 < 0.92 ✗ | k+1 or k+2 also opposing | 0.16 |  | body below B = 10% (O1) |
| 06-09 16:45 | 1958.24 / 1962.01 / 1958.03 / 1961.55 | yes | 83% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-09 17:00 | 1961.50 / 1963.63 / 1960.26 / 1963.62 | yes | 63% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-09 17:15 | 1963.54 / 1968.08 / 1963.03 / 1967.15 | yes | 71% | -3.42 < 1.19 ✗ | -1.51, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-09 18:00 | 1963.39 / 1965.40 / 1963.13 / 1963.43 | yes | 2% | -0.53 < 1.19 ✗ | -0.46 < 1.19 ✗ | none |  | body below B = 10% (O1) |
| 06-09 18:45 | 1960.86 / 1963.02 / 1960.83 / 1962.13 | yes | 58% | -1.86 < 1.15 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-09 19:15 | 1961.80 / 1962.69 / 1961.57 / 1962.58 | yes | 70% | -0.48 < 1.06 ✗ | -0.17 < 1.06 ✗ | none |  | no qualifying gap (O1) |
| 06-09 20:00 | 1961.18 / 1961.68 / 1960.42 / 1961.39 | yes | 17% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-09 20:15 | 1961.32 / 1962.83 / 1960.90 / 1962.52 | yes | 62% | -1.08 < 0.94 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-09 20:45 | 1961.40 / 1961.98 / 1961.07 / 1961.57 | yes | 19% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-09 21:00 | 1961.62 / 1962.49 / 1961.42 / 1962.41 | yes | 74% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-09 21:15 | 1962.36 / 1962.76 / 1961.95 / 1962.63 | yes | 33% | 0.18 < 0.81 ✗ | k+1 or k+2 also opposing | 0.09 |  | no qualifying gap (O1) |
| 06-09 21:45 | 1960.93 / 1961.77 / 1960.93 / 1961.46 | yes | 63% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-09 22:00 | 1961.47 / 1961.86 / 1960.85 / 1961.56 | yes | 9% | -0.16 < 0.75 ✗ | 0.09 < 0.75 ✗ | 0.05 |  | body below B = 10% (O1) |
| 06-09 23:00 | 1960.14 / 1960.60 / 1960.07 / 1960.23 | yes | 17% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-09 23:15 | 1960.23 / 1960.96 / 1960.23 / 1960.87 | yes | 88% | -0.82 < 0.61 ✗ | 0.21, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-12 01:00 | 1959.55 / 1960.40 / 1958.77 / 1960.20 | yes | 40% | -1.39 < 0.57 ✗ | 0.49, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-12 02:15 | 1958.77 / 1960.62 / 1958.62 / 1960.21 | yes | 72% | -1.84 < 0.53 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 02:45 | 1959.69 / 1960.46 / 1959.69 / 1960.01 | yes | 42% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 03:00 | 1959.95 / 1960.46 / 1959.43 / 1960.29 | yes | 33% | 0.20 < 0.50 ✗ | k+1 or k+2 also opposing | 0.16 |  | no qualifying gap (O1) |
| 06-12 03:30 | 1958.43 / 1959.23 / 1958.03 / 1958.90 | yes | 39% | -1.49 < 0.52 ✗ | 0.10, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-12 04:30 | 1956.20 / 1957.73 / 1956.11 / 1956.91 | yes | 44% | -0.06 < 0.56 ✗ | -0.35 < 0.56 ✗ | none |  | no qualifying gap (O1) |
| 06-12 05:15 | 1955.36 / 1955.92 / 1955.05 / 1955.92 | yes | 64% | -1.24 < 0.54 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 05:45 | 1955.67 / 1956.29 / 1955.56 / 1956.01 | yes | 47% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 06:00 | 1955.91 / 1956.72 / 1955.36 / 1956.24 | yes | 24% | -1.54 < 0.53 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 06:30 | 1955.80 / 1956.90 / 1955.76 / 1956.83 | yes | 90% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 06:45 | 1956.83 / 1958.80 / 1956.71 / 1958.43 | yes | 77% | -1.31 < 0.54 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 07:15 | 1957.63 / 1958.02 / 1957.44 / 1957.65 | yes | 3% | -0.09 < 0.51 ✗ | -2.64 < 0.51 ✗ | none |  | body below B = 10% (O1) |
| 06-12 08:00 | 1957.01 / 1959.69 / 1956.56 / 1959.66 | yes | 85% | -4.93 < 0.53 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 08:30 | 1958.79 / 1961.49 / 1958.66 / 1960.41 | yes | 57% | -0.88 < 0.57 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 09:00 | 1959.13 / 1959.54 / 1957.96 / 1959.18 | yes | 3% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 06-12 09:15 | 1959.14 / 1962.14 / 1959.10 / 1961.11 | yes | 65% | -1.68 < 0.63 ✗ | -1.54, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-12 10:15 | 1959.89 / 1960.53 / 1958.73 / 1960.08 | yes | 11% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 10:30 | 1960.07 / 1960.74 / 1959.48 / 1960.40 | yes | 26% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 10:45 | 1960.38 / 1961.30 / 1959.02 / 1960.53 | yes | 7% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 06-12 11:00 | 1960.42 / 1964.07 / 1960.17 / 1963.07 | yes | 68% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 11:15 | 1963.10 / 1965.10 / 1962.50 / 1964.09 | yes | 38% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 11:30 | 1964.09 / 1964.71 / 1963.52 / 1964.53 | yes | 37% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 11:45 | 1964.47 / 1965.38 / 1963.84 / 1964.82 | yes | 23% | -1.36 < 0.71 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 12:15 | 1964.66 / 1965.20 / 1964.25 / 1964.96 | yes | 32% | -1.23 < 0.66 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 12:45 | 1965.01 / 1965.48 / 1963.60 / 1965.18 | yes | 9% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 06-12 13:00 | 1965.21 / 1966.07 / 1964.81 / 1965.96 | yes | 60% | -1.72 < 0.65 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 13:30 | 1965.39 / 1966.53 / 1965.20 / 1965.56 | yes | 13% | 0.13 < 0.64 ✗ | k+1 or k+2 also opposing | 0.08 |  | no qualifying gap (O1) |
| 06-12 14:00 | 1964.02 / 1965.07 / 1963.75 / 1964.47 | yes | 34% | -1.12 < 0.64 ✗ | -2.28, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-12 14:45 | 1962.75 / 1963.99 / 1962.71 / 1963.96 | yes | 95% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 15:00 | 1964.01 / 1965.01 / 1963.84 / 1964.80 | yes | 68% | 0.17 < 0.67 ✗ | -0.93 < 0.67 ✗ | 0.10 |  | no qualifying gap (O1) |
| 06-12 16:30 | 1957.16 / 1958.42 / 1956.00 / 1957.50 | yes | 14% | 1.21 ≥ 0.85 ✓ | k+1 or k+2 also opposing | 0.57 | touched at 06-12 18:00 | touched before confirmation (O4) |
| 06-12 17:00 | 1952.03 / 1954.79 / 1950.49 / 1952.63 | yes | 14% | -1.06 < 1.10 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 17:30 | 1950.33 / 1951.55 / 1949.27 / 1950.74 | yes | 18% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 17:45 | 1950.67 / 1954.38 / 1950.67 / 1954.20 | yes | 95% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 18:00 | 1954.20 / 1957.41 / 1953.80 / 1956.40 | yes | 61% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 18:15 | 1956.39 / 1958.44 / 1955.96 / 1957.69 | yes | 52% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 18:30 | 1957.69 / 1958.65 / 1956.61 / 1957.72 | yes | 1% | 0.42 < 1.10 ✗ | -0.22 < 1.10 ✗ | 0.15 |  | body below B = 10% (O1) |
| 06-12 19:30 | 1953.30 / 1954.58 / 1953.14 / 1954.08 | yes | 54% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 19:45 | 1954.10 / 1954.86 / 1953.90 / 1954.18 | yes | 8% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 06-12 20:00 | 1954.14 / 1955.78 / 1953.15 / 1955.53 | yes | 53% | -3.08 < 0.99 ✗ | -0.78, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-12 20:45 | 1955.33 / 1956.13 / 1955.23 / 1955.92 | yes | 66% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 21:00 | 1955.92 / 1956.74 / 1955.86 / 1956.18 | yes | 30% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 21:15 | 1956.16 / 1956.76 / 1955.86 / 1956.18 | yes | 2% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 06-12 21:30 | 1956.18 / 1957.38 / 1955.97 / 1957.34 | yes | 82% | -1.61 < 0.81 ✗ | -1.23 < 0.81 ✗ | none |  | no qualifying gap (O1) |
| 06-12 22:15 | 1955.93 / 1957.66 / 1955.77 / 1957.20 | yes | 67% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 22:30 | 1957.19 / 1957.92 / 1956.45 / 1957.89 | yes | 48% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-12 22:45 | 1957.89 / 1958.67 / 1957.73 / 1957.90 | yes | 1% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 06-12 23:00 | 1958.08 / 1958.57 / 1957.97 / 1958.31 | yes | 38% | 0.28 < 0.71 ✗ | -0.69 < 0.71 ✗ | 0.16 |  | no qualifying gap (O1) |
| 06-12 23:45 | 1956.88 / 1957.76 / 1956.74 / 1957.66 | yes | 76% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 01:00 | 1957.21 / 1957.38 / 1953.71 / 1957.32 | yes | 3% | k+1 also opposing | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 06-13 01:15 | 1957.33 / 1957.62 / 1957.28 / 1957.48 | yes | 44% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 01:30 | 1957.49 / 1958.23 / 1957.30 / 1958.14 | yes | 70% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 01:45 | 1958.07 / 1958.40 / 1957.99 / 1958.30 | yes | 56% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 02:00 | 1958.29 / 1960.17 / 1958.29 / 1960.08 | yes | 95% | -2.27 < 0.63 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 02:30 | 1960.00 / 1960.56 / 1960.00 / 1960.30 | yes | 54% | -0.89 < 0.57 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 03:00 | 1959.94 / 1960.89 / 1959.65 / 1960.63 | yes | 56% | -0.33 < 0.55 ✗ | 0.37 < 0.55 ✗ | 0.27 |  | no qualifying gap (O1) |
| 06-13 04:00 | 1957.90 / 1959.11 / 1957.53 / 1958.89 | yes | 63% | -1.45 < 0.55 ✗ | -0.49 < 0.55 ✗ | none |  | no qualifying gap (O1) |
| 06-13 05:15 | 1956.74 / 1957.72 / 1956.71 / 1957.46 | yes | 71% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 05:30 | 1957.40 / 1958.63 / 1956.95 / 1958.42 | yes | 61% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 05:45 | 1958.34 / 1959.42 / 1957.63 / 1958.97 | yes | 35% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 06:00 | 1958.97 / 1959.47 / 1958.41 / 1959.32 | yes | 33% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 06:15 | 1959.34 / 1960.32 / 1959.13 / 1960.26 | yes | 77% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 06:30 | 1960.27 / 1961.16 / 1960.21 / 1960.41 | yes | 15% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 06:45 | 1960.38 / 1962.12 / 1960.30 / 1962.05 | yes | 92% | -1.60 < 0.58 ✗ | 0.34, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-13 07:30 | 1960.79 / 1961.24 / 1960.50 / 1960.96 | yes | 23% | -0.98 < 0.53 ✗ | -0.46, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-13 09:00 | 1958.55 / 1959.80 / 1958.38 / 1959.58 | yes | 73% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 09:15 | 1959.58 / 1962.46 / 1958.90 / 1961.12 | yes | 43% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 09:30 | 1961.13 / 1963.35 / 1960.89 / 1963.05 | yes | 78% | -4.15 < 0.61 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 10:00 | 1962.44 / 1965.04 / 1962.13 / 1964.26 | yes | 63% | -2.69 < 0.64 ✗ | 0.58, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |
| 06-13 11:00 | 1962.25 / 1962.77 / 1961.45 / 1962.71 | yes | 35% | -2.75 < 0.63 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 11:30 | 1962.57 / 1964.20 / 1962.50 / 1963.68 | yes | 65% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 11:45 | 1963.68 / 1964.68 / 1963.54 / 1964.16 | yes | 42% | 0.00 < 0.62 ✗ | -1.29 < 0.62 ✗ | none |  | no qualifying gap (O1) |
| 06-13 12:45 | 1962.80 / 1964.43 / 1962.80 / 1963.17 | yes | 23% | -1.09 < 0.60 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 13:15 | 1963.15 / 1963.89 / 1962.77 / 1963.39 | yes | 21% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 13:30 | 1963.41 / 1965.01 / 1963.37 / 1964.73 | yes | 80% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 13:45 | 1964.72 / 1965.93 / 1964.62 / 1965.78 | yes | 81% | -1.13 < 0.59 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 14:15 | 1965.20 / 1965.75 / 1964.76 / 1965.43 | yes | 23% | -0.18 < 0.57 ✗ | 0.72 ≥ 0.57 ✓ | 0.51 | touched at 06-13 15:30 | touched before confirmation (O4) |
| 06-13 15:30 | 1960.20 / 1970.90 / 1949.65 / 1962.13 | yes | 9% | -16.26 < 1.30 ✗ | k+1 or k+2 also opposing | none |  | body below B = 10% (O1) |
| 06-13 16:00 | 1961.37 / 1965.91 / 1961.37 / 1961.53 | yes | 4% | -2.93 < 1.41 ✗ | -0.23, but k+2 does not push ✗ | none |  | body below B = 10% (O1) |
| 06-13 17:15 | 1951.96 / 1955.80 / 1951.61 / 1953.23 | yes | 30% | -2.53 < 1.60 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-13 17:45 ★ ◆ | 1952.06 / 1954.14 / 1951.51 / 1952.63 | yes | 22% | 0.11 < 1.51 ✗ | 4.88 ≥ 1.51 ✓ | 1.29 | yes | **chosen** (pattern B) |

### 06-14 23:30 bearish BOS

- **Broken level:** SL 1943.40, set by 06-14 21:15.
- **Move start (O3):** the highest high from 06-14 21:30 to the break candle: 1953.08 at 06-14 21:45. The move is 7 candles before the break.
- **Gap search ends at:** 06-14 23:30 (the break candle).
- **Code's order block:** 06-14 21:45 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-14 21:45 ★ | 1948.96 / 1953.08 / 1947.13 / 1950.06 | yes | 18% | -1.22 < 1.37 ✗ | 1.89 ≥ 1.37 ✓ | 0.55 | yes | **chosen** (pattern B) |
| 06-14 22:30 | 1944.08 / 1946.13 / 1943.60 / 1945.35 | yes | 50% | -2.59 < 1.38 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-14 23:00 | 1945.05 / 1946.19 / 1945.01 / 1945.72 | yes | 57% | 1.43 ≥ 1.28 ✓ | not closed by confirmation | 0.45 | yes | passes, but a candle before it was chosen |

### 06-15 04:00 bearish BOS

- **Broken level:** SL 1939.66, set by 06-14 23:45.
- **Move start (O3):** the highest high from 06-15 01:00 to the break candle: 1945.26 at 06-15 02:45. The move is 5 candles before the break.
- **Gap search ends at:** 06-15 04:00 (the break candle).
- **Code's order block:** 06-15 02:45 (pattern B).
- **Your order block:** 06-15 02:45 (your break 06-15 04:00).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-15 02:45 ★ ◆ | 1944.13 / 1945.26 / 1943.73 / 1945.22 | yes | 71% | 0.02 < 0.93 ✗ | 0.99 ≥ 0.93 ✓ | 0.43 | yes | **chosen** (pattern B) |

### 06-20 10:30 bullish CHoCH

- **Broken level:** SH 1954.06, set by 06-20 01:15.
- **Move start (O3):** the lowest low from 06-20 01:30 to the break candle: 1945.14 at 06-20 04:45. The move is 23 candles before the break.
- **Gap search ends at:** 06-20 10:30 (the break candle).
- **Code's order block:** 06-20 08:45 (pattern B).
- **Your order block:** none.

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-20 04:45 | 1947.87 / 1948.22 / 1945.14 / 1946.96 | yes | 30% | -0.53 < 0.61 ✗ | 0.56 < 0.61 ✗ | 0.37 |  | no qualifying gap (O1) |
| 06-20 05:30 | 1949.83 / 1950.35 / 1948.70 / 1949.39 | yes | 27% | -1.18 < 0.63 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-20 06:00 | 1950.02 / 1950.15 / 1949.17 / 1949.67 | yes | 36% | -0.34 < 0.63 ✗ | -0.36 < 0.63 ✗ | none |  | no qualifying gap (O1) |
| 06-20 06:45 | 1950.37 / 1950.62 / 1949.97 / 1950.22 | yes | 23% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-20 07:00 | 1950.25 / 1950.47 / 1949.72 / 1949.93 | yes | 43% | 0.05 < 0.54 ✗ | k+1 or k+2 also opposing | 0.04 |  | no qualifying gap (O1) |
| 06-20 07:30 | 1951.14 / 1951.26 / 1950.52 / 1950.55 | yes | 80% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-20 07:45 | 1950.53 / 1950.87 / 1949.88 / 1949.92 | yes | 62% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-20 08:00 | 1949.91 / 1950.33 / 1947.19 / 1947.89 | yes | 64% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-20 08:15 | 1947.89 / 1948.28 / 1946.93 / 1947.77 | yes | 9% | 0.21 < 0.57 ✗ | k+1 or k+2 also opposing | 0.15 |  | body below B = 10% (O1) |
| 06-20 08:45 ★ | 1949.03 / 1949.46 / 1948.49 / 1948.82 | yes | 22% | -0.58 < 0.57 ✗ | 1.15 ≥ 0.57 ✓ | 0.81 | yes | **chosen** (pattern B) |
| 06-20 09:45 | 1953.44 / 1953.78 / 1950.87 / 1951.27 | yes | 75% | -2.30 < 0.68 ✗ | 0.12, but k+2 does not push ✗ | none |  | no qualifying gap (O1) |

### 06-20 15:45 bearish CHoCH

- **Broken level:** SL 1945.14, set by 06-20 04:45.
- **Move start (O3):** the highest high from 06-20 05:00 to the break candle: 1956.77 at 06-20 10:45. The move is 20 candles before the break.
- **Gap search ends at:** 06-20 15:45 (the break candle).
- **Code's order block:** 06-20 15:00 (pattern B).
- **Your order block:** 06-20 15:00 (your break 06-20 15:45).

| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |
|---|---|---|---|---|---|---|---|---|
| 06-20 11:15 | 1953.95 / 1954.78 / 1953.67 / 1954.01 | yes | 5% | -0.48 < 0.72 ✗ | -1.59 < 0.72 ✗ | none |  | body below B = 10% (O1) |
| 06-20 12:15 | 1953.06 / 1953.61 / 1952.14 / 1953.48 | yes | 29% | -1.11 < 0.67 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-20 12:45 | 1952.64 / 1953.25 / 1952.18 / 1952.66 | yes | 2% | -0.62 < 0.66 ✗ | -0.46 < 0.66 ✗ | none |  | body below B = 10% (O1) |
| 06-20 13:30 | 1950.71 / 1952.16 / 1949.95 / 1951.55 | yes | 38% | -3.62 < 0.68 ✗ | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-20 14:00 | 1951.56 / 1953.57 / 1951.53 / 1952.55 | yes | 49% | -0.34 < 0.67 ✗ | 0.04 < 0.67 ✗ | 0.02 |  | no qualifying gap (O1) |
| 06-20 14:45 | 1950.90 / 1951.35 / 1950.44 / 1951.32 | yes | 46% | k+1 also opposing | k+1 or k+2 also opposing | none |  | no qualifying gap (O1) |
| 06-20 15:00 ★ ◆ | 1951.33 / 1953.67 / 1950.68 / 1953.67 | yes | 78% | -2.25 < 0.68 ✗ | 4.31 ≥ 0.68 ✓ | 2.53 | yes | **chosen** (pattern B) |
