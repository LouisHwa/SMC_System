"""
V3. Coverage (Verification)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v3_coverage.py

Question: does each file cover the window the study needs?

Rules, fixed before the check runs:
    1. The first date is on or before 1 Jul 2022 and the last date on or
       after 30 Sep 2026. Otherwise FAIL.
    2. Every row dated after 30 Sep 2026 is listed (WARN): it is outside the
       study window and is trimmed in cleaning.
Dates are compared, not times (M15 starts at 01:00 because of the 00:00 to
01:00 daily break). Rows with an unreadable timestamp are V0's job and are
skipped here.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

import pandas as pd

from data.raw.verification_validation.common import (
    FRAMES, WINDOW_END, WINDOW_START, Result, fmt_time, parse_times, standalone,
)


def run(raw):
    r = Result("V3", "Coverage", "Verification",
               f"First date on or before {WINDOW_START.date()}, last date on or after "
               f"{WINDOW_END.date()}; rows after the window listed")

    for name in FRAMES:
        t = parse_times(raw, name).dropna()
        first = t.iloc[0] if len(t) else pd.NaT
        last = t.iloc[-1] if len(t) else pd.NaT
        span = f"{name}: {fmt_time(name, first)} to {fmt_time(name, last)}, {len(t):,} rows"
        problems = []
        if pd.isna(first) or first.normalize() > WINDOW_START:
            problems.append(f"starts after {WINDOW_START.date()}")
        if pd.isna(last) or last.normalize() < WINDOW_END:
            problems.append(f"ends before {WINDOW_END.date()}")
        if problems:
            r.fail(f"{span}; " + "; ".join(problems))
        else:
            r.info(f"{span}; covers the window")

        after = t[t.dt.normalize() > WINDOW_END]
        if len(after):
            r.warn(f"{name}: {len(after):,} row(s) after {WINDOW_END.date()}, trim in cleaning")
            r.list_rows(f"{name} row after the window", [fmt_time(name, x) for x in after])
    return r


if __name__ == "__main__":
    standalone(run)
