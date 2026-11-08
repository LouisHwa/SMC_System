"""
Rule tests RT-O6a to RT-O6g and RT-3.3.5: zones and orders, Algorithms 3.3 to
3.5 (rule O6) and the H4-before-M15 order (Section 3.3.5).

RT-O6a to RT-O6f run main.run() with no H4 candles and a fixed H4 bias.
RT-O6g and RT-3.3.5 run real H4 candles: days 1 and 2 are flat so H4 has its
day-1 range and ATR; H4 candle 14 (day 3, 08:00, closing 12:00) makes a
bullish First break, and H4 candle 16 (day 3, 16:00, closing 20:00) a
bearish CHoCH.
The zone of RT-O1a (k = day-2 #3, top 94, bottom 90, confirmed at #6) is the
base of RT-O6a to RT-O6f.
"""

from layer1.ruletest.build import d2, days, h4_days, params, seq
from layer1.ruletest.rt_order_blocks import O1A, m15_run
from layer1.scripts.algo3_1_atr_swings import BEARISH, BULLISH
from layer1.scripts.algo3_4_h4_bias import UNDEFINED
from layer1.scripts.main import run

O1G = [(106, 115, 104, 114), (114, 118, 113, 117), (117, 120, 116, 119), (119, 119, 111, 112),
       (112, 114, 106, 107), (107, 108, 99, 99.5)]
# After the zone of RT-O1a: 5 candles fix the SH (111), then #12 makes a bullish BOS. The new SL is 108.5 (#7),
# above the zone, so a bearish CHoCH can happen without touching it.
BOS_ABOVE = [*[(109, 110.8, 108.5, 110.5)] * 5, (110.5, 113, 110, 112)]

FLAT = (105, 110, 100, 105)
INSIDE = (105, 108, 102, 105)
H4 = h4_days([FLAT] * 6, [INSIDE] * 6,
             [INSIDE, INSIDE, (105, 116, 104, 115), (110, 112, 104, 108), (105, 106, 95, 96), (96, 98, 94, 97)])


def order_rows(orders):
    return [(o.zone.k, o.status, o.end) for o in orders]


def rt_o6a():
    _, _, ob, orders, _ = m15_run(seq(*O1A, (110, 112, 104, 108), (104, 105, 93.5, 95)))
    return [("zone (k, status, end)", [(d2(3), "MITIGATED", d2(8))], [(z.k, z.status, z.end) for z in ob.zones]),
            ("order (k, status, fill candle)", [(d2(3), "FILLED", d2(8))], order_rows(orders))]


def rt_o6b():
    out = []
    for bias, n in ((BULLISH, 1), (BEARISH, 0), (UNDEFINED, 0)):
        _, _, ob, orders, _ = m15_run(seq(*O1A), bias)
        out.append((f"H4 bias {bias}: (aligned, orders)", (n == 1, n), (ob.zones[0].aligned, len(orders))))
    return out


def rt_o6c():
    _, _, _, bull, _ = m15_run(seq(*O1A), BULLISH)
    _, _, _, bear, _ = m15_run(seq(*O1G), BEARISH)
    prices = lambda o: (round(o.entry, 2), round(o.stop_loss, 2), round(o.take_profit, 2))
    return [("bullish (entry, stop-loss, take-profit): 94, 90 - 2.50, 94 + 2 x 6.50", [(94, 87.5, 107)],
             [prices(o) for o in bull]),
            ("bearish: 116, 120 + 2.50, 116 - 2 x 6.50", [(116, 122.5, 103)], [prices(o) for o in bear])]


def rt_o6d():
    rows = seq(*O1A, *BOS_ABOVE, (111, 111.5, 100, 101))
    m15, _, ob, orders, _ = m15_run(rows)
    return [("break at #13", [(d2(13), "CHoCH", BEARISH)],
             [(b["index"], b["type"], b["direction"]) for b in m15.breaks if b["index"] == d2(13)]),
            ("zone k = #3 (status, end)", ("EXPIRED", d2(13)), next((z.status, z.end) for z in ob.zones if z.k == d2(3))),
            ("order (k, status, end)", [(d2(3), "CANCELLED", d2(13))], order_rows(orders))]


def rt_o6e():
    m15, _, ob, orders, _ = m15_run(seq(*O1A, (105, 106, 88, 89)))
    return [("break at #7", [(d2(7), "CHoCH", BEARISH)],
             [(b["index"], b["type"], b["direction"]) for b in m15.breaks if b["index"] == d2(7)]),
            ("zone k = #3 (status, end)", ("MITIGATED", d2(7)), next((z.status, z.end) for z in ob.zones if z.k == d2(3))),
            ("order (k, status, end)", [(d2(3), "FILLED", d2(7))], order_rows(orders))]


def rt_o6f():
    rows = seq(*O1A, (110, 112, 104, 108), (108, 110, 105, 109), (109, 110, 106, 108))
    _, _, ob, orders, _ = m15_run(rows, E=3)
    return [("zone (k, status, end): #9 is 3 candles after #6", [(d2(3), "RETIRED", d2(9))],
             [(z.k, z.status, z.end) for z in ob.zones]),
            ("order (k, status, end)", [(d2(3), "EXPIRED-UNFILLED", d2(9))], order_rows(orders))]


def m15_day3(*candles):
    """M15 days 1 and 2 flat, then day 3: inside candles 01:00 to 11:45, then the candles given from 12:00."""
    return days([FLAT] * 92, [INSIDE] * 92, [INSIDE] * 44 + list(candles))


def index_of(rows, time):
    return next(i for i, r in enumerate(rows) if r[0] == time)


def rt_o6g():
    rows = m15_day3(*O1A, *[(108, 109, 107, 108)] * 30)          # the zone pattern at 12:00 to 13:15
    m15, _, ob, orders, bias_seen = run(rows, H4, params())
    t = lambda i: m15.time[i] if i is not None else None
    return [("zone confirmed at 13:15, aligned with the H4 bias", [("2024-01-03 13:15:00", True)],
             [(t(z.confirm), z.aligned) for z in ob.zones]),
            ("H4 bias seen at 19:30 and 19:45", [BULLISH, BEARISH],
             [bias_seen[index_of(rows, "2024-01-03 19:30:00")], bias_seen[index_of(rows, "2024-01-03 19:45:00")]]),
            ("order (status, end)", [("CANCELLED", "2024-01-03 19:45:00")], [(o.status, t(o.end)) for o in orders])]


def rt_335():
    rows = m15_day3(INSIDE, INSIDE)
    _, h4, _, _, bias_seen = run(rows, H4, params())
    return [("H4 break", [("2024-01-03 08:00:00", "FIRST", BULLISH)],
             [(h4.time[b["index"]], b["type"], b["direction"]) for b in h4.breaks]),
            ("H4 bias seen by the M15 candles 11:30 (closes 11:45) and 11:45 (closes 12:00, with the H4 candle)",
             [UNDEFINED, BULLISH],
             [bias_seen[index_of(rows, "2024-01-03 11:30:00")], bias_seen[index_of(rows, "2024-01-03 11:45:00")]])]


TESTS = [
    ("RT-O6a", "O6 mitigation", "A later candle touches the zone", rt_o6a),
    ("RT-O6b", "O6 alignment", "The same zone with H4 bias BULLISH, BEARISH and UNDEFINED", rt_o6b),
    ("RT-O6c", "O6 order", "A bullish and a bearish zone, sl-buffer 250 points, rr-ratio 2", rt_o6c),
    ("RT-O6d", "O6 expiry", "An opposite M15 CHoCH before the zone is touched", rt_o6d),
    ("RT-O6e", "O6 order of checks", "A touch and an opposite CHoCH on the same candle", rt_o6e),
    ("RT-O6f", "O6 retirement", "E = 3 and no touch for 3 candles after the confirmation candle", rt_o6f),
    ("RT-O6g", "O6 trend flip", "The H4 trend turns against a pending order (H4 CHoCH closing at 20:00)", rt_o6g),
    ("RT-3.3.5", "Section 3.3.5", "An H4 and an M15 candle close at 12:00 and the H4 candle sets the bias", rt_335),
]
