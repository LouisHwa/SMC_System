"""
V4a. Missing candles (Verification)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v4_missing_candles.py

Question: is any candle (gold) or trading day (cross-market data) missing, and is
anything there that the calendar says should not be?

Each file is compared with its trading calendar (V4b checks the calendars).

Rules, fixed before the check runs:
Gold M15 and H4 (Tickmill calendar, server time)
    1. Every bar the calendar schedules is present: one every 15 minutes
       (M15) or 4 hours (H4) from the day's first to its last scheduled bar.
       A missing bar is a WARN.
    2. No bar falls outside the scheduled hours of a trading day (WARN).
    3. No bar falls on a closed day, a weekend or holiday (FAIL).
Cross-market data: DXY, S&P 500, TNX (their calendars, New York dates)
    4. Every row the calendar expects is present (WARN if missing) and no
       row falls on a closed day (FAIL).
Bars after 30 Sep 2026 are outside the calendar; V3 reports them.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

import pandas as pd

from data.raw.verification_validation.common import (
    WINDOW_END, YAHOO_FRAMES, Result, load_calendars, parse_numbers, parse_times,
    standalone,
)

GOLD = {
    # name -> (bar length in minutes, calendar first/last bar columns)
    "M15": (15, "first_m15_bar", "last_m15_bar"),
    "H4": (240, "first_h4_bar", "last_h4_bar"),
}
CLOSED = ("WEEKEND", "CLOSED_HOLIDAY")


def gold_frame(raw, name):
    nums = parse_numbers(raw, name, ("open", "high", "low", "close", "tickvol", "spread"))
    df = pd.DataFrame({"time": parse_times(raw, name), **nums}).dropna(subset=["time"])
    df["date"] = df.time.dt.strftime("%Y-%m-%d")
    return df.reset_index(drop=True)


def scheduled_slots(cal, name):
    """Every bar time the calendar says must exist, and each trading day's last slot."""
    minutes, f_col, l_col = GOLD[name]
    slots, last_slot = [], {}
    for _, row in cal[~cal.status.isin(CLOSED)].iterrows():
        first = pd.Timestamp(f"{row.server_date} {row[f_col]}")
        last = pd.Timestamp(f"{row.server_date} {row[l_col]}")
        slots.append(pd.date_range(first, last, freq=f"{minutes}min"))
        last_slot[row.server_date] = last
    return slots[0].append(slots[1:]), last_slot


def bar_text(b):
    ticks = "?" if pd.isna(b.tickvol) else f"{int(b.tickvol):,}"
    spread = "?" if pd.isna(b.spread) else f"{int(b.spread)}"
    return (f"O {b.open:.2f} H {b.high:.2f} L {b.low:.2f} C {b.close:.2f}, "
            f"tickvol {ticks}, spread {spread} pts")


def check_gold(r, raw, cal, name):
    df = gold_frame(raw, name)
    by_date = cal.set_index("server_date")
    expected, last_slot = scheduled_slots(cal, name)
    have = pd.DatetimeIndex(df.time)

    df = df[df.date.isin(by_date.index)].copy()        # bars after the window: V3
    df["status"] = df.date.map(by_date.status)
    on_closed = df[df.status.isin(CLOSED)]
    trading = df[~df.status.isin(CLOSED)]
    outside = trading[~trading.time.isin(expected)]
    missing = expected.difference(have)

    line = (f"{name}: {len(expected):,} bars scheduled, {len(df):,} in the window; "
            f"{len(missing):,} missing, {len(outside):,} outside the scheduled hours, "
            f"{len(on_closed):,} on closed days")
    if len(on_closed):
        r.fail(line)
    elif len(missing) or len(outside):
        r.warn(line)
    else:
        r.info(line)

    sorted_have = have.sort_values()
    rows = []
    for t in missing:
        i = sorted_have.searchsorted(t)
        before = f"{sorted_have[i - 1]:%H:%M}" if i > 0 else "none"
        after = f"{sorted_have[i]:%H:%M}" if i < len(sorted_have) else "none"
        rows.append(f"{t:%Y-%m-%d %H:%M} ({t:%a} {by_date.at[t.strftime('%Y-%m-%d'), 'status']}); "
                    f"bar before {before}, bar after {after}")
    r.list_rows(f"{name} missing bar", rows)
    r.list_rows(f"{name} bar outside the scheduled hours", [
        f"{b.time:%Y-%m-%d %H:%M} ({by_date.at[b.date, 'event'] or b.status}, scheduled close "
        f"{by_date.at[b.date, 'close_server']}) {bar_text(b)}" for b in outside.itertuples()])
    r.list_rows(f"{name} bar on a closed day", [
        f"{b.time:%Y-%m-%d %H:%M} ({b.status}) {bar_text(b)}" for b in on_closed.itertuples()])


def check_yahoo(r, raw, cal, name):
    dates = set(parse_times(raw, name).dropna().dt.strftime("%Y-%m-%d"))
    c = cal.copy()
    c["expects"] = c.expected_daily_bar == "1"
    c["has"] = c.ny_date.isin(dates)
    missing = c[c.expects & ~c.has]
    on_closed = c[~c.expects & c.has]

    line = (f"{name}: calendar expects {c.expects.sum():,} rows, file has {len(dates):,}; "
            f"{len(missing)} missing, {len(on_closed)} on closed days")
    if len(on_closed):
        r.fail(line)
    elif len(missing):
        r.warn(line)
    else:
        r.info(line)

    def describe(x):
        return (f"{x.ny_date} {x.weekday} {x.status}{' ' + x.event if x.event else ''}: calendar "
                f"expects a row: {'yes' if x.expects else 'no'}, file has one: {'yes' if x.has else 'no'}")

    r.list_rows(f"{name} missing day", [describe(x) for x in missing.itertuples()])
    r.list_rows(f"{name} row on a closed day", [describe(x) for x in on_closed.itertuples()])


def run(raw):
    r = Result("V4a", "Missing candles", "Verification",
               "Every bar or trading day the calendar schedules is present, nothing outside the "
               "scheduled hours, nothing on closed days")
    cals = load_calendars()
    check_gold(r, raw, cals["XAUUSD"], "M15")
    check_gold(r, raw, cals["XAUUSD"], "H4")
    for name in YAHOO_FRAMES:
        check_yahoo(r, raw, cals[name], name)
    return r


if __name__ == "__main__":
    standalone(run)
