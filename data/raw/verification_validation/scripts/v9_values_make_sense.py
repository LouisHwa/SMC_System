"""
V9. Values make sense (Validation)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v9_values_make_sense.py

Question: do the values sit at believable levels, in the right units? This
catches errors where every row looks normal but all of them are wrong, for
example TNX stored as 42.5 instead of 4.25, or gold stored in cents.

Rules, fixed before the check runs:
    1. Every open, high, low and close in every file sits inside broad bounds
       that only a unit or scale error could break: gold 1,000-10,000 USD,
       DXY 70-130, S&P 500 1,000-15,000, TNX 0-10 (percent). FAIL if not.
    2. Every gold price has at most 2 decimals (XAUUSD is quoted to 0.01 USD).
       FAIL if not. Yahoo prices are stored as binary floating-point numbers,
       so they are not counted; V9b checks them against a second source.
    3. The broker's symbol settings (symbol_info.json) agree with
       layer1/scripts/params.py: 2 decimals, point and tick size 0.01 USD. FAIL if not.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from data.raw.verification_validation.common import (
    FRAMES, MT5_FRAMES, OHLC_COLS, Result, fmt_time, parse_numbers, parse_times, standalone,
)
from layer1.scripts.params import POINT

BOUNDS = {"M15": (1000, 10000), "H4": (1000, 10000), "DXY": (70, 130),
          "SPX": (1000, 15000), "TNX": (0, 10)}
TWO_DP = re.compile(r"-?\d+(\.\d{1,2})?")


def run(raw):
    r = Result("V9", "Values make sense", "Validation",
               "Every price inside broad bounds; gold prices to 2 decimals; symbol settings match params.py")

    # Rule 1.
    for name in FRAMES:
        lo, hi = BOUNDS[name]
        t = parse_times(raw, name)
        p = parse_numbers(raw, name, OHLC_COLS[name])
        out = [f"{fmt_time(name, t[i])} {col} {s[i]}" for col, s in p.items() for i in s[(s < lo) | (s > hi)].index]
        low, high = p[OHLC_COLS[name][2]], p[OHLC_COLS[name][1]]
        (r.fail if out else r.info)(
            f"{name}: lowest {low.min():,.3f} on {fmt_time(name, t[low.idxmin()])}, highest "
            f"{high.max():,.3f} on {fmt_time(name, t[high.idxmax()])}; bounds {lo:,}-{hi:,}; {len(out)} outside")
        r.list_rows(f"{name} value outside bounds", out)

    # Rule 2.
    for name in MT5_FRAMES:
        df = raw.frames[name]
        wrong = [f"{df.at[i, 'time']} {col} {v}" for col in OHLC_COLS[name]
                 for i, v in df[col].dropna().items() if not TWO_DP.fullmatch(v)]
        (r.fail if wrong else r.info)(f"{name}: {len(wrong)} price(s) with more than 2 decimals")
        r.list_rows(f"{name} price with more than 2 decimals", wrong)

    # Rule 3.
    info = raw.symbol_info
    checks = [("digits", info.get("digits"), 2), ("point", info.get("point"), POINT),
              ("trade_tick_size", info.get("trade_tick_size"), POINT)]
    wrong = [f"{k} {got}, params.py implies {want}" for k, got, want in checks
             if got is None or abs(float(got) - want) > 1e-12]
    (r.fail if wrong else r.info)("symbol_info: " + ", ".join(f"{k} {got}" for k, got, _ in checks)
                                  + f"; params.py POINT = {POINT}" + ("" if wrong else ": agree"))
    r.list_rows("symbol setting disagrees with params.py", wrong)
    return r


if __name__ == "__main__":
    standalone(run)
