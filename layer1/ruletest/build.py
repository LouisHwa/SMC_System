"""
Builds the candle sequences of the rule tests (layer1/layer1_ruletest_plan.md).

A candle is (open, high, low, close). Times are given here: M15 candles run
01:00 to 23:45 server time each day (92 a day), H4 candles 00:00 to 20:00 (6
a day), from 1 Jan 2024. The weekday plays no part in Layer 1.

    seq(*day2)      day 1 = 14 identical candles (105, 110, 100, 105), so
                    SH = 110, SL = 100 and ATR = 10; then the day-2 candles.
                    Day-2 candle #n has index 13 + n (see d2).
    days(*days)     several full days, for the tests that need H4 candles.
"""

from types import SimpleNamespace

import pandas as pd

START = pd.Timestamp("2024-01-01")
DAY1 = [(105, 110, 100, 105)] * 14

# The defaults of a sequence (layer1_ruletest_plan.md): c = 0, P = 5, g = 0, B = 0, E = 276.
DEFAULTS = dict(c=0.0, P=5, g=0.0, B=0.0, E=276, SL_BUFFER=250, RR_RATIO=2.0, POINT=0.01)


def params(**changes):
    return SimpleNamespace(**{**DEFAULTS, **changes})


def d2(n):
    """Index of day-2 candle #n in a seq()."""
    return 13 + n


def _rows(days, first, step):
    rows = []
    for d, candles in enumerate(days):
        for n, candle in enumerate(candles):
            t = START + pd.Timedelta(days=d) + first + n * step
            rows.append((t.strftime("%Y-%m-%d %H:%M:%S"), *candle))
    return rows


def seq(*day2, day1=DAY1):
    return _rows([day1, list(day2)], pd.Timedelta(hours=1), pd.Timedelta(minutes=15))


def days(*m15_days):
    return _rows(m15_days, pd.Timedelta(hours=1), pd.Timedelta(minutes=15))


def h4_days(*h4_days):
    return _rows(h4_days, pd.Timedelta(0), pd.Timedelta(hours=4))
