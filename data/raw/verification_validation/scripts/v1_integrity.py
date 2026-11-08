"""
V1. Integrity (Verification)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v1_integrity.py

Question: are any rows repeated, out of order or empty?

Rules, fixed before the check runs:
    1. No two rows share a timestamp.
    2. Every timestamp is later than the one before it.
    3. No empty cells. An empty cell in a column the model uses (time, open,
       high, low, close, tickvol) is a FAIL; in any other column (spread,
       Adj Close, Volume) it is a WARN.
Rows with an unreadable timestamp are V0's job and are left out of rules 1
and 2; their number is shown so the totals add up.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

import pandas as pd

from data.raw.verification_validation.common import (
    FRAMES, OHLC_COLS, TIME_COL, Result, fmt_time, parse_times, standalone,
)

USED_COLS = ("tickvol",)          # used by the model besides time and prices


def run(raw):
    r = Result("V1", "Integrity", "Verification",
               "No repeated timestamps, every timestamp later than the one before, no empty cells")

    for name in FRAMES:
        df = raw.frames[name]
        all_t = parse_times(raw, name)
        t = all_t.dropna()
        unreadable = len(all_t) - len(t)

        shared = t[t.duplicated(keep=False)]
        backwards = t[t.diff() < pd.Timedelta(0)]
        empty = df.isna().sum()
        used = [TIME_COL[name], *OHLC_COLS[name], *(c for c in USED_COLS if c in df)]
        empty_used = {c: int(empty[c]) for c in used if empty[c]}
        empty_other = {c: int(n) for c, n in empty.items() if n and c not in used}

        rows = f"{len(df):,} rows" + (f" ({unreadable:,} unreadable, see V0)" if unreadable else "")
        line = (f"{name}: {rows}, {len(shared):,} rows share a timestamp, "
                f"{len(backwards):,} out of order, {int(empty.sum()):,} empty cells")
        if len(shared) or len(backwards) or empty_used:
            r.fail(line)
        elif empty_other:
            r.warn(line)
        else:
            r.info(line)

        r.list_rows(f"{name} repeated timestamp", sorted({fmt_time(name, x) for x in shared}))
        r.list_rows(f"{name} out of order at", [fmt_time(name, x) for x in backwards])
        for c, n in {**empty_used, **empty_other}.items():
            csv_lines = df.index[df[c].isna()] + 2     # +2: header line, 1-based
            r.list_rows(f"{name} empty '{c}' ({n:,}) at CSV line", csv_lines)
    return r


if __name__ == "__main__":
    standalone(run)
