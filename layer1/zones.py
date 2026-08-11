"""
Algorithm 3.4: identify and maintain order block zones.
Algorithm 3.5: construct entry, stop loss and take profit.

Change log against the version written in the proposal draft:
  find_ob_candle() is new. The first implementation anchored the block on
  the swing candle itself and produced zero order blocks on real data,
  because the swing extreme is frequently not the small opposing candle
  that actually forms the block. It now searches a short window from the
  swing for the last opposing candle before the move away. This introduces
  the ob_search parameter.
"""
from dataclasses import dataclass

from .params import POINT


@dataclass
class Zone:
    origin: int
    top: float
    bottom: float
    size: float
    bias: str
    break_type: str = ""
    status: str = "ACTIVE"
    created: int = 0
    ended: int | None = None
    entry: float = 0.0
    sl: float = 0.0
    tp: float = 0.0


def find_ob_candle(candles, swing_index, bias, params):
    """The last opposing candle in the swing area, before the move away."""
    lo = swing_index
    hi = min(swing_index + params["ob_search"], len(candles) - 1)
    best = None
    for k in range(lo, hi + 1):
        opposing = (not candles[k].bullish) if bias == "BULLISH" else candles[k].bullish
        if opposing:
            best = k
    return best


def has_fvg(candles, start, window, bias):
    """
    Three candle imbalance inside the displacement window. This only
    QUALIFIES the block. It is never an entry zone in its own right.
    """
    end = min(start + window, len(candles) - 2)
    for k in range(start, end):
        if bias == "BULLISH" and candles[k].h < candles[k + 2].l:
            return True
        if bias == "BEARISH" and candles[k].l > candles[k + 2].h:
            return True
    return False


def identify_order_block(candles, swing_index, bias, params):
    idx = find_ob_candle(candles, swing_index, bias, params)
    if idx is None:
        return None
    ob = candles[idx]
    ob_height = ob.rng
    if ob_height <= 0:
        return None

    w = params["displacement_window"]
    window = candles[idx + 1: idx + 1 + w]
    if len(window) < w:
        return None

    if bias == "BULLISH":
        displacement = max(c.h for c in window) - ob.l
    else:
        displacement = ob.h - min(c.l for c in window)

    if displacement < params["min_displacement_points"] * POINT:
        return None
    if displacement < params["min_displacement_ratio"] * ob_height:
        return None
    if not has_fvg(candles, idx, w, bias):
        return None

    z = Zone(origin=idx, top=ob.h, bottom=ob.l, size=ob_height, bias=bias)
    return build_signal(z, params)


def build_signal(z, params):
    """Algorithm 3.5. Entry at the box edge, stop beyond it, fixed R:R."""
    buf = params["sl_buffer"] * POINT
    if z.bias == "BULLISH":
        z.entry = z.top
        z.sl = z.bottom - buf
        z.tp = z.entry + params["rr_ratio"] * (z.entry - z.sl)
    else:
        z.entry = z.bottom
        z.sl = z.top + buf
        z.tp = z.entry - params["rr_ratio"] * (z.sl - z.entry)
    return z


def update_zone(zone, candle, state):
    """Zone lifecycle: dies on first touch, or when structure flips."""
    if zone.status != "ACTIVE":
        return zone
    if zone.bias == "BULLISH" and state == "BEARISH":
        zone.status, zone.ended = "EXPIRED", candle.i
        return zone
    if zone.bias == "BEARISH" and state == "BULLISH":
        zone.status, zone.ended = "EXPIRED", candle.i
        return zone
    if zone.bias == "BULLISH" and candle.l <= zone.top:
        zone.status, zone.ended = "MITIGATED", candle.i
    elif zone.bias == "BEARISH" and candle.h >= zone.bottom:
        zone.status, zone.ended = "MITIGATED", candle.i
    return zone