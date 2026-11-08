"""
Algorithm 3.2: detect break of structure (BOS) and change of character (CHoCH)
(rules S1 to S8).

on-candle-close runs each time a candle closes, separately on M15 and H4. It
stores the candle, updates ATR (Algorithm 3.1), builds the first day's range,
and then tests the close against SH and SL with the cushion C = c x ATR of the
candle before. A break is labelled First (the first break, no trend yet), BOS
(with the trend) or CHoCH (against it). A BOS needs a fixed level; a CHoCH can
break a level that is still forming. Returns the break, or None.
"""

from layer1.scripts.algo3_1_atr_swings import (
    BEARISH, BULLISH, FIXED, NONE, set_levels_after_break, update_atr, update_forming_level,
    update_initial_range,
)


def on_candle_close(tf, candle, c, P):
    """candle: (time, open, high, low, close)."""
    for name, value in zip(("time", "open", "high", "low", "close"), candle):
        getattr(tf, name).append(value)
    i = len(tf.close) - 1
    update_atr(tf, i)
    if not tf.range_set:
        update_initial_range(tf, i)
        if not tf.range_set:
            return None                                  # the first trading day is still forming
    if tf.atr[i - 1] is None:
        return None                                      # S1
    C = c * tf.atr[i - 1]                                # S3: ATR of the candle before the break candle

    direction = None
    if tf.close[i] >= tf.SH.value + C and (tf.trend != BULLISH or tf.SH.status == FIXED):
        direction = BULLISH                              # a BOS needs a fixed level, a CHoCH can break any time
    elif tf.close[i] <= tf.SL.value - C and (tf.trend != BEARISH or tf.SL.status == FIXED):
        direction = BEARISH
    if direction is None:
        update_forming_level(tf, tf.SH, i, P)
        update_forming_level(tf, tf.SL, i, P)
        return None

    kind = "FIRST" if tf.trend == NONE else ("BOS" if direction == tf.trend else "CHoCH")   # S4, S5, S6
    broken = tf.SH if direction == BULLISH else tf.SL
    tf.SH, tf.SL = set_levels_after_break(tf, direction, broken, i)
    move_start = tf.SL.index if direction == BULLISH else tf.SH.index   # first candle of the move (O3)
    brk = {"index": i, "type": kind, "direction": direction, "level": broken.value,
           "level_index": broken.index, "move_start": move_start, "C": C}
    tf.breaks.append(brk)
    tf.trend = direction
    return brk
