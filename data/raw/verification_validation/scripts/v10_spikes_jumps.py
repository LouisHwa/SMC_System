"""
V10. Spikes and opening jumps (Validation)

Run on its own, from the repo root with .venv active:
    python data/raw/verification_validation/scripts/v10_spikes_jumps.py

Question: are there candles or jumps that are possible but suspicious, like
a bad price that jumps $50 and comes straight back?

Rules, fixed before the check runs:
Gold M15
    1. Spike: a candle whose range (high - low) is more than 5 times the
       average range of the 92 candles before it (one trading day,
       01:00-23:45 server). Listed.
    2. Isolated wick (possible bad price, WARN): a spike whose body (open to
       close) is under 25% of its range and whose high or low extends beyond
       both neighbouring candles by more than 50% of its range.
    3. Each spike is labelled by its New York time (server time - 7 hours):
       at a usual US release time (08:30, 10:00 or 14:00 New York), in the
       first hour after the 01:00 server reopen (a thin market), or neither.
       The label uses the time of day only, not a news calendar.
    4. Opening jump: the gap between a candle's open and the previous
       candle's close. A jump larger than 5 times the same average range is
       listed, and is a possible bad price (WARN) when the next candle's
       close gives back at least 80% of it.
    5. Repeated candle: open, high, low and close all equal the candle before
       (a stalled price feed would show many in a row). Listed.
Cross-market data: DXY, S&P 500, TNX
    6. Big day: a daily change (percent for DXY and S&P 500, points for TNX)
       larger than 5 times the average size of the daily change over the past
       20 days. Listed, and a possible bad value (WARN) when the next day
       gives back at least 80% of it.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

import pandas as pd

from data.raw.verification_validation.common import (
    WINDOW_END, YAHOO_FRAMES, Result, parse_numbers, parse_times, standalone,
)

K = 5.0                      # spike / jump / big-day multiple
DAY_BARS = 92                # one normal trading day of M15 bars (00:00-01:00 is the daily break)
YAHOO_DAYS = 20
BODY_SHARE, STICK_OUT, GIVE_BACK = 0.25, 0.50, 0.80
NY_SHIFT = pd.Timedelta(hours=7)
RELEASE_TIMES = {"08:30", "10:00", "14:00"}


def gold(raw):
    p = parse_numbers(raw, "M15", ("open", "high", "low", "close", "tickvol"))
    df = pd.DataFrame({"time": parse_times(raw, "M15"), **p}).dropna(subset=["time"])
    df = df[df.time.dt.normalize() <= WINDOW_END].reset_index(drop=True)
    df["range"] = df.high - df.low
    df["avg"] = df.range.rolling(DAY_BARS, min_periods=DAY_BARS).mean().shift(1)
    ny = df.time - NY_SHIFT
    df["ny"] = ny.dt.strftime("%H:%M")
    df["ny_full"] = ny.dt.strftime("%Y-%m-%d %H:%M")
    return df


def time_label(x):
    if x.ny in RELEASE_TIMES:
        return "at a usual US release time (time match only)"
    if x.time.hour == 1:
        return "first hour after the 01:00 reopen"
    return "not at a usual release time"


def check_spikes(r, df):
    spikes = df[df.range > K * df.avg].copy()
    spikes["label"] = [time_label(x) for x in spikes.itertuples()]
    out = pd.concat([df.high - pd.concat([df.high.shift(1), df.high.shift(-1)], axis=1).max(axis=1),
                     pd.concat([df.low.shift(1), df.low.shift(-1)], axis=1).min(axis=1) - df.low], axis=1).max(axis=1)
    wick = ((df.close - df.open).abs() < BODY_SHARE * df.range) & (out > STICK_OUT * df.range)
    wicks = spikes[wick.loc[spikes.index]]

    def rows(g):
        return [f"{x.time:%Y-%m-%d %H:%M} server ({x.ny_full} New York): range {x.range:.2f} USD, "
                f"{x.range / x.avg:.1f} x the average; O {x.open:.2f} H {x.high:.2f} L {x.low:.2f} "
                f"C {x.close:.2f}, tickvol {int(x.tickvol):,}; {x.label}" for x in g.itertuples()]

    labels = spikes.label.value_counts()
    r.info(f"Gold M15 spikes: {len(spikes)} of {df.avg.notna().sum():,} bars (" +
           ", ".join(f"{n} {k}" for k, n in labels.items()) + ")")
    if len(wicks):
        wl = wicks.label.value_counts()
        r.warn(f"Gold M15: {len(wicks)} spike(s) are an isolated wick, a possible bad price (" +
               ", ".join(f"{n} {k}" for k, n in wl.items()) + ")")
    r.list_rows("gold isolated wick (possible bad price)", rows(wicks))
    r.list_rows("gold spike", rows(spikes))


def check_jumps(r, df):
    jump = df.open - df.close.shift(1)
    big = df[(jump.abs() > K * df.avg) & df.avg.notna()].copy()
    big["jump"], big["prev_close"] = jump[big.index], df.close.shift(1)[big.index]
    big["give_back"] = -(df.close.shift(-1) - df.open)[big.index] / big.jump
    back = big[big.give_back >= GIVE_BACK]
    (r.warn if len(back) else r.info)(f"Gold M15 opening jumps over {K:.0f}x: {len(big)}; "
                                      f"{len(back)} given back by {GIVE_BACK:.0%} or more on the next candle")

    def rows(g):
        return [f"{x.time:%Y-%m-%d %H:%M} server: previous close {x.prev_close:.2f}, open {x.open:.2f}, "
                f"jump {x.jump:+.2f} USD; next candle gives back {x.give_back:.0%}" for x in g.itertuples()]

    r.list_rows("gold jump given back (possible bad price)", rows(back))
    r.list_rows("gold jump", rows(big))


def check_repeats(r, df):
    cols = ["open", "high", "low", "close"]
    rep = df[(df[cols] == df[cols].shift(1)).all(axis=1)]
    r.info(f"Gold M15: {len(rep)} candle(s) identical to the one before")
    r.list_rows("gold repeated candle", [f"{x.time:%Y-%m-%d %H:%M}: {x.close:.2f}, tickvol {int(x.tickvol)}"
                                         for x in rep.itertuples()])


def check_yahoo(r, raw, name):
    t = parse_times(raw, name).dt.strftime("%Y-%m-%d")
    s = pd.Series(parse_numbers(raw, name, ("Close",))["Close"].values, index=t.values)
    pts = name == "TNX"
    move = s.diff() if pts else s.pct_change() * 100
    avg = move.abs().rolling(YAHOO_DAYS, min_periods=YAHOO_DAYS).mean().shift(1)
    big = move[(move.abs() > K * avg) & avg.notna()]
    give_back = ((s - s.shift(-1)) / (s - s.shift(1)))[big.index]          # in price
    back = [d for d in big.index if give_back[d] >= GIVE_BACK]
    (r.warn if back else r.info)(f"{name} big days: {len(big)}; {len(back)} given back by "
                                 f"{GIVE_BACK:.0%} or more the next day")
    unit = " points" if pts else "%"
    rows = {d: f"{d}: close {s[d]:,.3f}, change {big[d]:+.3f}{unit} ({abs(big[d]) / avg[d]:.1f} x the "
               f"average); next day gives back {give_back[d]:.0%}" for d in big.index}
    r.list_rows(f"{name} big day given back (possible bad value)", [rows[d] for d in back])
    r.list_rows(f"{name} big day", list(rows.values()))


def run(raw):
    r = Result("V10", "Spikes and opening jumps", "Validation",
               "Spikes, isolated wicks, opening jumps, repeated candles and big cross-market days are listed; "
               "isolated wicks and moves given straight back are possible bad prices")
    df = gold(raw)
    check_spikes(r, df)
    check_jumps(r, df)
    check_repeats(r, df)
    for name in YAHOO_FRAMES:
        check_yahoo(r, raw, name)
    return r


if __name__ == "__main__":
    standalone(run)
