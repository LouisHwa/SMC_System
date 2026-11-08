"""
Algorithm 3.4: determine the H4 bias and check alignment (rule O6).

on-h4-close runs Algorithm 3.2 on each closed H4 candle and sets the bias to
the H4 trend; before the first H4 break the bias is UNDEFINED. main.py runs it
before the M15 candle that closes at the same moment, so that M15 candle
already sees the newest bias. is-aligned is called when a new zone becomes
active: no zone is aligned while the bias is undefined.
"""

from layer1.scripts.algo3_1_atr_swings import NONE
from layer1.scripts.algo3_2_structure import on_candle_close

UNDEFINED = "UNDEFINED"


def on_h4_close(h4, candle, c, P):
    """Returns the H4 bias after this candle."""
    on_candle_close(h4, candle, c, P)
    return UNDEFINED if h4.trend == NONE else h4.trend


def is_aligned(bias, zone):
    if bias == UNDEFINED:
        return False                                     # no trade before the first H4 break
    return bias == zone.direction                        # uses only closed H4 candles
