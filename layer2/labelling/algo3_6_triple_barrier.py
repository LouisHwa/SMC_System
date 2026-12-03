"""
Algorithm 3.6: triple-barrier label of one filled order (Section 3.4.3).

From the fill candle onwards, each candle is checked against the take-profit
and stop-loss barriers, both moved against the trade by the spread. The first
candle that reaches one closes the trade: TP gives 1, SL gives 0, both on the
same candle gives 0. On the fill candle a TP is ignored, because it may have
come before the fill. If neither is reached within MAX_HOLD candle rows (the
fill candle included), the trade closes at the vertical barrier: a win if the
last close is beyond the entry by more than the spread.
"""

BULLISH = "BULLISH"
TP, SL, BOTH, VERTICAL = "TP", "SL", "BOTH", "VERTICAL"
DECIMALS = 2         # XAUUSD prices have 2 decimals; barriers are rounded to them


def label_order(high, low, close, fill, direction, entry, stop_loss, take_profit, spread, max_hold):
    """Label one filled order.

    high, low, close: the M15 candles in time order. fill: index of the fill candle.
    Returns (label, exit_reason, close_index, tp_on_fill_ignored, cut_short).
    """
    long = direction == BULLISH
    sign = 1 if long else -1
    tp_barrier = round(take_profit + sign * spread, DECIMALS)
    sl_barrier = round(stop_loss + sign * spread, DECIMALS)
    limit = min(fill + max_hold, len(close))
    tp_ignored = False

    for k in range(fill, limit):
        if long:
            hit_tp, hit_sl = high[k] >= tp_barrier, low[k] <= sl_barrier
        else:
            hit_tp, hit_sl = low[k] <= tp_barrier, high[k] >= sl_barrier
        if k == fill and hit_tp:
            hit_tp, tp_ignored = False, True             # TP may have come before the fill
        if hit_tp and hit_sl:
            return 0, BOTH, k, tp_ignored, False
        if hit_tp:
            return 1, TP, k, tp_ignored, False
        if hit_sl:
            return 0, SL, k, tp_ignored, False

    last = limit - 1                                     # vertical barrier
    entry_barrier = round(entry + sign * spread, DECIMALS)
    win = close[last] > entry_barrier if long else close[last] < entry_barrier
    return int(win), VERTICAL, last, tp_ignored, limit < fill + max_hold
