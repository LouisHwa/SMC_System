"""
I6. Join the cross-market data onto the gold candles

Run on its own, from the repo root with .venv active (runs I1 to I5 first):
    python data/interim/scripts/i6_join_cross_market.py

Each gold candle (M15 and H4) takes, for each cross-market series, the latest
row whose available_from (I1) is at or before the candle's open time: an
"as-of" join. A candle's time is its open time (the H4 candle "20:00" runs
20:00 to 24:00), so a close that arrives while a candle is running is used
from the next candle: never early, at most one candle late. No value is used
before its market has closed (point 8). Two columns
are added per series:
    <series>_date   the New York date of the row used
    <series>_close  its close
A day with no row of its own keeps the previous close (forward-fill): the US
holidays when gold trades (point 7), the 31 missing DXY rows (D5, point 4) and
the stale DXY row dropped by I5 (D4). Every such day is listed.

Candles before a series' first value is known (1 Jul 2022, inside the
warm-up quarter) have nothing to take: their two cells stay empty and are
counted.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import pandas as pd

from data.interim.scripts import (
    i1_one_clock, i2_trim_window, i3_clean_m15, i4_rebuild_h4, i5_clean_cross_market,
)
from data.interim.scripts.common import MT5_FRAMES, MT5_TIME_FORMAT, YAHOO_FRAMES, Step, server_times, standalone

FROM_VV = [
    "V8 / point 8: each cross-market value is known only from its market's close (I1 gave every row its "
    "available_from).",
    "V8 / point 7: 29 gold trading days have no DXY row and 31 no SPX or TNX row, all US holidays, never 2 "
    "in a row.",
    "V4a / point 4: the 31 missing DXY rows are US holidays on which ICE traded (D5: forward-fill).",
]


def join(gold, series, name):
    """gold with <name>_date and <name>_close: the latest row known at each candle's time."""
    key = name.lower()
    left = pd.DataFrame({"t": server_times(gold, "M15")})
    right = pd.DataFrame({
        "t": pd.to_datetime(series["available_from"], format=MT5_TIME_FORMAT),
        f"{key}_date": series["Date"],
        f"{key}_close": series["Close"],
    })
    joined = pd.merge_asof(left, right, on="t", direction="backward", allow_exact_matches=True)
    return gold.assign(**{c: joined[c].fillna("").to_numpy() for c in (f"{key}_date", f"{key}_close")})


def run(data):
    s = Step("I6", "Join the cross-market data onto the gold candles", FROM_VV,
             "Each gold candle takes each series' latest close known at its time (as-of join)")
    out = dict(data)
    for gold_name in MT5_FRAMES:
        df = data[gold_name]
        for name in YAHOO_FRAMES:
            df = join(df, data[name], name)
            empty = df[f"{name.lower()}_close"] == ""
            s.info(f"{gold_name}: {name} close attached to {int((~empty).sum()):,} candles; "
                   f"{int(empty.sum())} before its first value is known (empty)")
        out[gold_name] = df

    # Days with no row of their own: gold server dates the series has no row for.
    gold_days = pd.Series(sorted(set(data["M15"]["time"].str[:10])))
    for name in YAHOO_FRAMES:
        have = set(data[name]["Date"])
        dates = data[name]["Date"].sort_values()
        carried = [d for d in gold_days if d not in have and d > dates.iloc[0]]
        s.info(f"{name}: {len(carried)} gold trading day(s) with no {name} row of their own; the previous "
               f"close is carried forward")
        s.list_rows(f"{name} day carried forward",
                    [f"{d}: keeps the close of {dates[dates < d].iloc[-1]}" for d in carried])
    return out, s


if __name__ == "__main__":
    standalone(run, earlier=[i1_one_clock.run, i2_trim_window.run, i3_clean_m15.run, i4_rebuild_h4.run,
                             i5_clean_cross_market.run])
