"""
V4b. Official calendars (Validation)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v4b_calendars.py

A trading calendar has one row per day for each market: open, closed or
closed early, its hours, the bars (gold) or daily row (cross-market data) to expect, and
the official source. V4a judges the data against these calendars, so V4b
checks them first. V4b never reads the price data.

Inputs (data/raw/verification_validation/calendars/):
    tickmill_xauusd_calendar_*.csv            gold, broker server time
    GSPC_ / TNX_ / DX-Y.NYB_calendar_*.csv    cross-market data, New York dates
    notice_review_xauusd.csv, notice_review_yahoo.csv
        each cited source read once, its wording for each date recorded

Rules, fixed before the check runs:
    1. One row per day of the window, and each weekday matches its date.
    2. The clock is right: gold's server offset is New York + 7 (GMT+3 while
       New York is on summer time, GMT+2 otherwise); the cross-market calendars carry
       New York's own offset (UTC-4 / UTC-5).
    3. Each row is consistent: WEEKEND only on Saturday and Sunday; a closed
       day has no hours and expects nothing; gold's first and last bar and its
       bar count follow from its open and close.
    4. Every source a calendar cites is reviewed, covers the date it is cited
       for, and agrees with the calendar on that date; every holiday has a
       source.
FAIL if rule 1, 2 or 3 is broken, or a reviewed source contradicts the
calendar. WARN if a cited source is not reviewed or does not cover its date,
or a holiday has no source.
"""

import re
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

import pandas as pd

from data.raw.verification_validation.common import (
    WINDOW_END, WINDOW_START, Result, load_calendars, load_notice_review,
    load_notice_review_yahoo, standalone,
)

NY = ZoneInfo("America/New_York")
CLOSED = ("WEEKEND", "CLOSED_HOLIDAY")
GOLD_NORMAL = ("01:02", "23:57")               # gold's OPEN hours, server time
YAHOO = ("SPX", "TNX", "DXY")

# Review entry -> calendar statuses it supports. "HOLIDAY_OPEN" is a holiday
# calendar's "open1" (open, hours announced in a later notice), so any open
# status fits.
YAHOO_STATUS = {
    "CLOSED": {"CLOSED_HOLIDAY"},
    "HOLIDAY_OPEN": {"HOLIDAY_TRADING", "OPEN", "EARLY_CLOSE", "HOLIDAY_EARLY_CLOSE", "MODIFIED_HOURS"},
    "REGULAR": {"OPEN"},
}
EARLY_CLOSE_STATUSES = {"EARLY_CLOSE", "HOLIDAY_EARLY_CLOSE"}


def short(url):
    return url.rstrip("/").rsplit("/", 1)[-1]


def ny_offset_hours(day):
    """New York's UTC offset at noon on that day: -4 in summer, -5 in winter."""
    return int(datetime(day.year, day.month, day.day, 12, tzinfo=NY).utcoffset() / timedelta(hours=1))


def floor_to(t, minutes):
    return t - timedelta(minutes=(t.hour * 60 + t.minute) % minutes)


# ------------------------------------------------------- rules 1, 2 and 3

def check_days(problems, name, c, date_col):
    """Rule 1: one row per day of the window, weekday right."""
    d = pd.to_datetime(c[date_col], format="%Y-%m-%d", errors="coerce")
    window = pd.date_range(WINDOW_START, WINDOW_END, freq="D")
    problems += [f"{name}: no row for {x.date()}" for x in sorted(set(window) - set(d.dropna()))]
    problems += [f"{name}: row outside the window {x.date()}" for x in sorted(set(d.dropna()) - set(window))]
    problems += [f"{name}: more than one row for {x.date()}" for x in sorted(set(d[d.duplicated()].dropna()))]
    problems += [f"{name}: unreadable date {x!r}" for x in c[date_col][d.isna()]]
    wrong_day = c.index[d.notna() & (c.weekday != d.dt.strftime("%a"))]
    problems += [f"{name} {c.at[i, date_col]}: weekday {c.at[i, 'weekday']}" for i in wrong_day]
    return d


def check_gold_calendar(r, c):
    problems = []
    d = check_days(problems, "XAUUSD", c, "server_date")
    for i, row in c.iterrows():
        if pd.isna(d[i]):
            continue
        day, ds = d[i], row.server_date
        say = lambda msg: problems.append(f"XAUUSD {ds} ({row.status}): {msg}")
        if row.server_utc_offset != f"GMT+{ny_offset_hours(day) + 7}":
            say(f"offset {row.server_utc_offset}, New York + 7 gives GMT+{ny_offset_hours(day) + 7}")
        if (day.dayofweek >= 5) != (row.status == "WEEKEND"):
            say("WEEKEND must be exactly Saturday and Sunday")
        if row.status in CLOSED:
            if row.open_server or row.close_server or row.expected_m15_bars != "0" or row.expected_h4_bars != "0":
                say("closed day with hours or expected bars")
            continue
        try:
            o = datetime.strptime(f"{ds} {row.open_server}", "%Y-%m-%d %H:%M")
            cl = datetime.strptime(f"{ds} {row.close_server}", "%Y-%m-%d %H:%M")
        except ValueError:
            say(f"unreadable hours {row.open_server!r}-{row.close_server!r}")
            continue
        # A bar exists if the session is open at any moment inside it.
        for minutes, f_col, l_col, n_col in ((15, "first_m15_bar", "last_m15_bar", "expected_m15_bars"),
                                             (240, "first_h4_bar", "last_h4_bar", "expected_h4_bars")):
            first, last = floor_to(o, minutes), floor_to(cl - timedelta(minutes=1), minutes)
            n = int((last - first) / timedelta(minutes=minutes)) + 1
            if (row[f_col], row[l_col], row[n_col]) != (f"{first:%H:%M}", f"{last:%H:%M}", str(n)):
                say(f"{f_col}/{l_col}/{n_col} {row[f_col]}/{row[l_col]}/{row[n_col]}, hours give "
                    f"{first:%H:%M}/{last:%H:%M}/{n}")
    counts = ", ".join(f"{n:,} {s}" for s, n in c.status.value_counts().items())
    (r.fail if problems else r.info)(f"XAUUSD calendar: {len(c):,} days ({counts}), {len(problems)} problems")
    r.list_rows("XAUUSD calendar problem", problems)


def check_yahoo_calendar(r, name, c):
    problems = []
    d = check_days(problems, name, c, "ny_date")
    for i, row in c.iterrows():
        if pd.isna(d[i]):
            continue
        day = d[i]
        say = lambda msg: problems.append(f"{name} {row.ny_date} ({row.status}): {msg}")
        if row.ny_utc_offset != f"UTC{ny_offset_hours(day)}":
            say(f"offset {row.ny_utc_offset}, New York is UTC{ny_offset_hours(day)}")
        if (day.dayofweek >= 5) != (row.status == "WEEKEND"):
            say("WEEKEND must be exactly Saturday and Sunday")
        want_bar = "0" if row.status in CLOSED else "1"
        if row.expected_daily_bar != want_bar:
            say(f"expected_daily_bar {row.expected_daily_bar}, status gives {want_bar}")
        if row.status in CLOSED and (row.open_ny or row.close_ny):
            say("closed day with hours")
    counts = ", ".join(f"{n:,} {s}" for s, n in c.status.value_counts().items())
    (r.fail if problems else r.info)(f"{name} calendar: {len(c):,} days ({counts}), {len(problems)} problems")
    r.list_rows(f"{name} calendar problem", problems)


# ------------------------------------------------------------------ rule 4

def check_gold_review(r, c, review):
    cal = c.set_index("server_date")
    bad = []
    for n in review.itertuples():
        where = f"{short(n.notice_url)} [{n.covers_date or 'general'}]"
        if n.kind == "general":
            if n.entry != f"HOURS_{GOLD_NORMAL[0]}-{GOLD_NORMAL[1]}":
                bad.append(f"{where}: says {n.notice_text!r}, OPEN rows use {GOLD_NORMAL[0]}-{GOLD_NORMAL[1]}")
        elif n.kind == "terminal":
            want = f"GMT+{ny_offset_hours(pd.Timestamp(n.covers_date)) + 7}"
            if n.entry.removeprefix("SERVER_") != want:
                bad.append(f"{where}: terminal reads {n.entry}, New York + 7 gives {want}")
        elif n.kind == "dst":
            zone = n.entry.removeprefix("SERVER_")
            wrong = c[(c.offset_source == n.notice_url) & (c.server_utc_offset != zone)]
            bad += [f"{where}: notice says {zone}, calendar {x.server_date} has {x.server_utc_offset}"
                    for x in wrong.itertuples()]
        elif n.covers_date not in cal.index:
            bad.append(f"{where}: date is not in the calendar")
        else:
            row = cal.loc[n.covers_date]
            m = re.fullmatch(r"CLOSE_AT_(\d{2}:\d{2})", n.entry)
            if n.entry in ("NORMAL", "NOT_LISTED"):
                want = ("OPEN", GOLD_NORMAL[1])
            elif n.entry == "CLOSED":
                want = ("WEEKEND" if row.status == "WEEKEND" else "CLOSED_HOLIDAY", "")
            elif m:
                want = ("EARLY_CLOSE", m.group(1))
            else:
                bad.append(f"{where}: entry {n.entry!r} is not a known form")
                continue
            if (row.status, row.close_server) != want:
                bad.append(f"{where}: notice says {n.notice_text!r}, calendar says {row.status} "
                           f"{row.close_server or '-'}")
            if n.notice_timezone != row.server_utc_offset:
                bad.append(f"{where}: notice times are {n.notice_timezone}, calendar offset is "
                           f"{row.server_utc_offset}")
    (r.fail if bad else r.info)(f"Gold sources: {review.notice_url.nunique()} reviewed, {len(review)} "
                                f"entries, {len(bad)} contradict the calendar")
    r.list_rows("gold source contradicts calendar", bad)

    cited = set()
    for col in ("event_source", "hours_source", "offset_source"):
        cited |= set(c[c[col] != ""][col])
    unreviewed = sorted(cited - set(review.notice_url))
    holidays = c[c.status.isin(["EARLY_CLOSE", "CLOSED_HOLIDAY"])]
    no_entry = holidays[~holidays.server_date.isin(set(review.covers_date))]
    if unreviewed or len(no_entry):
        r.warn(f"Gold: {len(unreviewed)} cited source(s) not reviewed, {len(no_entry)} holiday(s) "
               f"with no reviewed entry")
    r.list_rows("gold source not reviewed", unreviewed)
    r.list_rows("gold holiday with no reviewed entry", [f"{x.server_date} {x.event}" for x in no_entry.itertuples()])


def yahoo_entry_problems(n, row):
    if n.column == "bond":
        want = {"BOND_CLOSED": "CLOSED", "BOND_NOT_LISTED": "OPEN"}.get(n.entry, n.entry.removeprefix("BOND_"))
        return [] if row.bond_market_status == want else [f"bond market {row.bond_market_status or '-'}, source gives {want}"]
    e = n.entry
    if e in YAHOO_STATUS:
        want = YAHOO_STATUS[e]
    elif e.startswith("EARLY_CLOSE_"):
        want = EARLY_CLOSE_STATUSES
    elif e.startswith("MODIFIED_"):
        want = {"MODIFIED_HOURS"}
    else:
        return [f"entry {e!r} is not a known form"]
    bad = [] if row.status in want else [f"status {row.status}, source gives {' or '.join(sorted(want))}"]
    if e.startswith("EARLY_CLOSE_") and row.close_ny and row.close_ny[11:] != e[-5:]:
        bad.append(f"close {row.close_ny[11:]}, source gives {e[-5:]}")
    if e.startswith("MODIFIED_"):
        start, end = e.removeprefix("MODIFIED_").split("-")
        if (row.open_ny[11:], row.close_ny[11:]) != (start, end):
            bad.append(f"hours {row.open_ny[11:]}-{row.close_ny[11:]}, source gives {start}-{end}")
    return bad


def general_hours_problems(name, entry, c):
    """A general hours page must agree with every OPEN row."""
    bad = []
    for x in c[c.status == "OPEN"].itertuples():
        if entry == "HOURS_09:30-16:00":
            want = ("09:30", "16:00")
        elif entry == "HOURS_20:00-17:00_SUN_18:00":
            want = ("18:00" if pd.Timestamp(x.open_ny).dayofweek == 6 else "20:00", "17:00")
        else:
            return [f"{name}: general entry {entry!r} is not a known form"]
        if (x.open_ny[11:], x.close_ny[11:]) != want:
            bad.append(f"{name} {x.ny_date}: OPEN {x.open_ny[11:]}-{x.close_ny[11:]}, page gives {want[0]}-{want[1]}")
    return bad


def check_yahoo_review(r, cals, review):
    bad = []
    for n in review.itertuples():
        c = cals[n.calendar]
        if n.column == "general":
            bad += general_hours_problems(n.calendar, n.entry, c)
            continue
        row = c[c.ny_date == n.covers_date]
        if row.empty:
            bad.append(f"{n.calendar} {short(n.source_url)} [{n.covers_date}]: date not in the calendar")
            continue
        bad += [f"{n.calendar} {short(n.source_url)} [{n.covers_date}]: {b} (source: {n.source_text!r})"
                for b in yahoo_entry_problems(n, row.iloc[0])]
    (r.fail if bad else r.info)(f"Cross-market sources: {review.source_url.nunique()} reviewed, {len(review)} "
                                f"entries, {len(bad)} contradict the calendars")
    r.list_rows("cross-market source contradicts calendar", bad)

    reviewed = review.groupby(["calendar", "source_url"]).covers_date.agg(set).to_dict()
    general = set(map(tuple, review[review.column == "general"][["calendar", "source_url"]].values))
    unreviewed, uncovered, unsourced = set(), [], []
    for name in YAHOO:
        c = cals[name]
        for col in ("event_source", "hours_source", "bond_market_source"):
            if col not in c:
                continue
            for x in c[c[col].str.startswith("http")].itertuples():
                key = (name, getattr(x, col))
                if key not in reviewed:
                    unreviewed.add(key)
                elif key not in general and x.ny_date not in reviewed[key]:
                    uncovered.append(f"{name} {x.ny_date} {x.status}: cites {short(key[1])}, which does not cover it")
        holidays = c[~c.status.isin(["OPEN", "WEEKEND"]) | (c.event != "")]
        for x in holidays.itertuples():
            if not x.event_source and not getattr(x, "bond_market_source", ""):
                unsourced.append(f"{name} {x.ny_date} {x.status} {x.event}; note: {x.notes or '-'}")
    if unreviewed or uncovered or unsourced:
        r.warn(f"Cross-market: {len(unreviewed)} cited source(s) not reviewed, {len(uncovered)} row(s) citing a "
               f"source that does not cover their date, {len(unsourced)} holiday row(s) with no source")
    r.list_rows("cross-market source not reviewed", [f"{n} {u}" for n, u in sorted(unreviewed)])
    r.list_rows("cross-market row citing a source that does not cover it", uncovered)
    r.list_rows("cross-market holiday row with no source", unsourced)


def run(raw):
    r = Result("V4b", "Official calendars", "Validation",
               "Each calendar has one row per day on the right clock, every row is consistent, "
               "every cited source is reviewed and agrees")
    cals = load_calendars()
    check_gold_calendar(r, cals["XAUUSD"])
    for name in YAHOO:
        check_yahoo_calendar(r, name, cals[name])
    check_gold_review(r, cals["XAUUSD"], load_notice_review())
    check_yahoo_review(r, cals, load_notice_review_yahoo())
    return r


if __name__ == "__main__":
    standalone(run)
