"""
Algorithm 3.1: compute ATR and track swing levels (rules S1, S4, S7, S8).

Holds the state of one timeframe (its closed candles, true ranges, ATR, the
swing high SH, the swing low SL and the trend) and the four procedures that
Algorithm 3.2 calls each time a candle closes:
    update-atr               one ATR(14) value for the newest candle, Wilder
                             smoothing, counted from the first candle (S1)
    update-initial-range     SH and SL of the first trading day (S4)
    update-forming-level     fixes a forming level after P candles with no
                             new extreme (S7, S8)
    set-levels-after-break   the new SH and SL after a break (S7, S8)
M15 and H4 each keep their own copy, so the two never share values.
"""

from dataclasses import dataclass, field

from layer1.scripts.params import ATR_PERIOD

FIXED, FORMING = "FIXED", "FORMING"
BULLISH, BEARISH, NONE = "BULLISH", "BEARISH", "NONE"


@dataclass
class Level:
    kind: str            # "SH" or "SL"
    value: float
    index: int           # candle that set it
    status: str          # FIXED or FORMING
    count: int = 0       # candles since it last moved (FORMING only)


@dataclass
class Timeframe:
    name: str
    time: list = field(default_factory=list)     # open time, server time
    open: list = field(default_factory=list)
    high: list = field(default_factory=list)
    low: list = field(default_factory=list)
    close: list = field(default_factory=list)
    tr: list = field(default_factory=list)
    atr: list = field(default_factory=list)
    SH: Level = None
    SL: Level = None
    trend: str = NONE
    range_set: bool = False
    breaks: list = field(default_factory=list)


def update_atr(tf, i):
    if i == 0:
        tr = tf.high[0] - tf.low[0]                      # no previous close on the first candle
    else:
        prev = tf.close[i - 1]
        tr = max(tf.high[i] - tf.low[i], abs(tf.high[i] - prev), abs(tf.low[i] - prev))
    tf.tr.append(tr)
    if i < ATR_PERIOD - 1:
        tf.atr.append(None)                              # S1: ATR starts from the first candle
    elif i == ATR_PERIOD - 1:
        tf.atr.append(sum(tf.tr) / ATR_PERIOD)
    else:
        tf.atr.append(((ATR_PERIOD - 1) * tf.atr[i - 1] + tr) / ATR_PERIOD)   # Wilder smoothing


def update_initial_range(tf, i):
    """S4: runs until the range is set."""
    if tf.time[i][:10] == tf.time[0][:10]:               # candle i opens on the first trading day
        if tf.SH is None or tf.high[i] > tf.SH.value:
            tf.SH = Level("SH", tf.high[i], i, FIXED)
        if tf.SL is None or tf.low[i] < tf.SL.value:
            tf.SL = Level("SL", tf.low[i], i, FIXED)
    else:
        tf.range_set = True                              # the first day has closed; breaks checked from i


def update_forming_level(tf, level, i, P):
    """S7, S8: called on a candle with no break."""
    if level.status != FORMING:
        return
    beyond = tf.low[i] < level.value if level.kind == "SL" else tf.high[i] > level.value
    if beyond:                                           # strictly beyond, wicks included
        level.value = tf.low[i] if level.kind == "SL" else tf.high[i]
        level.index, level.count = i, 0                  # count restarts
    else:
        level.count += 1
        if level.count == P:
            level.status = FIXED                         # fixed at the close of the P-th candle


def set_levels_after_break(tf, direction, broken, i):
    """S7, S8: one level fixed at once, the other forming from the break candle."""
    span = range(broken.index + 1, i + 1)
    if direction == BEARISH:
        k = max(span, key=lambda n: tf.high[n])          # highest high, first if tied
        return Level("SH", tf.high[k], k, FIXED), Level("SL", tf.low[i], i, FORMING)
    k = min(span, key=lambda n: tf.low[n])               # lowest low, first if tied
    return Level("SH", tf.high[i], i, FORMING), Level("SL", tf.low[k], k, FIXED)
