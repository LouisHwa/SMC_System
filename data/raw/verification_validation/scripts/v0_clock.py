"""
V0. Clock of each file (Verification)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v0_clock.py

Every later check compares times, so each file's timestamps are checked
first. Nothing is converted here.

Rules, fixed before the check runs:
    1. Every gold timestamp can be read ("YYYY-MM-DD HH:MM:SS").
    2. Every M15 time is on the 15-minute grid (:00, :15, :30, :45) and every
       H4 time on the 4-hour grid (00:00, 04:00, ... 20:00).
    3. Every cross-market date is a plain date ("YYYY-MM-DD", no time of day).
Any break is a FAIL. The report also states which clock each file uses.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from data.raw.verification_validation.common import (
    MT5_FRAMES, TIME_COL, YAHOO_FRAMES, Result, parse_times, standalone,
)

CLOCK_TABLE = [
    "| File | Clock | What a time means |",
    "|---|---|---|",
    "| Gold M15 and H4 | Broker server time = New York time + 7 hours (GMT+2 in US winter, "
    "GMT+3 in US summer) | The moment the candle opens: 10:15 is the candle from 10:15:00 to 10:29:59 |",
    "| DXY, S&P 500, TNX | New York trading day, date only | The value belongs to that whole trading "
    "day; its Close is the price at that market's close |",
]

GRID = {
    "M15": ("15-minute grid", lambda t: (t.dt.minute % 15 != 0) | (t.dt.second != 0)),
    "H4": ("4-hour grid", lambda t: (t.dt.hour % 4 != 0) | (t.dt.minute != 0) | (t.dt.second != 0)),
}


def run(raw):
    r = Result("V0", "Clock of each file", "Verification",
               "Every timestamp is readable and on its grid; cross-market dates have no time of day")

    for name in MT5_FRAMES:
        text = raw.frames[name][TIME_COL[name]]
        t = parse_times(raw, name)
        desc, off_grid = GRID[name]
        unreadable = text[t.isna()]
        off = text[t.notna() & off_grid(t)]
        line = (f"{name}: {len(text):,} timestamps, {len(unreadable):,} unreadable, "
                f"{len(off):,} off the {desc}")
        (r.fail if len(unreadable) or len(off) else r.info)(line)
        r.list_rows(f"{name} unreadable timestamp", unreadable.fillna("<empty>"))
        r.list_rows(f"{name} off the {desc}", off)

    for name in YAHOO_FRAMES:
        text = raw.frames[name][TIME_COL[name]]
        # Strict YYYY-MM-DD: an unreadable date and a date with a time both fail.
        not_plain = text[parse_times(raw, name).isna()]
        line = f"{name}: {len(text):,} dates, {len(not_plain):,} not a plain date"
        (r.fail if len(not_plain) else r.info)(line)
        r.list_rows(f"{name} not a plain date", not_plain.fillna("<empty>"))

    r.extra_md = ["**Clock of each file**", ""] + CLOCK_TABLE
    return r


if __name__ == "__main__":
    standalone(run)
