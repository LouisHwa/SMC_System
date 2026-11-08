"""
V8. Dates line up between files (Verification)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v8_dates_line_up.py

Question: do the cross-market dates fit the gold dates?

A cross-market row is one New York trading day. A gold server day D runs from 17:00
New York on D-1 to 17:00 New York on D (server = New York + 7), so the same
date is the same trading day. Moving each value to the moment it is known on
the gold clock is done in cleaning, not here.

Rules, fixed before the check runs:
    1. Every gold trading day with no cross-market row is listed, with the reason
       from the calendars (WARN): cleaning repeats the previous value on those
       days (forward-fill).
    2. Every cross-market date with no gold bars is listed (WARN): its value could
       only be used from the next gold day.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from data.raw.verification_validation.common import (
    WINDOW_END, WINDOW_START, YAHOO_FRAMES, Result, load_calendars, parse_times, standalone,
)


def run(raw):
    r = Result("V8", "Dates line up between files", "Verification",
               "Gold days without a cross-market row and cross-market days without gold are listed")
    cals = load_calendars()
    gold = cals["XAUUSD"].set_index("server_date")
    m15 = parse_times(raw, "M15").dropna().dt.strftime("%Y-%m-%d")
    gold_days = {d for d in m15 if f"{WINDOW_START.date()}" <= d <= f"{WINDOW_END.date()}"}

    for name in YAHOO_FRAMES:
        cal = cals[name].set_index("ny_date")
        dates = set(parse_times(raw, name).dropna().dt.strftime("%Y-%m-%d"))
        no_yahoo, no_gold = sorted(gold_days - dates), sorted(dates - gold_days)

        # Rules 1 and 2.
        (r.warn if no_yahoo or no_gold else r.info)(
            f"{name}: {len(no_yahoo)} of {len(gold_days):,} gold trading days have no {name} row; "
            f"{len(no_gold)} {name} days have no gold bars")
        r.list_rows(f"gold day with no {name} row", [
            f"{d}: gold {gold.at[d, 'status']}; {name} {cal.at[d, 'status']} {cal.at[d, 'event']}".rstrip()
            for d in no_yahoo])
        r.list_rows(f"{name} day with no gold bars", [f"{d}: {name} {cal.at[d, 'status']}" for d in no_gold])
    return r


if __name__ == "__main__":
    standalone(run)
