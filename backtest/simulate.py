"""
Trades and equity curve of one configuration at one spread (Chapter 5).

The outcome of an accepted order is Algorithm 3.6 (label_order) with that
spread. Its R multiple: TP +2, SL or BOTH -1, VERTICAL (close - entry - spread)
/ R for longs and (entry - close - spread) / R for shorts, with R = |entry - SL|.
Risk = RISK_PCT of the balance at the fill time, where the balance includes
every trade closed by then; P&L = R multiple x risk. Trades may overlap.
At one timestamp the booking order is: closes of trades filled earlier, then
fills, then closes of trades that filled on that same candle (a trade cannot
close before its own fill). The equity curve is the balance after each closed
trade, starting at START_BALANCE.
"""

from layer1.scripts import params
from layer2.labelling.algo3_6_triple_barrier import BOTH, SL, TP, VERTICAL, label_order

BULLISH = "BULLISH"


def r_multiple(reason, direction, entry, stop_loss, close, spread):
    if reason == TP:
        return params.RR_RATIO
    if reason in (SL, BOTH):
        return -1.0
    assert reason == VERTICAL
    r = abs(entry - stop_loss)
    move = close - entry if direction == BULLISH else entry - close
    return (move - spread) / r


def outcome(high, low, close, fill, direction, entry, stop_loss, take_profit, spread_points):
    """(label, exit reason, close candle index, R multiple) of one filled order."""
    spread = spread_points * params.POINT
    label, reason, k, _, _ = label_order(high, low, close, fill, direction, entry, stop_loss, take_profit,
                                         spread, params.MAX_HOLD)
    return label, reason, k, r_multiple(reason, direction, entry, stop_loss, close[k], spread)


def simulate(trades, start=params.START_BALANCE, risk_pct=params.RISK_PCT):
    """trades: dicts with at least fill_time, close_time and r_multiple (times 'YYYY-MM-DD HH:MM:SS').

    Returns (rows: each trade with risk, pnl and balance_after, in booking order;
    equity: [(time, balance)] starting with (None, start)).
    """
    events = []
    for i, t in enumerate(trades):
        events.append((t["fill_time"], 1, i))                                  # fills
        events.append((t["close_time"], 0 if t["close_time"] > t["fill_time"] else 2, i))  # closes
    balance, risk, rows, equity = start, {}, [], [(None, start)]
    for time, kind, i in sorted(events):
        if kind == 1:
            risk[i] = risk_pct * balance
            continue
        pnl = trades[i]["r_multiple"] * risk[i]
        balance += pnl
        rows.append({**trades[i], "risk": risk[i], "pnl": pnl, "balance_after": balance})
        equity.append((time, balance))
    return rows, equity
