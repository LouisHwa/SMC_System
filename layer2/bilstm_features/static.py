"""
Bi-LSTM static features of one order (Section 3.4.3).

direction 1 bullish, 0 bearish; origin 1 CHoCH, 0 BOS; x2 1 UP, 0 DOWN (from
Baseline B); zone_size_atr = (high(k) - low(k)) / ATR14(k). ATR14 is Layer 1's
own update_atr (Algorithm 3.1, Wilder smoothing, counted from the first candle
of the data), used read-only, so ATR at candle k depends on candles up to k only.
"""

from layer1.scripts.algo3_1_atr_swings import Timeframe, update_atr

DIRECTION = {"BULLISH": 1, "BEARISH": 0}
ORIGIN = {"CHoCH": 1, "BOS": 0}
X2 = {"UP": 1, "DOWN": 0}


def atr_series(high, low, close):
    """ATR(14) of every candle, exactly as Layer 1 computes it (None for the first 13)."""
    tf = Timeframe("M15", high=list(high), low=list(low), close=list(close))
    for i in range(len(tf.close)):
        update_atr(tf, i)
    return tf.atr


def zone_size_atr(top, bottom, atr_k):
    return (top - bottom) / atr_k
