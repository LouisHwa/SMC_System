"""Algorithm 3.6: label signal outcomes by the triple barrier method."""
from layer1.params import POINT


def label_signal(zone, candles, fill_bar, params):
    """
    Returns (label, exit_bar). 1 is a win, 0 is a loss.
    A bar that spans both barriers resolves pessimistically as a loss so
    that performance is never overstated.
    """
    spread = params["spread_points"] * POINT
    limit = min(fill_bar + params["max_hold"], len(candles))

    for k in range(fill_bar, limit):
        b = candles[k]
        if zone.bias == "BULLISH":
            hit_tp = b.h >= zone.tp + spread
            hit_sl = b.l <= zone.sl
            if hit_tp and hit_sl:
                return 0, k
            if hit_tp:
                return 1, k
            if hit_sl:
                return 0, k
        else:
            hit_tp = b.l <= zone.tp - spread
            hit_sl = b.h >= zone.sl
            if hit_tp and hit_sl:
                return 0, k
            if hit_tp:
                return 1, k
            if hit_sl:
                return 0, k

    last = candles[limit - 1]
    if zone.bias == "BULLISH":
        return (1 if last.c > zone.entry else 0), None
    return (1 if last.c < zone.entry else 0), None