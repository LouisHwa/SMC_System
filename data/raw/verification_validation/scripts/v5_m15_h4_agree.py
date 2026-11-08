"""
V5. M15 and H4 agree (Verification)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v5_m15_h4_agree.py

Question: do the two gold files come from the same price feed?

An H4 bar covers 4 hours of server time, labelled by its open time (00:00,
04:00, ... 20:00). Gold is shut from 00:00 to 01:00, so on a normal day the
00:00 bar holds 12 M15 bars and the others 16 each (92 a day).

Rules, fixed before the check runs:
    1. Each H4 bar is rebuilt from the M15 bars in its 4-hour slot (open =
       first open, high = highest high, low = lowest low, close = last close,
       tick volume = sum) and must equal the real H4 bar on all five values.
       A difference is a FAIL.
    2. Every H4 bar has M15 bars behind it, and every slot with M15 bars has
       an H4 bar. A gap inside the window is a FAIL; an H4 bar after the
       window (where the M15 file has ended) is a WARN, V3 trims it.
    3. The number of M15 bars in each slot matches the calendar. Every slot
       that differs is listed with the difference (WARN); these are V4a's
       findings seen from the H4 side.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

import pandas as pd

from data.raw.verification_validation.common import WINDOW_END, Result, load_calendars, standalone
from data.raw.verification_validation.scripts.v4_missing_candles import gold_frame, scheduled_slots

FIELDS = ("open", "high", "low", "close", "tickvol")
SLOT = pd.Timedelta(hours=4)


def run(raw):
    r = Result("V5", "M15 and H4 agree", "Verification",
               "Every H4 bar equals its rebuild from the M15 bars in its slot; no bar without a "
               "partner; M15 bars per slot match the calendar")
    cal = load_calendars()["XAUUSD"]
    m15, h4 = gold_frame(raw, "M15"), gold_frame(raw, "H4")
    m15["slot"] = m15.time.dt.floor("4h")

    # Rule 1.
    rebuilt = m15.groupby("slot").agg(
        open=("open", "first"), high=("high", "max"), low=("low", "min"),
        close=("close", "last"), tickvol=("tickvol", "sum"), m15_bars=("time", "size"))
    real = h4.set_index("time")
    both = real.index.intersection(rebuilt.index)
    mismatches, bad_bars = [], set()
    for f in FIELDS:
        diff = (real.loc[both, f] - rebuilt.loc[both, f]).abs()
        for t in diff[diff > 1e-6].index:
            bad_bars.add(t)
            mismatches.append(f"{t:%Y-%m-%d %H:%M} {f}: H4 {real.at[t, f]}, rebuilt {rebuilt.at[t, f]}")
    (r.fail if mismatches else r.info)(
        f"{len(real):,} H4 bars, {len(both):,} with M15 bars behind them: "
        f"{len(both) - len(bad_bars):,} match on all five values, {len(bad_bars):,} do not")
    r.list_rows("H4 differs from its M15 rebuild", mismatches)

    # Rule 2.
    h4_only = real.index.difference(rebuilt.index)
    m15_only = rebuilt.index.difference(real.index)
    inside = [t for t in h4_only if t.normalize() <= WINDOW_END]
    after = [t for t in h4_only if t.normalize() > WINDOW_END]
    if inside or len(m15_only):
        r.fail(f"{len(inside)} H4 bar(s) inside the window with no M15 bars, "
               f"{len(m15_only)} slot(s) with M15 bars but no H4 bar")
    if after:
        r.warn(f"{len(after)} H4 bar(s) after the window with no M15 bars (V3 trims them)")
    r.list_rows("H4 bar with no M15 bars", [f"{t:%Y-%m-%d %H:%M}" for t in h4_only])
    r.list_rows("M15 slot with no H4 bar", [f"{t:%Y-%m-%d %H:%M}" for t in m15_only])

    # Rule 3.
    scheduled = pd.Series(1, index=scheduled_slots(cal, "M15")[0])
    sched = scheduled.groupby(scheduled.index.floor("4h")).size()
    slots = sched.index.union(rebuilt.index)
    sched, have = sched.reindex(slots, fill_value=0), rebuilt.m15_bars.reindex(slots, fill_value=0)
    off = slots[sched != have]
    rows = []
    for s in off:
        got = set(m15.time[(m15.time >= s) & (m15.time < s + SLOT)])
        exp = set(scheduled.index[(scheduled.index >= s) & (scheduled.index < s + SLOT)])
        what = [f"missing {', '.join(f'{t:%H:%M}' for t in sorted(exp - got))}"] if exp - got else []
        what += [f"outside the scheduled hours {', '.join(f'{t:%H:%M}' for t in sorted(got - exp))}"] if got - exp else []
        rows.append(f"{s:%Y-%m-%d %H:%M}: scheduled {int(sched[s])}, present {int(have[s])}, "
                    f"difference {int(have[s] - sched[s]):+d}; {'; '.join(what)}; "
                    f"H4 {'equals' if s in both and s not in bad_bars else 'does not equal'} its rebuild")
    if len(off):
        r.warn(f"{len(off)} slot(s) where the number of M15 bars differs from the calendar (see V4a)")
    else:
        r.info("Every slot holds the number of M15 bars the calendar schedules")
    r.list_rows("slot with an unscheduled M15 count", rows)
    return r


if __name__ == "__main__":
    standalone(run)
