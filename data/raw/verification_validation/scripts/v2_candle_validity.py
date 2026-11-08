"""
V2. Candle validity (Verification)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v2_candle_validity.py

Reference: data/raw/raw_data_verification_steps.md, section V2.

Question: is every candle possible?

Rules, fixed before the check runs, applied to the gold M15 and H4 files and
to the Open, High, Low and Close columns of the three cross-market files:
    - low <= open <= high
    - low <= close <= high
    - every price is above 0
    - flat candles (high = low) are possible but unusual: counted, not failed

FAIL if any candle breaks a rule, or a price is empty or not a number (it
cannot be checked). WARN if there are flat candles.

V2 looks inside one candle only. A candle's open does not have to equal the
previous close (gaps after the daily break, weekends and holidays are real).
Jumps between candles are V10's job.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from data.raw.verification_validation.common import (
    FRAMES, OHLC_COLS, Result, fmt_time, parse_numbers, parse_times, standalone,
)


def run(raw):
    r = Result("V2", "Candle validity", "Verification",
               "low <= open <= high, low <= close <= high, every price above 0; "
               "flat candles (high = low) counted")

    for name in FRAMES:
        o_c, h_c, l_c, c_c = OHLC_COLS[name]
        p = parse_numbers(raw, name, OHLC_COLS[name])
        o, h, l, c = p[o_c], p[h_c], p[l_c], p[c_c]
        t = parse_times(raw, name)

        unchecked = o.isna() | h.isna() | l.isna() | c.isna()
        rules = {
            "open outside low..high": (o < l) | (o > h),
            "close outside low..high": (c < l) | (c > h),
            "price not above 0": (o <= 0) | (h <= 0) | (l <= 0) | (c <= 0),
        }
        impossible = rules["open outside low..high"] | rules["close outside low..high"] \
            | rules["price not above 0"]
        flat = (h == l) & ~impossible

        line = (f"{name}: {len(o):,} candles, {int(impossible.sum()):,} impossible, "
                f"{int(flat.sum()):,} flat, {int(unchecked.sum()):,} not checkable")
        if impossible.any() or unchecked.any():
            r.fail(line)
        elif flat.any():
            r.warn(line)
        else:
            r.info(line)

        for rule, mask in rules.items():
            r.list_rows(f"{name} {rule}",
                        [f"{fmt_time(name, t[i])} O={o[i]} H={h[i]} L={l[i]} C={c[i]}"
                         for i in mask[mask].index])
        r.list_rows(f"{name} not checkable (price empty or not a number) at",
                    [fmt_time(name, t[i]) for i in unchecked[unchecked].index])
        r.list_rows(f"{name} flat candle",
                    [f"{fmt_time(name, t[i])} price {h[i]}" for i in flat[flat].index])
    return r


if __name__ == "__main__":
    standalone(run)
