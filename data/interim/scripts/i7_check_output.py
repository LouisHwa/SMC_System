"""
I7. Check the interim output

Run on its own, from the repo root with .venv active (runs I1 to I6 first):
    python data/interim/scripts/i7_check_output.py

The checks that must still hold on the cleaned files, re-run on exactly the
tables run_all.py writes:
    V1  every file: no repeated or unordered times, no empty cells. The only
        empty cells allowed are a cross-market series' columns on gold candles
        before its first value is known (1 Jul 2022, warm-up quarter).
    V2  every candle valid: low <= open, close <= high, every price above 0.
        Flat candles are counted; only the 7 kept TNX days are expected.
    V5  every H4 slot holds the number of M15 candles the calendar
        schedules; only the slot of the gap left by D1 is expected to be
        short. (H4 equals M15 by construction: I4 rebuilds it from M15.)
    No look-ahead: on every gold candle, every attached value's
        available_from is at or before the candle's open time.
Anything else is a PROBLEM, and run_all.py exits with code 1.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import pandas as pd

from data.interim.scripts import (
    i1_one_clock, i2_trim_window, i3_clean_m15, i4_rebuild_h4, i5_clean_cross_market, i6_join_cross_market,
)
from data.interim.scripts.common import (
    FRAMES, MT5_FRAMES, MT5_TIME_FORMAT, OHLC_COLS, YAHOO_FRAMES, Step, load_calendars, server_times,
    standalone,
)
from data.raw.verification_validation.scripts.v4_missing_candles import scheduled_slots

FLAT_EXPECTED = {"TNX": 7}

FROM_VV = [
    "Plan, I7: re-run V1, V2 and V5 on the cleaned files, and check that no value is used before it is known.",
]


def check_v1(s, data):
    for name in FRAMES:
        df = data[name]
        t = server_times(df, name)
        repeated, unordered = int(t.duplicated().sum()), int((t.diff().dt.total_seconds() <= 0).sum())
        joined = [f"{x.lower()}_{c}" for x in YAHOO_FRAMES for c in ("date", "close")] if name in MT5_FRAMES else []
        own = [c for c in df.columns if c not in joined]
        empty = int((df[own] == "").sum().sum())
        line = f"V1 {name}: {len(df):,} rows, {repeated} repeated, {unordered} unordered, {empty} empty cells"
        (s.problem if repeated or unordered or empty else s.info)(line)
        for x in YAHOO_FRAMES if name in MT5_FRAMES else ():
            miss = df[f"{x.lower()}_close"] == ""
            first = pd.to_datetime(data[x]["available_from"], format=MT5_TIME_FORMAT).min()
            late = miss & (t >= first)
            line = (f"V1 {name}: {x} columns empty on {int(miss.sum())} candles, all before its first value "
                    f"is known ({first})" if not late.any() else
                    f"V1 {name}: {x} columns empty on {int(late.sum())} candles after its first value is known")
            (s.problem if late.any() else s.info)(line)
            if miss.any():
                s.list_rows(f"{name} candles with no {x} value yet",
                            [f"{t[miss].min():%Y-%m-%d %H:%M} to {t[miss].max():%Y-%m-%d %H:%M} "
                             f"({int(miss.sum())} candles)"])


def check_v2(s, data):
    for name in FRAMES:
        df = data[name]
        o, h, l, c = (df[col].astype(float) for col in OHLC_COLS[name])
        bad = (l > o) | (l > c) | (o > h) | (c > h) | (l <= 0)
        flat = h == l
        line = f"V2 {name}: {len(df):,} candles, {int(bad.sum())} impossible, {int(flat.sum())} flat"
        (s.problem if bad.any() or int(flat.sum()) != FLAT_EXPECTED.get(name, 0) else s.info)(line)
        s.list_rows(f"{name} impossible candle", [",".join(df.loc[i].tolist()) for i in df.index[bad]])


def check_v5(s, data):
    t = server_times(data["M15"], "M15")
    scheduled = scheduled_slots(load_calendars()["XAUUSD"], "M15")[0]
    gap_slots = set(scheduled.difference(t).floor("4h"))
    sched = pd.Series(1, index=scheduled).groupby(scheduled.floor("4h")).size()
    have = t.groupby(t.dt.floor("4h")).size()
    slots = sched.index.union(have.index)
    sched, have = sched.reindex(slots, fill_value=0), have.reindex(slots, fill_value=0)
    off = slots[sched != have]
    unexpected = [x for x in off if x not in gap_slots]
    (s.problem if unexpected else s.info)(
        f"V5: {len(off)} slot(s) whose M15 count differs from the calendar, "
        f"{len(off) - len(unexpected)} of them the gap left by D1")
    s.list_rows("slot with an unscheduled M15 count",
                [f"{x:%Y-%m-%d %H:%M}: scheduled {int(sched[x])}, present {int(have[x])}"
                 f"{' (gap left by D1)' if x in gap_slots else ''}" for x in off])


def check_look_ahead(s, data):
    for gold_name in MT5_FRAMES:
        df = data[gold_name]
        t = server_times(df, gold_name)
        for x in YAHOO_FRAMES:
            known = pd.to_datetime(data[x].set_index("Date")["available_from"], format=MT5_TIME_FORMAT)
            used = df[f"{x.lower()}_date"]
            frm = used[used != ""].map(known)
            early = frm > t[frm.index]
            (s.problem if early.any() else s.info)(
                f"No look-ahead {gold_name} {x}: {len(frm):,} attached values, {int(early.sum())} used before "
                f"their available_from")
            s.list_rows(f"{gold_name} {x} value used early",
                        [f"{t[i]:%Y-%m-%d %H:%M}: {used[i]} known from {frm[i]}" for i in frm.index[early]])


def run(data):
    s = Step("I7", "Check the interim output", FROM_VV,
             "Re-run V1, V2 and V5 on the cleaned files, and check no value is used before it is known")
    check_v1(s, data)
    check_v2(s, data)
    check_v5(s, data)
    check_look_ahead(s, data)
    s.info(f"{s.problems} problem(s)")
    return data, s


if __name__ == "__main__":
    standalone(run, earlier=[i1_one_clock.run, i2_trim_window.run, i3_clean_m15.run, i4_rebuild_h4.run,
                             i5_clean_cross_market.run, i6_join_cross_market.run])
