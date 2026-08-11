"""
Algorithm 3.2: break of structure and change of character.
Algorithm 3.3: multi timeframe directional bias.
"""
import numpy as np

from .params import POINT
from .swings import detect_swings


def run_structure(candles, params):
    """
    Streaming structure pass.

    Two corrections over the original design:
      1. A break is a CLOSE past the swing wick plus a small cushion. It is
         no longer required to close a full displacement beyond the swing.
      2. A swing is CONSUMED once broken, so the same level cannot fire a
         break on every subsequent candle.
    """
    n = params["swing_n"]
    cushion = params["min_bos_displacement"] * POINT
    swing_highs, swing_lows = detect_swings(candles, n)
    sh_at = {i: candles[i].h for i in swing_highs}
    sl_at = {i: candles[i].l for i in swing_lows}

    state = "UNDEFINED"
    active_high = active_low = None
    breaks = []

    for i, candle in enumerate(candles):
        # a swing formed n bars ago is only confirmable now
        c = i - n
        if c in sh_at:
            active_high = (c, sh_at[c])
        if c in sl_at:
            active_low = (c, sl_at[c])

        if active_high and candle.c > active_high[1] + cushion:
            btype = "CHoCH" if state == "BEARISH" else "BOS"
            state = "BULLISH"
            breaks.append((i, btype, "BULLISH", active_high[1], active_high[0]))
            active_high = None
        elif active_low and candle.c < active_low[1] - cushion:
            btype = "CHoCH" if state == "BULLISH" else "BOS"
            state = "BEARISH"
            breaks.append((i, btype, "BEARISH", active_low[1], active_low[0]))
            active_low = None

    return breaks, swing_highs, swing_lows


def state_by_bar(candles, breaks):
    """Structural state in force on every bar."""
    flips = {b[0]: b[2] for b in breaks}
    out, st = [], "UNDEFINED"
    for i in range(len(candles)):
        if i in flips:
            st = flips[i]
        out.append(st)
    return out


def h4_bias_series(h4_candles, h4_times, m15_times, params):
    """
    Algorithm 3.3 using REAL H4 candles.

    For each M15 bar we use the bias from the last H4 bar that has already
    CLOSED. An H4 bar stamped 08:00 closes at 12:00, so an M15 bar at 09:00
    must use the bar stamped 04:00. This is what prevents look ahead.
    """
    breaks, _, _ = run_structure(h4_candles, params)
    st = state_by_bar(h4_candles, breaks)

    h4_close = np.array([t.value for t in h4_times], dtype="int64")
    h4_close = h4_close + int(4 * 3600 * 1e9)          # + 4 hours in ns
    m15 = np.array([t.value for t in m15_times], dtype="int64")

    idx = np.searchsorted(h4_close, m15, side="right") - 1
    return ["UNDEFINED" if k < 0 else st[k] for k in idx], breaks