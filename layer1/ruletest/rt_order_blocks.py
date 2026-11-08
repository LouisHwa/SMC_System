"""
Rule tests RT-O1a to RT-O5b: order blocks, Algorithm 3.3 (rules O1 to O5).

Each sequence runs through main.run() with no H4 candles and a fixed H4 bias,
and starts with a First break at day-2 #1 (a First break makes no order
block). An order block is written as (candle k, pattern, gap, break candle,
confirmation candle). Day-2 candle #n has index 13 + n.
"""

from layer1.ruletest.build import d2, params, seq
from layer1.scripts.algo3_1_atr_swings import BEARISH, BULLISH
from layer1.scripts.main import run

# The base bullish case (RT-O1a): #1 bearish First break; #2, #3 lower lows (SL 90 at #3);
# k = #3, gap A = low(#5) 96 - high(#3) 94 = 2; #6 closes 110.5 above SH 110: bullish CHoCH.
FIRST_BEAR = (104, 106, 95, 96)
O1A = [FIRST_BEAR, (96, 97, 92, 93), (93, 94, 90, 91), (91, 99, 91, 98), (98, 104, 96, 103), (103, 111, 102, 110.5)]
# Day-2 candles for the g > 0 tests: every range is 10 and holds the previous close, so ATR = 10 up to k = #2
# (G = 5 with g = 0.5). k = #2: high 97, low 87; #2 sets the SL (87).
G_BASE = [(104, 105, 95, 96), (96.6, 97, 87, 96.5)]


def m15_run(rows, bias=BULLISH, **changes):
    return run(rows, [], params(**changes), bias=bias)


def zones(rows, bias=BULLISH, **changes):
    _, _, ob, _, _ = m15_run(rows, bias, **changes)
    return [(z.k, z.pattern, round(z.gap, 2), z.break_index, z.confirm) for z in ob.zones]


def rt_o1a():
    return [("order blocks", [(d2(3), "A", 2.0, d2(6), d2(6))], zones(seq(*O1A)))]


def rt_o1b():
    rows = seq(*G_BASE, (96.5, 106.5, 96.5, 106), (101.5, 111, 101, 110), (110, 112, 102, 108))
    return [("order blocks (gap A = 101 - 97 = 4 < G = 5; gap B = 102 - 106.5 < 0)", [], zones(rows, g=0.5))]


def rt_o1c():
    rows = seq(*G_BASE, (89, 99, 89, 99), (98.6, 108.5, 98.5, 108.5), (104.5, 114, 104, 113))
    return [("order blocks (gap A = 98.5 - 97 = 1.5 < 5; gap B = 104 - 99 = 5)",
             [(d2(2), "B", 5.0, d2(5), d2(5))], zones(rows, g=0.5))]


def rt_o1d():
    return [("order blocks (gap A = 2 and gap B = 102 - 99 = 3 both qualify)",
             [(d2(3), "A", 2.0, d2(6), d2(6))], zones(seq(*O1A)))]


def rt_o1e():
    rows = seq(FIRST_BEAR, (96, 97, 92, 93), (91.5, 94, 90, 91), (91, 99, 91, 98), (98, 104, 96, 103),
               (103, 111, 102, 110.5))
    return [("order blocks (k = #3: body 0.5 < 0.5 x range 4)", [], zones(rows, B=0.5))]


def rt_o1f():
    rows = seq(FIRST_BEAR, (96, 97, 92, 93), (93, 94, 90, 91), (92, 95, 91, 91.5), (96, 104, 96, 103),
               (103, 111, 102, 110.5))
    return [("order blocks (#3 is followed by an opposing #4; #4 is the last opposing candle, gap A = 102 - 95 = 7)",
             [(d2(4), "A", 7.0, d2(6), d2(6))], zones(rows))]


def rt_o1g():
    rows = seq((106, 115, 104, 114), (114, 118, 113, 117), (117, 120, 116, 119), (119, 119, 111, 112),
               (112, 114, 106, 107), (107, 108, 99, 99.5))
    _, _, ob, _, _ = m15_run(rows, BEARISH)
    z = ob.zones
    return [("order blocks (gap A = low(#3) 116 - high(#5) 114 = 2)",
             [(d2(3), "A", 2.0, d2(6), d2(6))], zones(rows, BEARISH)),
            ("direction", [BEARISH], [x.direction for x in z])]


def rt_o1h():
    at_g = seq(*G_BASE, (96.5, 106.5, 96.5, 106), (102.5, 112, 102, 110))
    at_zero = seq(*G_BASE, (96.5, 106.5, 96.5, 106), (106, 112, 97, 111))
    return [("g = 0.5, gap A = 102 - 97 = 5 = G", [(d2(2), "A", 5.0, d2(4), d2(4))], zones(at_g, g=0.5)),
            ("g = 0, gap A = 97 - 97 = 0", [], zones(at_zero))]


# Pattern B around G_BASE (as RT-O1c): k+1 = #3, and #5 closes 113 above SH 110 (bullish CHoCH) with
# low 104, so gap B = 104 - 99 = 5 = G. Only k+2 (#4) changes between the runs; gap A stays below 0.
K1, K3 = (89, 99, 89, 99), (104.5, 114, 104, 113)


def rt_o1i():
    no_close = seq(*G_BASE, K1, (96, 99.5, 89.5, 96.5), K3)
    retrace = seq(*G_BASE, K1, (88.5, 98.5, 88.5, 98.4), K3)
    return [("k+2 closes 96.5, not above high(k) 97", [], zones(no_close, g=0.5)),
            ("k+2's low 88.5 is below low(k+1) 89", [], zones(retrace, g=0.5))]


def rt_o2():
    _, _, bull, _, _ = m15_run(seq(*O1A))
    rows = seq((106, 115, 104, 114), (114, 118, 113, 117), (117, 120, 116, 119), (119, 119, 111, 112),
               (112, 114, 106, 107), (107, 108, 99, 99.5))
    _, _, bear, _, _ = m15_run(rows, BEARISH)
    return [("bullish zone (top, bottom) = (high(k), low(k))", [(94, 90)], [(z.top, z.bottom) for z in bull.zones]),
            ("bearish zone (top, bottom) = (high(k), low(k))", [(120, 116)], [(z.top, z.bottom) for z in bear.zones])]


def rt_o3a():
    rows = seq(FIRST_BEAR, (96, 97, 93, 94), (94, 99, 85, 98), (98, 104, 98, 103), (103, 104, 100, 101),
               (101, 106, 101, 105.5), (106, 112, 105, 111))
    return [("order blocks (#2 would qualify but lies before the move, which starts at the SL candle #3; "
             "#5 lies inside it: gap A = 105 - 104 = 1)", [(d2(5), "A", 1.0, d2(7), d2(7))], zones(rows))]


def rt_o3b():
    rows = seq(FIRST_BEAR, (96, 97, 92, 93), (93, 112, 93, 111), (111, 115, 100, 114))
    return [("order blocks (break at #3, gap A = 100 - 97 = 3 completes at #4)",
             [(d2(2), "A", 3.0, d2(3), d2(4))], zones(rows))]


def rt_o3c():
    rows = seq(*G_BASE, (96.5, 112, 96.5, 111), (111, 113, 100, 112), (117.5, 120, 117, 119.5))
    return [("order blocks (break at #3; gap A = 3 < 5 at #4; gap B = 117 - 112 = 5 would complete at #5, "
             "two candles after the break)", [], zones(rows, g=0.5))]


def rt_o4a():
    entered = seq(*O1A[:5], (103, 111, 93.5, 110.5))
    k1_only = seq(*O1A[:3], (91, 99, 90.5, 98), *O1A[4:])
    return [("#6 (the confirmation candle) dips to 93.5, inside the zone (top 94)", [], zones(entered)),
            ("only k+1 (#4) dips to 90.5", [(d2(3), "A", 2.0, d2(6), d2(6))], zones(k1_only))]


def rt_o4b():
    rows = seq(*O1A[:5], (103, 111, 94, 110.5))
    return [("#6's low equals high(k) = 94", [], zones(rows))]


def rt_o4c():
    rows = seq(*G_BASE, K1, (96, 106, 96, 105.5), K3)
    return [("k+2 dips to 96, inside the zone (top 97), and pushes; checked from k+3 (low 104)",
             [(d2(2), "B", 5.0, d2(5), d2(5))], zones(rows, g=0.5))]


def rt_o5a():
    rows = seq(FIRST_BEAR, (96, 97, 90, 91), (91, 96, 91, 95.5), (98, 101, 98, 100.5), (100.5, 101, 99, 99.5),
               (99.5, 103, 99.5, 102.5), (103, 111, 102, 110.5))
    return [("order blocks (#2 and #5 both qualify)", [(d2(2), "A", 1.0, d2(7), d2(7))], zones(rows))]


def rt_o5b():
    rows = seq(*O1A, *[(109, 110.8, 108.5, 110.5)] * 5, (110.5, 113, 110, 112), (112, 113, 111, 112.5))
    m15, _, ob, _, _ = m15_run(rows)
    second = [b for b in m15.breaks if b["index"] == d2(12)]
    return [("break at #12 (move start: the lowest low from #7 to #12, 108.5 at #7)", [(d2(12), "BOS", BULLISH, d2(7))],
             [(b["index"], b["type"], b["direction"], b["move_start"]) for b in second]),
            ("order blocks (#3 is chosen at #6 only; the move of #12 starts after it)",
             [(d2(3), "A", 2.0, d2(6), d2(6))], zones(rows))]


TESTS = [
    ("RT-O1a", "O1", "A bullish CHoCH whose move holds a bearish k with low(k+2) - high(k) > 0", rt_o1a),
    ("RT-O1b", "O1", "The gap is 4 while G = 5 (g = 0.5)", rt_o1b),
    ("RT-O1c ★", "O1", "Only the pattern B gap qualifies (g = 0.5)", rt_o1c),
    ("RT-O1d", "O1", "Both patterns qualify", rt_o1d),
    ("RT-O1e", "O1", "B = 0.5 and candle k's body is less than half its range", rt_o1e),
    ("RT-O1f", "O1", "Candle k+1 is also opposing", rt_o1f),
    ("RT-O1g", "O1", "Bearish mirror of RT-O1a", rt_o1g),
    ("RT-O1h", "O1", "Boundary of G: a gap of exactly 5 with g = 0.5; a gap of exactly 0 with g = 0", rt_o1h),
    ("RT-O1i", "O1", "Pattern B gap of 5 = G, but k+2 does not push away from k (two runs)", rt_o1i),
    ("RT-O2", "O2", "The zones of RT-O1a and RT-O1g", rt_o2),
    ("RT-O3a", "O3", "A qualifying candle before the move starts, and one inside it", rt_o3a),
    ("RT-O3b ★", "O3", "The gap completes on the candle after the break", rt_o3b),
    ("RT-O3c", "O3", "The gap would complete two candles after the break (g = 0.5)", rt_o3c),
    ("RT-O4a", "O4", "Price enters the zone on the confirmation candle; in a second run only k+1 enters it", rt_o4a),
    ("RT-O4b ★", "O4", "A low exactly equal to high(k)", rt_o4b),
    ("RT-O4c", "O4", "Pattern B: k+2, inside the gap, dips into the zone", rt_o4c),
    ("RT-O5a", "O5", "Two qualifying candidates in the same move", rt_o5a),
    ("RT-O5b", "O5", "A candle already chosen lies before the move of the next break", rt_o5b),
]

NOTES = {
    "RT-O1h": "A gap of exactly 0 means low(k+2) = high(k), which O4 also counts as a touch, so the second run "
              "confirms the outcome but cannot tell the two rules apart. With g = 0, any untouched candidate has a "
              "pattern A gap above 0, so the 'above zero' condition never decides on its own.",
}
