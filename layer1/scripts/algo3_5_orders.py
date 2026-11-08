"""
Algorithm 3.5: build and manage an order (rule O6).

build-order places a limit order at the zone edge of an aligned zone: entry
at the top (bullish) or bottom (bearish), stop-loss sl-buffer beyond the
opposite edge, take-profit at rr-ratio times the risk.
update-order runs on every M15 candle after the confirmation candle, after
update-zone: a fill first, then an expired zone, then an H4 bias turned
against the order, then a retired zone. A filled order keeps its fill
candle for Algorithm 3.6 (Layer 2).
"""

from dataclasses import dataclass

from layer1.scripts.algo3_1_atr_swings import BULLISH
from layer1.scripts.algo3_3_order_blocks import EXPIRED, MITIGATED, RETIRED

PENDING, FILLED, CANCELLED, EXPIRED_UNFILLED = "PENDING", "FILLED", "CANCELLED", "EXPIRED-UNFILLED"


@dataclass
class Order:
    zone: object
    entry: float
    stop_loss: float
    take_profit: float
    placed: int          # the zone's confirmation candle
    status: str = PENDING
    end: int = None      # fill candle if FILLED, otherwise the candle it ended on


def build_order(zone, sl_buffer, rr_ratio, point):
    buffer = sl_buffer * point
    if zone.direction == BULLISH:
        entry = zone.top                                 # buy limit at the upper edge
        stop_loss = zone.bottom - buffer
        take_profit = entry + rr_ratio * (entry - stop_loss)
    else:
        entry = zone.bottom                              # sell limit at the lower edge
        stop_loss = zone.top + buffer
        take_profit = entry - rr_ratio * (stop_loss - entry)
    return Order(zone, entry, stop_loss, take_profit, placed=zone.confirm)


def update_order(order, j, bias):
    """Called on every M15 candle j after order.placed, after update-zone."""
    if order.status != PENDING:
        return
    zone = order.zone
    if zone.status == MITIGATED and zone.end == j:
        order.status = FILLED                            # fill candle passed to Algorithm 3.6
    elif zone.status == EXPIRED:
        order.status = CANCELLED                         # opposite M15 CHoCH
    elif bias != zone.direction:
        order.status = CANCELLED                         # H4 trend flipped
    elif zone.status == RETIRED:
        order.status = EXPIRED_UNFILLED                  # E reached
    if order.status != PENDING:
        order.end = j
