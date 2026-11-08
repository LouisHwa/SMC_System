"""
I5. Clean the cross-market data

Run on its own, from the repo root with .venv active (runs I1 to I4 first):
    python data/interim/scripts/i5_clean_cross_market.py

    D4, stale DXY close: the DXY row of 5 Mar 2025 is dropped. Its close
        (105.74) repeats 4 March's, while FRED gives about 104.50 (V9b,
        point 11). With no row, the I6 join carries the previous close
        forward until the next real close is known, as for the 31 missing
        DXY rows (D5). The row must still repeat the close before it, or the
        run stops.
    Flat TNX days: the 7 are kept unchanged (point 1); they are listed.
    The other TNX and DXY differences from FRED are timing differences, not
        wrong values, so nothing else is changed (point 11).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from data.interim.scripts import i1_one_clock, i2_trim_window, i3_clean_m15, i4_rebuild_h4
from data.interim.scripts.common import Step, standalone

# Closes confirmed stale by V9b (equal to the day before, and FRED disagrees).
STALE = {"DXY": ["2025-03-05"]}

FROM_VV = [
    "V9b / point 11: DXY's close of 5 Mar 2025 is a confirmed stale value; TNX differs from FRED on 1 date "
    "and DXY on 4 others, all timing differences.",
    "V2 / point 1: TNX has 7 flat days, the bond-market holidays when Cboe was open.",
]


def run(data):
    s = Step("I5", "Clean the cross-market data", FROM_VV,
             "Drop the stale DXY row of 5 Mar 2025 (D4); keep the flat TNX days")
    out = dict(data)
    for name, dates in STALE.items():
        df = data[name]
        drop = df["Date"].isin(dates)
        for i in df.index[drop]:
            if i == 0 or df.at[i, "Close"] != df.at[i - 1, "Close"]:
                raise ValueError(f"{name} {df.at[i, 'Date']}: close does not repeat the day before")
        s.info(f"{name}: {len(df):,} rows, {int(drop.sum())} stale row(s) dropped (D4), "
               f"{int((~drop).sum()):,} kept")
        s.list_rows(f"{name} row dropped (stale close, repeats the day before)",
                    [",".join(df.loc[i].tolist()) for i in df.index[drop]])
        out[name] = df[~drop].reset_index(drop=True)

    tnx = data["TNX"]
    flat = tnx["High"] == tnx["Low"]
    s.info(f"TNX: {int(flat.sum())} flat days kept unchanged (point 1)")
    s.list_rows("TNX flat day kept", [",".join(tnx.loc[i].tolist()) for i in tnx.index[flat]])
    return out, s


if __name__ == "__main__":
    standalone(run, earlier=[i1_one_clock.run, i2_trim_window.run, i3_clean_m15.run, i4_rebuild_h4.run])
