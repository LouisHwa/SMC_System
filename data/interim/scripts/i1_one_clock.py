"""
I1. One clock for every dataset

Run on its own, from the repo root with .venv active:
    python data/interim/scripts/i1_one_clock.py

Every dataset is put on one clock: Tickmill server time (New York + 7), the
clock the gold candles already use (V6 confirmed it on every trading day).

    Gold M15 and H4: already on server time, so nothing changes.
    Cross-market data (DXY, SPX, TNX): each row is a New York date with no
        time. An available_from column is added after the date: the server
        time from which the day's value may be used on a gold candle, taken
        from that day's closing time in its calendar (point 8):
            SPX  16:00 New York -> 23:00 server (20:00 on early-close days)
            DXY  17:00 New York -> 00:00 server the next day (earlier on
                 early-close days)
            TNX  15:00 New York -> 22:00 server. Its calendar has no closing
                 time; 15:00 was checked by hand. On TNX's early-close days
                 the value is final earlier, so 22:00 is late, never early.
    No price, date or other cell is changed.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import pandas as pd

from data.interim.scripts.common import (
    MT5_TIME_FORMAT, SERVER_SHIFT, YAHOO_FRAMES, Step, load_calendars, standalone,
)

TNX_CLOSE_NY = "15:00"
USUAL_CLOSE_NY = {"SPX": "16:00", "DXY": "17:00", "TNX": TNX_CLOSE_NY}

FROM_VV = [
    "V6: Tickmill server time is New York + 7 on every trading day (74 out-of-step days and 1,023 others "
    "all open at 01:00).",
    "V0: every cross-market date is a plain date with no time of day.",
    "V8 / point 8: each cross-market value must be used only from the moment it is known: SPX "
    "16:00, TNX 15:00 and DXY 17:00 New York, earlier on early-close days.",
]


def run(data):
    s = Step("I1", "One clock for every dataset", FROM_VV,
             "Each cross-market row gains available_from (the server time its value is known); gold is "
             "already on server time")
    out = dict(data)
    cals = load_calendars()
    s.info("M15, H4: already on server time (New York + 7, V6), unchanged")

    for name in YAHOO_FRAMES:
        df = data[name].copy()
        cal = cals[name].set_index("ny_date")
        missing = [d for d in df["Date"] if d not in cal.index]
        if missing:
            raise ValueError(f"{name}: dates not in the calendar: {missing}")
        if name == "TNX":
            close_ny = df["Date"] + " " + TNX_CLOSE_NY
        else:
            close_ny = cal.loc[df["Date"], "close_ny"].reset_index(drop=True)
            empty = df["Date"][close_ny == ""].tolist()
            if empty:
                raise ValueError(f"{name}: no closing time in the calendar for {empty}")
        known = pd.to_datetime(close_ny, format="%Y-%m-%d %H:%M") + SERVER_SHIFT
        df.insert(1, "available_from", known.dt.strftime(MT5_TIME_FORMAT))
        usual = close_ny.str[-5:] == USUAL_CLOSE_NY[name]
        s.info(f"{name}: available_from added to {len(df):,} rows; {int(usual.sum()):,} at the usual "
               f"{USUAL_CLOSE_NY[name]} New York close ({known[usual].dt.strftime('%H:%M').iloc[0]} server"
               f"{' the next day' if name == 'DXY' else ''}), {int((~usual).sum())} at an earlier close")
        status = cal.loc[df["Date"], "status"].reset_index(drop=True)
        if name == "TNX":
            early = df["Date"][status == "EARLY_CLOSE"].tolist()
            s.info(f"TNX: {len(early)} early-close days keep 22:00 server (late, never early): {', '.join(early)}")
        s.list_rows(f"{name} known earlier than usual (early close)", [
            f"{df['Date'][i]} ({status[i]}): closes {close_ny[i][-5:]} New York, available from "
            f"{df['available_from'][i]} server" for i in df.index[~usual]])
        out[name] = df
    return out, s


if __name__ == "__main__":
    standalone(run)
