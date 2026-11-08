"""
I4. Rebuild H4 from the cleaned M15

Run on its own, from the repo root with .venv active (runs I1 to I3 first):
    python data/interim/scripts/i4_rebuild_h4.py

Every H4 candle is rebuilt from the cleaned M15 candles in its 4-hour slot of
server time, with the V5 rule: open = first open, high = highest high,
low = lowest low, close = last close, tick volume = sum. H4 then always
agrees with M15 (point 3), and has no spread column, as the cleaned M15 has
none (point 5).

Prices are taken as text from the M15 candle that holds them, so a rebuilt
value is written exactly as the broker stored it. Every H4 candle that
differs from the broker's own H4 is listed with both versions.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import pandas as pd

from data.interim.scripts import i1_one_clock, i2_trim_window, i3_clean_m15
from data.interim.scripts.common import MT5_TIME_FORMAT, Step, server_times, standalone

FIELDS = ("open", "high", "low", "close", "tickvol")

FROM_VV = [
    "V5 / point 3: 6 H4 slots hold more or fewer M15 candles than the calendar: 5 hold the candles "
    "outside trading hours that I3 drops, 1 lacks the missing candle. All 6 equal their rebuild.",
    "V7 / point 5: the H4 spread is 0 on 43.1% of candles.",
]


def rebuild(m15):
    """H4 candles as text, one per 4-hour slot of the M15 candles given."""
    t = server_times(m15, "M15")
    m = m15.assign(slot=t.dt.floor("4h"), hi=m15["high"].astype(float), lo=m15["low"].astype(float),
                   tv=m15["tickvol"].astype(int))
    g = m.groupby("slot", sort=True)
    h4 = pd.DataFrame({
        "open": g["open"].first(),
        "high": m.loc[g["hi"].idxmax(), ["slot", "high"]].set_index("slot")["high"],
        "low": m.loc[g["lo"].idxmin(), ["slot", "low"]].set_index("slot")["low"],
        "close": g["close"].last(),
        "tickvol": g["tv"].sum().astype(str),
    })
    h4.insert(0, "time", h4.index.strftime(MT5_TIME_FORMAT))
    return h4.reset_index(drop=True)


def run(data):
    s = Step("I4", "Rebuild H4 from the cleaned M15", FROM_VV,
             "Rebuild every H4 candle from the cleaned M15 (V5 rule); H4 has no spread column")
    out = dict(data)
    new = rebuild(data["M15"])
    old = data["H4"].set_index("time")
    s.info(f"H4: {len(old):,} broker candles, {len(new):,} rebuilt from the cleaned M15")

    only_old = old.index.difference(new["time"])
    only_new = pd.Index(new["time"]).difference(old.index)
    s.info(f"H4: {len(only_old)} broker candle(s) with no rebuild, {len(only_new)} rebuilt candle(s) "
           f"with no broker candle")
    s.list_rows("H4 broker candle with no rebuild", list(only_old))
    s.list_rows("H4 rebuilt candle with no broker candle", list(only_new))

    changed = []
    for row in new[new["time"].isin(old.index)].itertuples(index=False):
        before = old.loc[row.time]
        diffs = [f"{f} {before[f]} -> {getattr(row, f)}" for f in FIELDS
                 if float(before[f]) != float(getattr(row, f))]
        if diffs:
            changed.append(f"{row.time}: {'; '.join(diffs)}")
    s.info(f"H4: {len(changed)} candle(s) differ from the broker's H4 (they held candles I3 dropped), "
           f"{len(new) - len(changed) - len(only_new):,} equal it")
    s.list_rows("H4 candle changed by the rebuild", changed)
    s.info("H4: spread column dropped (point 5)")
    out["H4"] = new
    return out, s


if __name__ == "__main__":
    standalone(run, earlier=[i1_one_clock.run, i2_trim_window.run, i3_clean_m15.run])
