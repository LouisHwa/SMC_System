"""
V9b. Second source check (Validation)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v9b_second_source.py

Question: does every gold candle and every cross-market value agree with an
independent source at the same moment?

Second sources, downloaded once; this check never fetches.
    Gold: FXTM's XAUUSD M15 candles, a second broker pulled from its own MT5
    demo server by data/raw/scripts/pull_second_broker.py and moved from FXTM's clock
    to Tickmill server time (New York + 7).
    Cross-market data: FRED, pulled by data/raw/scripts/pull_second_source.py (Federal Reserve Bank of St. Louis). FRED has no
    dollar index, so DXY is rebuilt from FRED's six daily exchange rates (the
    Federal Reserve's noon New York rates) with ICE's published formula:
        DXY = 50.14348112 x EURUSD^-0.576 x USDJPY^0.136 x GBPUSD^-0.119
              x USDCAD^0.091 x USDSEK^0.042 x USDCHF^0.036

Gold rules, fixed before the comparison was run:
    G1. Every Tickmill M15 candle is matched with the FXTM candle at the same
        server time. A Tickmill candle with no FXTM candle cannot be checked,
        so it is listed (WARN). FXTM candles at other times are not used:
        missing Tickmill candles are V4a's job.
    G2. Open, high, low and close are each compared; the candle's gap is its
        largest of the four, in percent of the FXTM price.
                agrees      WARN (listed)   FAIL (wrong value)
        gold    <= 0.1%     up to 0.5%      above 0.5%
        Two brokers never quote exactly the same price, so "agrees" allows a
        normal gap between feeds (0.1% = 2 USD at 2,000). A bad price shows
        as a high, low or open far from the other broker's.
    H4 is not compared on its own: V5 shows every H4 candle equals the one
    rebuilt from the M15 candles, so checking M15 checks H4 too.

Cross-market rules, fixed before the comparison was run:
    1. Every shared date is compared: S&P 500 close vs FRED SP500; TNX vs FRED
       DGS10 (10-year Treasury yield, percent); DXY vs the rebuilt index.
       Each gap falls in a band:
                agrees           WARN (listed)      FAIL (wrong value)
       S&P 500  <= 0.02%         up to 1%           above 1%
       TNX      <= 0.05 points   up to 0.25 points  above 0.25 points
       DXY      <= 0.75%         up to 2%           above 2%
       The bands differ because the sources differ: the S&P 500 close is the
       same official number; TNX and DGS10 are taken at different times of the
       afternoon; FRED's exchange rates are taken at noon, DXY closes at 17:00.
    2. Stale value: a close that repeats the previous day's close because the
       source copied the old number. Every repeated cross-market close is compared
       with the second source; if the second source moved beyond the
       "agrees" band, it is a confirmed stale value (WARN).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

import pandas as pd

from data.raw.verification_validation.common import (
    OHLC_COLS, Result, load_fred, load_fxtm, parse_numbers, parse_times, standalone,
)

DXY_WEIGHTS = {"DEXUSEU": -0.576, "DEXJPUS": 0.136, "DEXUSUK": -0.119,
               "DEXCAUS": 0.091, "DEXSDUS": 0.042, "DEXSZUS": 0.036}
BANDS = {"SPX": ("%", 0.02, 1.0), "TNX": ("points", 0.05, 0.25), "DXY": ("%", 0.75, 2.0)}
GOLD_BAND = (0.1, 0.5)                                   # percent: agrees, WARN up to


def candle_text(c):
    return f"O {c['open']:,.2f} H {c['high']:,.2f} L {c['low']:,.2f} C {c['close']:,.2f}"


def compare_gold(r, raw):
    cols = OHLC_COLS["M15"]
    ours = pd.DataFrame(parse_numbers(raw, "M15", cols))
    ours.index = parse_times(raw, "M15").values
    fxtm = load_fxtm()

    # Rule G1.
    unmatched = ours.index.difference(fxtm.index)
    both = ours.index.intersection(fxtm.index)
    (r.warn if len(unmatched) else r.info)(
        f"Gold M15 vs FXTM: {len(ours):,} Tickmill candles; {len(both):,} matched, "
        f"{len(unmatched):,} with no FXTM candle at the same time")
    r.list_rows("gold candle with no FXTM candle", [f"{t} server: {candle_text(ours.loc[t])}"
                                                    for t in unmatched])

    # Rule G2.
    o, f = ours.loc[both], fxtm.loc[both]
    gap = (o - f) / f * 100
    size = gap.abs().max(axis=1)
    match, fail = GOLD_BAND
    warn, bad = size[(size > match) & (size <= fail)], size[size > fail]
    line = (f"Gold M15 vs FXTM: {len(both) - len(warn) - len(bad):,} agree (within {match}%), "
            f"{len(warn)} in the WARN band, {len(bad)} beyond it; largest gap {size.max():.3f}% "
            f"on {size.idxmax()} server")
    (r.fail if len(bad) else r.warn if len(warn) else r.info)(line)

    def row(t):
        worst = gap.loc[t].abs().idxmax()
        return (f"{t} server: Tickmill {candle_text(o.loc[t])}; FXTM {candle_text(f.loc[t])}; "
                f"largest gap {worst} {gap.loc[t, worst]:+.3f}% ({o.loc[t, worst] - f.loc[t, worst]:+.2f} USD)")
    for band, s in (("beyond the WARN band", bad), ("in the WARN band", warn)):
        r.list_rows(f"gold {band}", [row(t) for t in sorted(s.index)])


def yahoo_close(raw, name):
    t = parse_times(raw, name).dt.strftime("%Y-%m-%d")
    return pd.Series(parse_numbers(raw, name, ("Close",))["Close"].values, index=t.values)


def rebuilt_dxy():
    out = 50.14348112
    for sid, w in DXY_WEIGHTS.items():
        out = out * load_fred(sid) ** w
    return out


def compare(r, name, yahoo, other, label):
    unit, match, fail = BANDS[name]
    common = yahoo.index.intersection(other.dropna().index)
    y, o = yahoo[common], other[common]
    diff = (y - o) if unit == "points" else (y - o) / o * 100
    size = diff.abs()
    warn, bad = size[(size > match) & (size <= fail)], size[size > fail]
    fmt = (lambda v: f"{v:+.3f} points") if unit == "points" else (lambda v: f"{v:+.3f}%")

    # Rule 1.
    line = (f"{name} vs {label}: {len(common):,} shared dates; {len(common) - len(warn) - len(bad):,} agree, "
            f"{len(warn)} in the WARN band, {len(bad)} beyond it")
    (r.fail if len(bad) else r.warn if len(warn) else r.info)(line)
    for band, s in (("beyond the WARN band", bad), ("in the WARN band", warn)):
        r.list_rows(f"{name} {band}", [f"{d}: {name} {y[d]:,.3f}, {label} {o[d]:,.3f}, gap {fmt(diff[d])}"
                                       for d in sorted(s.index)])

    # Rule 2.
    repeats = [d for d in common if yahoo.index.get_loc(d) > 0
               and abs(yahoo[d] - yahoo.iloc[yahoo.index.get_loc(d) - 1]) < 1e-9]
    stale = [d for d in repeats if size[d] > match]
    (r.warn if stale else r.info)(f"{name}: {len(repeats)} close(s) equal to the day before, "
                                  f"{len(stale)} confirmed stale by {label}")
    r.list_rows(f"{name} confirmed stale close", [
        f"{d}: {name} {y[d]:,.3f} (same as the day before), {label} {o[d]:,.3f}, gap {fmt(diff[d])}" for d in stale])


def run(raw):
    r = Result("V9b", "Second source check", "Validation",
               "Every gold M15 candle against FXTM, and every shared date of S&P 500, TNX and "
               "DXY against FRED, inside fixed bands; repeated cross-market closes checked for stale values")
    compare_gold(r, raw)
    compare(r, "SPX", yahoo_close(raw, "SPX"), load_fred("SP500"), "FRED SP500")
    compare(r, "TNX", yahoo_close(raw, "TNX"), load_fred("DGS10"), "FRED DGS10")
    compare(r, "DXY", yahoo_close(raw, "DXY"), rebuilt_dxy(), "DXY rebuilt from FRED")
    return r


if __name__ == "__main__":
    standalone(run)
