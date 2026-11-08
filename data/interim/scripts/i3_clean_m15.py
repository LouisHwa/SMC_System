"""
I3. Clean the gold M15

Run on its own, from the repo root with .venv active (runs I1 and I2 first):
    python data/interim/scripts/i3_clean_m15.py

    Candles outside trading hours: every M15 candle the Tickmill calendar
        does not schedule is dropped, the same schedule V4a judged against
        (point 3). They include the 2 flat M15 candles (point 1).
    Spread: the column is dropped (point 5); the backtest uses a fixed cost.
    D1, the missing candle at 9 Sep 2026 02:00: left as a gap, not filled.
        Every scheduled candle with no M15 candle is listed.
    D2 and D3: the candles that differ from FXTM, the isolated wicks and the
        opening jump (points 10, 12) are kept unchanged; no price is changed.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from data.interim.scripts import i1_one_clock, i2_trim_window
from data.interim.scripts.common import Step, load_calendars, server_times, standalone
from data.raw.verification_validation.scripts.v4_missing_candles import scheduled_slots

FROM_VV = [
    "V4a / point 3: in M15, 7 candles fall outside trading hours and 1 is missing (9 Sep 2026 02:00).",
    "V2 / point 1: the 2 flat M15 candles (24 Dec 2024 21:00 and 21:15) are 2 of those 7.",
    "V7 / point 5: the spread is 0 on 27.5% of M15 candles, so the column is not usable.",
    "V9b, V10 / points 10, 12: 447 candles differ from FXTM by more than 0.1%; 21 isolated wicks and "
    "1 opening jump.",
]


def run(data):
    s = Step("I3", "Clean the gold M15", FROM_VV,
             "Drop the candles outside trading hours and the spread column; leave the missing candle as a "
             "gap (D1); keep every other price unchanged (D2, D3)")
    out = dict(data)
    df = data["M15"]
    t = server_times(df, "M15")
    scheduled = scheduled_slots(load_calendars()["XAUUSD"], "M15")[0]

    outside = ~t.isin(scheduled)
    flat = df["high"] == df["low"]
    s.info(f"M15: {len(df):,} candles, {int(outside.sum())} outside trading hours dropped "
           f"({int((outside & flat).sum())} of them flat), {int((~outside).sum()):,} kept")
    s.list_rows("M15 candle dropped (outside trading hours)",
                [",".join(df.loc[i].tolist()) for i in df.index[outside]])

    gaps = scheduled.difference(t)
    s.info(f"M15: {len(gaps)} scheduled candle(s) with no data, left as a gap (D1)")
    s.list_rows("M15 gap left (D1)", [f"{g:%Y-%m-%d %H:%M}" for g in gaps])

    s.info("M15: spread column dropped (point 5)")
    s.info("M15: no price changed; the candles that differ from FXTM, the isolated wicks and the opening "
           "jump are kept as they are (D2, D3); every one is listed under V9b and V10 in the raw report")
    out["M15"] = df[~outside].drop(columns="spread").reset_index(drop=True)
    return out, s


if __name__ == "__main__":
    standalone(run, earlier=[i1_one_clock.run, i2_trim_window.run])
