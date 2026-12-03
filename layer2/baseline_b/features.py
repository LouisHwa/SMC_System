"""
Baseline B features of one order (Section 3.5.2).

X1, market structure: the direction and origin type of the order's break,
one of BULLISH_BOS, BEARISH_BOS, BULLISH_CHOCH, BEARISH_CHOCH.
X2, volume movement: UP if the average tick volume of the n candle rows
ending at, and including, the break candle is above the average of the n rows
ending at, and including, the move-start candle; otherwise DOWN (equal is
DOWN). Both windows have n rows, so the sums are compared, which is exact.
"""

X1_CLASSES = ["BULLISH_BOS", "BEARISH_BOS", "BULLISH_CHOCH", "BEARISH_CHOCH"]
X2_CLASSES = ["UP", "DOWN"]


def x1(direction, origin_type):
    value = f"{direction}_{origin_type.upper()}"
    if value not in X1_CLASSES:
        raise ValueError(f"no X1 class for {direction} {origin_type}")
    return value


def x2(tickvol, move_start, break_row, n):
    """Return (ma_start, ma_break, X2), or None when fewer than n rows end at the move start."""
    if move_start < n - 1:
        return None
    sum_start = sum(tickvol[move_start - n + 1: move_start + 1])
    sum_break = sum(tickvol[break_row - n + 1: break_row + 1])
    return sum_start / n, sum_break / n, "UP" if sum_break > sum_start else "DOWN"
