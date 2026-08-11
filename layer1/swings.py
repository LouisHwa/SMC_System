"""Algorithm 3.1: detect confirmed swing points."""


def detect_swings(candles, n):
    """
    A swing high is a candle whose high is strictly greater than every high
    in the n candles either side. Strict comparison means a flat double top
    registers once, not twice. The last n candles cannot be confirmed.
    """
    highs, lows = [], []
    for i in range(n, len(candles) - n):
        neigh = candles[i - n:i] + candles[i + 1:i + n + 1]
        if candles[i].h > max(c.h for c in neigh):
            highs.append(i)
        if candles[i].l < min(c.l for c in neigh):
            lows.append(i)
    return highs, lows