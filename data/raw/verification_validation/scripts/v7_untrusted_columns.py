"""
V7. Columns you cannot trust (Verification)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v7_untrusted_columns.py

Question: does any gold column hold values that mean nothing, or whose
meaning changes over the window? (Gold bars after 30 Sep 2026 are left out.)

Rules, fixed before the check runs (gold M15 and H4):
    1. Spread: a real spread is never 0, so a 0 means it was not recorded.
       Zeros are counted per quarter, and the last zero is named (WARN).
    2. Tick volume: a candle only exists if the price changed, so a tick
       volume of 0 is impossible (FAIL). Tick volume is a model input.
    3. Tick volume level: the median tick volume of each quarter does not
       change by more than x2 from one quarter to the next (WARN if it does:
       the broker may have changed the feed behind its history).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

import pandas as pd

from data.raw.verification_validation.common import (
    MT5_FRAMES, WINDOW_END, Result, parse_numbers, parse_times, standalone,
)

TICK_JUMP = 2.0


def run(raw):
    r = Result("V7", "Columns you cannot trust", "Verification",
               "Gold spread never 0; gold tick volume never 0 and steady from quarter to quarter")
    for name in MT5_FRAMES:
        nums = parse_numbers(raw, name, ("spread", "tickvol"))
        df = pd.DataFrame({"time": parse_times(raw, name), **nums}).dropna(subset=["time"])
        df = df[df.time.dt.normalize() <= WINDOW_END]
        q = df.time.dt.to_period("Q").astype(str)

        # Rule 1.
        zero = df.spread == 0
        if zero.any():
            r.warn(f"{name} spread: 0 on {int(zero.sum()):,} of {len(df):,} bars ({zero.mean():.1%}); "
                   f"last zero {df.time[zero].max():%Y-%m-%d %H:%M}. The column is not usable")
        else:
            r.info(f"{name} spread: never 0")
        by_q = df.groupby(q).spread.agg(bars="size", zeros=lambda s: int((s == 0).sum()))
        r.list_rows(f"{name} spread by quarter", [f"{k}: 0 on {x.zeros:,} of {x.bars:,} bars "
                                                  f"({x.zeros / x.bars:.1%})" for k, x in by_q.iterrows()])

        # Rule 2.
        zero_ticks = df.time[df.tickvol == 0]
        (r.fail if len(zero_ticks) else r.info)(f"{name} tick volume: 0 on {len(zero_ticks):,} bars")
        r.list_rows(f"{name} tick volume 0", [f"{t:%Y-%m-%d %H:%M}" for t in zero_ticks])

        # Rule 3.
        med = df.groupby(q).tickvol.median()
        ratio = med / med.shift()
        jumps = ratio[(ratio > TICK_JUMP) | (ratio < 1 / TICK_JUMP)]
        (r.warn if len(jumps) else r.info)(
            f"{name} tick volume: quarterly median changes by more than x{TICK_JUMP:.0f} "
            f"{len(jumps)} time(s) (largest x{ratio.max():.2f} up, x{ratio.min():.2f} down)")
        r.list_rows(f"{name} tick volume median by quarter", [
            f"{k}: {v:,.0f}" + ("" if pd.isna(ratio[k]) else f" (x{ratio[k]:.2f})") for k, v in med.items()])
    return r


if __name__ == "__main__":
    standalone(run)
