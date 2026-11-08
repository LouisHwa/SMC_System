"""
I2. Trim to the window

Run on its own, from the repo root with .venv active (runs I1 first):
    python data/interim/scripts/i2_trim_window.py

Every row outside the window, 1 Jul 2022 to 30 Sep 2026, is dropped:
    Gold M15 and H4: server time from 2022-07-01 00:00 up to, not including,
        2026-10-01 00:00.
    Cross-market data: New York dates 2022-07-01 to 2026-09-30.
V3 found one such row: the H4 candle at 1 Oct 2026 00:00, which V5 found has
no M15 candles behind it (point 2).
Every dropped row is listed in full.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import pandas as pd

from data.interim.scripts import i1_one_clock
from data.interim.scripts.common import (
    FRAMES, MT5_FRAMES, WINDOW_END, WINDOW_START, Step, server_times, standalone,
)

FROM_VV = [
    "V3 / point 2: every file covers the window; one row lies after it, the H4 candle at "
    "1 Oct 2026 00:00 (server).",
    "V5 / point 2: that H4 candle has no M15 candles behind it.",
]


def run(data):
    s = Step("I2", "Trim to the window", FROM_VV,
             f"Drop every row outside {WINDOW_START.date()} to {WINDOW_END.date()}")
    out = dict(data)
    for name in FRAMES:
        df = data[name]
        t = server_times(df, name)
        inside = t < WINDOW_END + pd.Timedelta(days=1) if name in MT5_FRAMES else t <= WINDOW_END
        keep = (t >= WINDOW_START) & inside
        s.info(f"{name}: {len(df):,} rows, {int((~keep).sum())} dropped, {int(keep.sum()):,} kept")
        s.list_rows(f"{name} row dropped (outside the window)",
                    [",".join(df.loc[i].tolist()) for i in df.index[~keep]])
        out[name] = df[keep].reset_index(drop=True)
    return out, s


if __name__ == "__main__":
    standalone(run, earlier=[i1_one_clock.run])
