"""
Algorithm 3.3: identify order blocks on M15 (rules O1 to O6).

on-m15-close runs on each closed M15 candle, after Algorithm 3.2, in a fixed
order: update the active zones (touch, then opposite CHoCH, then E candles),
complete a break that waited one candle for a late gap, then search for the
order block of a new BOS or CHoCH (a First break makes none).
select-ob walks the move from its first candle, so the earliest candidate
wins: an opposing candle k (body at least B) with a gap of at least
G = g x ATR(k) in pattern A (k to k+2) or B (k+1 to k+3, where k+2 must also
push away from k), untouched from the candle that completes the gap (k+2 for
A, k+3 for B) to the confirmation candle. A candle is never selected twice.
Returns the zones that become active at the close of this candle.

If ATR does not yet exist at candle k (the first 13 candles of the data),
G cannot be measured, so that candle is not a candidate.
"""

from dataclasses import dataclass, field

from layer1.scripts.algo3_1_atr_swings import BEARISH, BULLISH

ACTIVE, MITIGATED, EXPIRED, RETIRED = "ACTIVE", "MITIGATED", "EXPIRED", "RETIRED"


@dataclass
class Zone:
    top: float
    bottom: float
    direction: str
    k: int               # the order block candle
    break_index: int
    confirm: int         # confirmation candle: the zone is active from its close
    pattern: str         # "A" or "B"
    gap: float
    status: str = ACTIVE
    end: int = None      # candle on which the status changed
    aligned: bool = None # set by main.py with Algorithm 3.4


@dataclass
class OrderBlocks:
    g: float
    B: float
    E: int
    zones: list = field(default_factory=list)
    used: set = field(default_factory=set)
    waiting: dict = None


def on_m15_close(ob, tf, j, brk):
    """Called after Algorithm 3.2 has processed candle j."""
    for zone in [z for z in ob.zones if z.status == ACTIVE]:
        update_zone(ob, tf, zone, j, brk)
    new = []
    if ob.waiting is not None:                           # the break closed on the previous candle
        zone = select_ob(ob, tf, ob.waiting, j)          # a gap may complete on this candle
        ob.waiting = None
        if zone is not None:
            new.append(zone)
    if brk is not None and brk["type"] in ("BOS", "CHoCH"):   # a First break makes no order block
        zone = select_ob(ob, tf, brk, j)
        if zone is not None:
            new.append(zone)
        else:
            ob.waiting = brk                             # wait one candle
    ob.zones += new
    return new


def select_ob(ob, tf, brk, last):
    """O3, O4, O5: last is the break candle or the candle after it."""
    for k in range(brk["move_start"], brk["index"]):     # inside the move, before the break candle
        if k in ob.used or not is_opposing(tf, k, brk["direction"]):
            continue
        if abs(tf.close[k] - tf.open[k]) < ob.B * (tf.high[k] - tf.low[k]):
            continue                                     # body rule
        result = find_gap(ob, tf, k, brk["direction"], last)
        if result is not None and is_untouched(tf, k, brk["direction"], result[2], last):  # from the completion candle
            ob.used.add(k)                               # a candle is never selected twice
            pattern, gap, _ = result
            return Zone(tf.high[k], tf.low[k], brk["direction"], k, brk["index"], last, pattern, gap)
    return None


def find_gap(ob, tf, k, direction, last):
    """O1. Pattern A is tried first. Returns (pattern, gap, completion candle z) or None."""
    if tf.atr[k] is None:
        return None
    G = ob.g * tf.atr[k]
    for pattern, first, z, middles in (("A", k, k + 2, (k + 1,)), ("B", k + 1, k + 3, (k + 1, k + 2))):
        if z > last or any(is_opposing(tf, m, direction) for m in middles):
            continue                                     # not closed yet, or k is not the last opposing candle
        if pattern == "B" and not is_push(tf, k, direction):
            continue                                     # k+2 must push away from k
        gap = tf.low[z] - tf.high[first] if direction == BULLISH else tf.low[first] - tf.high[z]
        if gap > 0 and gap >= G:
            return pattern, gap, z
    return None


def is_opposing(tf, k, direction):
    if direction == BULLISH:
        return tf.close[k] < tf.open[k]                  # a bearish candle
    return tf.close[k] > tf.open[k]                      # a bullish candle


def is_push(tf, k, direction):
    """O1, pattern B only: k+2 closes beyond candle k and does not retrace past k+1."""
    if direction == BULLISH:
        return tf.close[k + 2] > tf.high[k] and tf.low[k + 2] >= tf.low[k + 1]
    return tf.close[k + 2] < tf.low[k] and tf.high[k + 2] <= tf.high[k + 1]


def is_untouched(tf, k, direction, start, end):
    """O4."""
    for n in range(start, end + 1):
        if direction == BULLISH and tf.low[n] <= tf.high[k]:
            return False
        if direction == BEARISH and tf.high[n] >= tf.low[k]:
            return False
    return True


def update_zone(ob, tf, zone, j, brk):
    """O6: touch first, then an opposite M15 CHoCH, then E candles."""
    if (zone.direction == BULLISH and tf.low[j] <= zone.top) or \
            (zone.direction == BEARISH and tf.high[j] >= zone.bottom):
        zone.status = MITIGATED
    elif brk is not None and brk["type"] == "CHoCH" and brk["direction"] != zone.direction:
        zone.status = EXPIRED
    elif j - zone.confirm >= ob.E:
        zone.status = RETIRED
    if zone.status != ACTIVE:
        zone.end = j
