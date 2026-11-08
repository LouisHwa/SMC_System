"""
V6. The broker's clock (Validation)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v6_broker_clock.py

Outside fact: gold reopens after its daily break at 18:00 New York time,
every trading day, all year.

If server time = New York + 7 (the US rule), that reopen is 01:00 server on
every day. A server that followed European daylight saving instead would
show it at 00:00 on the days when US and European clocks are out of step
(the weeks between their different spring and autumn change dates). So
those days decide which clock the broker uses.

Rules, fixed before the check runs:
    1. On every out-of-step trading day, the first bar is at 01:00 (FAIL if
       not: the clock would not be New York + 7).
    2. On every other trading day, the first bar is at 01:00 (WARN if not).
"""

import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from data.raw.verification_validation.common import WINDOW_END, Result, parse_times, standalone

NY = ZoneInfo("America/New_York")
EUROPE = ZoneInfo("Europe/Athens")       # GMT+2 winter, GMT+3 summer, European change dates
REOPEN = "01:00"


def offset(day, zone):
    return datetime(day.year, day.month, day.day, 12, tzinfo=zone).utcoffset() / timedelta(hours=1)


def run(raw):
    r = Result("V6", "The broker's clock", "Validation",
               "Every trading day opens at 01:00 server (18:00 New York), including the days US and "
               "European clocks are out of step")
    t = parse_times(raw, "M15").dropna()
    t = t[t.dt.normalize() <= WINDOW_END]
    first = t.groupby(t.dt.normalize()).min()
    out_of_step = [d for d in first.index if offset(d, NY) + 7 != offset(d, EUROPE)]
    others = [d for d in first.index if d not in set(out_of_step)]

    def late(days):
        return [f"{d:%Y-%m-%d %a}: first bar {first[d]:%H:%M}" for d in days if f"{first[d]:%H:%M}" != REOPEN]

    late_step, late_other = late(out_of_step), late(others)
    (r.fail if late_step else r.info)(
        f"{len(out_of_step)} trading days with US and European clocks out of step: first bar at "
        f"{REOPEN} on {len(out_of_step) - len(late_step)}, elsewhere on {len(late_step)}")
    (r.warn if late_other else r.info)(
        f"{len(others):,} other trading days: first bar at {REOPEN} on {len(others) - len(late_other):,}, "
        f"elsewhere on {len(late_other)}")
    r.list_rows("out-of-step trading day", [f"{d:%Y-%m-%d %a}: first bar {first[d]:%H:%M}" for d in out_of_step])
    r.list_rows("out-of-step day not opening at 01:00", late_step)
    r.list_rows("other day not opening at 01:00", late_other)
    return r


if __name__ == "__main__":
    standalone(run)
