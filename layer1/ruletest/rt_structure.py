"""
Rule tests RT-S1a to RT-S8d: structure, Algorithms 3.1 and 3.2 (rules S1 to S8).

Each test feeds a sequence to on-candle-close and compares what the code
returns with the output worked out by hand from the rule text. A break is
written as (candle index, type, direction, broken level, the candle that set
it, move start). Day 1 is candles 0 to 13; day-2 candle #n is index 13 + n.
RT-S2 checks every candle of every sequence here, so it runs last.
"""

from layer1.ruletest.build import d2, seq
from layer1.scripts.algo3_1_atr_swings import BEARISH, BULLISH, FIXED, FORMING, NONE, Timeframe
from layer1.scripts.algo3_2_structure import on_candle_close

S2_CHECKED = {"candles": 0, "violations": []}

# Day 2 #1 makes a bearish First break (SH 110 from candle 1, SL 95 forming at #1);
# #2 to #6 fix the SL at #6. #4 holds the highest high after #1 (101).
BEAR = [(104, 106, 95, 96), (97, 99, 96, 98), (97, 99, 96, 98), (97, 101, 96, 98), (97, 99, 96, 98),
        (97, 99, 96, 98)]
# Mirror: #1 makes a bullish First break (SL 100 from candle 1, SH 116 forming at #1);
# #2 to #6 fix the SH at #6. #4 holds the lowest low after #1 (109).
BULL = [(105, 116, 104, 115), (113, 115, 111, 113), (113, 115, 111, 113), (113, 115, 109, 113),
        (113, 115, 111, 113), (113, 115, 111, 113)]


def structure(rows, c=0.0, P=5, stop=None):
    """Runs on-candle-close over rows (up to index stop), checking S2 after every candle."""
    tf = Timeframe("M15")
    for row in rows[:stop]:
        on_candle_close(tf, row, c, P)
        S2_CHECKED["candles"] += 1
        i = len(tf.close) - 1
        if tf.range_set and (tf.SH is None or tf.SL is None):
            S2_CHECKED["violations"].append(f"{row[0]}: SH or SL missing")
        if tf.breaks and tf.trend not in (BULLISH, BEARISH):
            S2_CHECKED["violations"].append(f"{row[0]} (index {i}): trend {tf.trend} after a break")
    return tf


def brk(b):
    return (b["index"], b["type"], b["direction"], b["level"], b["level_index"], b["move_start"])


def level(lv):
    return (lv.value, lv.index, lv.status)


def rt_s1a():
    tf = structure(seq((105, 120, 96, 110)))             # true range max(24, 15, 9) = 24
    return [("ATR, candles 0 to 12", [None] * 13, tf.atr[:13]),
            ("ATR at the 14th candle (index 13)", 10.0, tf.atr[13]),
            ("ATR at day 2 #1: (13 x 10 + 24) / 14", 11.0, tf.atr[d2(1)])]


def rt_s1b():
    day1 = [(105, 110, 100, 105)] * 3
    rows = seq((105, 131, 104, 130), *[(105, 108, 102, 105)] * 10, (105, 131, 104, 130), day1=day1)
    tf = structure(rows)
    return [("breaks (the 4th candle is index 3, the 15th index 14)",
             [(14, "FIRST", BULLISH, 110, 0, 1)], [brk(b) for b in tf.breaks])]


def rt_s3a():
    tf = structure(seq((105, 115, 104, 109)))
    return [("breaks", [], [brk(b) for b in tf.breaks])]


def rt_s3b():
    tf = structure(seq((105, 112, 102, 109), (109, 114.99, 104.99, 114.99), (106, 116, 106, 115)), c=0.5)
    return [("ATR at index 13 to day 2 #2", [10.0, 10.0, 10.0], tf.atr[13:d2(3)]),
            ("breaks (C = 0.5 x 10 = 5)", [(d2(3), "FIRST", BULLISH, 110, 0, 1)], [brk(b) for b in tf.breaks])]


def rt_s4a():
    day1 = [(105, 108, 101, 106), (106, 112, 103, 104), (104, 107, 98, 100), (100, 111, 99, 110)]
    tf = structure(seq(day1=day1))
    return [("SH after day 1", (112, 1, FIXED), level(tf.SH)),
            ("SL after day 1", (98, 2, FIXED), level(tf.SL)),
            ("trend after day 1", NONE, tf.trend)]


# Day 1 for RT-S4b: candle 5 closes at 114, above every other day-1 high (110); its high 115 becomes SH.
DAY1_S4B = [(105, 110, 100, 105)] * 5 + [(105, 115, 104, 114)] + [(105, 110, 100, 105)] * 8


def rt_s4b():
    rows = seq((114, 117, 112, 116), day1=DAY1_S4B)
    tf = structure(rows)
    from layer1.ruletest.rt_order_blocks import m15_run
    _, _, ob, _, _ = m15_run(rows)
    return [("breaks (none on day 1; the day-2 break is FIRST)",
             [(d2(1), "FIRST", BULLISH, 115, 5, 6)], [brk(b) for b in tf.breaks]),
            ("order blocks from a First break", 0, len(ob.zones))]



def rt_s5a():
    tf = structure(seq(*BEAR, (97, 98, 90, 91)))
    return [("last break", (d2(7), "BOS", BEARISH, 95, d2(1), d2(4)), brk(tf.breaks[-1])),
            ("trend", BEARISH, tf.trend)]


def rt_s5b():
    tf = structure(seq(*BEAR, (98, 112, 97, 111)))
    return [("last break", (d2(7), "CHoCH", BULLISH, 110, 1, d2(1)), brk(tf.breaks[-1])),
            ("trend", BULLISH, tf.trend)]


def rt_s5c():
    tf = structure(seq(*BULL, (113, 122, 112, 121)))
    return [("last break", (d2(7), "BOS", BULLISH, 116, d2(1), d2(4)), brk(tf.breaks[-1])),
            ("trend", BULLISH, tf.trend)]


def rt_s5d():
    tf = structure(seq(*BULL, (112, 113, 98, 99)))
    return [("last break", (d2(7), "CHoCH", BEARISH, 100, 1, d2(1)), brk(tf.breaks[-1])),
            ("trend", BEARISH, tf.trend)]


def rt_s7a():
    tf = structure(seq(*BEAR, (97, 98, 90, 91)))
    return [("new SH: highest high from #2 to #7", (101, d2(4), FIXED), level(tf.SH)),
            ("new SL: the break candle's low", (90, d2(7), FORMING), level(tf.SL))]


def rt_s7b():
    rows = seq(*BEAR, (97, 98, 90, 91), (91, 93, 88, 92), (92, 94, 88, 93), *[(92, 94, 89, 93)] * 4)
    after_lower = structure(rows, stop=d2(8) + 1)
    after_4 = structure(rows, stop=d2(12) + 1)
    after_5 = structure(rows)
    return [("SL after the lower low (#8)", (88, d2(8), FORMING), level(after_lower.SL)),
            ("SL after the 4th candle after #8 (#12)", (88, d2(8), FORMING), level(after_4.SL)),
            ("SL after the 5th candle after #8 (#13)", (88, d2(8), FIXED), level(after_5.SL)),
            ("breaks after the First", 1, len(after_5.breaks) - 1)]


def rt_s7c():
    tf = structure(seq(*BEAR, (97, 98, 90, 91), (91, 92, 85, 86)))
    return [("breaks (First and the BOS at #7 only)", 2, len(tf.breaks)),
            ("SL", (85, d2(8), FORMING), level(tf.SL))]


def rt_s7d():
    rows = seq(*BEAR, (97, 98, 90, 91), (95, 103, 94, 102))
    before = structure(rows, stop=d2(7) + 1)
    tf = structure(rows)
    return [("SL status before #8", FORMING, before.SL.status),
            ("last break", (d2(8), "CHoCH", BULLISH, 101, d2(4), d2(7)), brk(tf.breaks[-1]))]


def rt_s8a():
    tf = structure(seq(*BULL, (113, 122, 112, 121)))
    return [("new SL: lowest low from #2 to #7", (109, d2(4), FIXED), level(tf.SL)),
            ("new SH: the break candle's high", (122, d2(7), FORMING), level(tf.SH))]


def rt_s8b():
    rows = seq(*BULL, (113, 122, 112, 121), (121, 125, 120, 123), (122, 125, 121, 123), *[(122, 124, 121, 123)] * 4)
    after_higher = structure(rows, stop=d2(8) + 1)
    after_4 = structure(rows, stop=d2(12) + 1)
    after_5 = structure(rows)
    return [("SH after the higher high (#8)", (125, d2(8), FORMING), level(after_higher.SH)),
            ("SH after the 4th candle after #8 (#12)", (125, d2(8), FORMING), level(after_4.SH)),
            ("SH after the 5th candle after #8 (#13)", (125, d2(8), FIXED), level(after_5.SH)),
            ("breaks after the First", 1, len(after_5.breaks) - 1)]


def rt_s8c():
    tf = structure(seq(*BULL, (113, 122, 112, 121), (121, 128, 120, 127)))
    return [("breaks (First and the BOS at #7 only)", 2, len(tf.breaks)),
            ("SH", (128, d2(8), FORMING), level(tf.SH))]


def rt_s8d():
    rows = seq(*BULL, (113, 122, 112, 121), (115, 116, 107, 108))
    before = structure(rows, stop=d2(7) + 1)
    tf = structure(rows)
    return [("SH status before #8", FORMING, before.SH.status),
            ("last break", (d2(8), "CHoCH", BEARISH, 109, d2(4), d2(7)), brk(tf.breaks[-1]))]


def rt_s2():
    n = S2_CHECKED["candles"]
    return [(f"candles checked ({n:,}, every candle of RT-S1a to RT-S8d)", True, n > 0),
            ("violations", [], S2_CHECKED["violations"])]


TESTS = [
    ("RT-S1a", "S1", "14 candles with a range of 10, then one with a true range of 24", rt_s1a),
    ("RT-S1b", "S1", "Day 1 of 3 candles; a close far above SH on the 4th and the 15th candle; candles 5 to 14 "
                     "inside the range", rt_s1b),
    ("RT-S3a", "S3", "A high above SH, a close below it", rt_s3a),
    ("RT-S3b", "S3", "c = 0.5 (C = 5): closes of 109, 114.99 and 115 against SH 110", rt_s3b),
    ("RT-S4a", "S4", "Day 1 with different highs and lows", rt_s4a),
    ("RT-S4b", "S4", "A day-1 candle closes above the rest of day 1; the first close beyond the range is on day 2",
     rt_s4b),
    ("RT-S5a", "S5, S6", "Bearish trend, close below a fixed SL", rt_s5a),
    ("RT-S5b", "S5, S6", "Bearish trend, close above SH", rt_s5b),
    ("RT-S5c", "S5, S6", "Bullish trend, close above a fixed SH", rt_s5c),
    ("RT-S5d", "S5, S6", "Bullish trend, close below SL", rt_s5d),
    ("RT-S7a", "S7", "The levels after a bearish break", rt_s7a),
    ("RT-S7b", "S7", "A lower low, an equal low, then candles with no lower low (P = 5)", rt_s7b),
    ("RT-S7c ★", "S7", "A close below the SL while it is still forming", rt_s7c),
    ("RT-S7d ★", "S7", "A close above SH while the SL is still forming", rt_s7d),
    ("RT-S8a", "S8", "The levels after a bullish break", rt_s8a),
    ("RT-S8b", "S8", "A higher high, an equal high, then candles with no higher high (P = 5)", rt_s8b),
    ("RT-S8c ★", "S8", "A close above the SH while it is still forming", rt_s8c),
    ("RT-S8d ★", "S8", "A close below SL while the SH is still forming", rt_s8d),
    ("RT-S2", "S2", "Every candle of every sequence above: one SH and one SL; a trend after the first break", rt_s2),
]
