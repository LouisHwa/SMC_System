"""
Regime check per data split (Chapter 5): how XAUUSD behaved in each split, so
the test period can be compared with train and validation. Read-only: no model
and no existing file is used for anything but reading.

Run from the repo root with .venv active:
    python backtest/regime_check.py

Writes backtest/reports/regime_report.md and backtest/charts/regime_chart.png.

Daily bars are built from the interim M15 file (the back-test's data) by the
broker's server day: open = first M15 open, high = max high, low = min low,
close = last M15 close. Splits by date, both ends included. Efficiency ratio
(Kaufman, 20 days): |close[t] - close[t-20]| / sum of |close[i] - close[i-1]|
over those 20 days, counted only for days whose whole window lies inside the
split. Layer 1 orders per split come from labels.csv (split by the server date
of the confirmation candle).
"""

import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

M15_FILE = ROOT / "data" / "interim" / "data_interim" / "XAUUSD_M15_20220701_20260930.csv"
LABELS = ROOT / "layer2" / "labelling" / "labels.csv"
REPORT = ROOT / "backtest" / "reports" / "regime_report.md"
CHART = ROOT / "backtest" / "charts" / "regime_chart.png"
ER_DAYS = 20
SPLITS = [  # (split, first day, last day), both included
    ("warm-up", "2022-07-01", "2022-09-30"),
    ("train", "2022-10-01", "2025-07-19"),
    ("validation", "2025-07-20", "2026-02-23"),
    ("test", "2026-02-24", "2026-09-30"),
]
SHADE = {"warm-up": "#BBBBBB", "train": "#4C72B0", "validation": "#DD8452", "test": "#55A868"}


def daily_bars(m15):
    m15 = m15.assign(day=m15.time.str[:10])
    g = m15.groupby("day", sort=True)
    return pd.DataFrame({"open": g.open.first(), "high": g.high.max(), "low": g.low.min(),
                         "close": g.close.last(), "candles": g.size()}).reset_index()


def efficiency_ratios(close, n=ER_DAYS):
    """Rolling Kaufman efficiency ratio; only windows fully inside the given closes."""
    out = []
    for t in range(n, len(close)):
        path = sum(abs(close[i] - close[i - 1]) for i in range(t - n + 1, t + 1))
        out.append(abs(close[t] - close[t - n]) / path)
    return out


def weekdays(first, last):
    d, out = date.fromisoformat(first), []
    while d <= date.fromisoformat(last):
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def pct(x, d=2):
    return f"{x * 100:.{d}f}%"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    m15 = pd.read_csv(M15_FILE, usecols=["time", "open", "high", "low", "close"])
    daily = daily_bars(m15)
    labels = pd.read_csv(LABELS)
    names = [s for s, _, _ in SPLITS]

    res, checks = {}, {}
    for name, first, last in SPLITS:
        d = daily[(daily.day >= first) & (daily.day <= last)].reset_index(drop=True)
        er = pd.Series(efficiency_ratios(list(d.close)))
        o = labels[labels.split == name]
        longs, shorts = o[o.direction == "BULLISH"], o[o.direction == "BEARISH"]
        span_days = (date.fromisoformat(last) - date.fromisoformat(first)).days + 1
        missing = [w for w in weekdays(first, last) if w not in set(d.day)]
        rate = lambda s: s.label.mean() if len(s) else None
        res[name] = {
            "bars": len(d), "first": d.day.iloc[0], "last": d.day.iloc[-1], "weeks": span_days / 7,
            "net_usd": d.close.iloc[-1] - d.open.iloc[0], "net_pct": d.close.iloc[-1] / d.open.iloc[0] - 1,
            "er_n": len(er), "er_mean": er.mean(), "er_median": er.median(),
            "up": int((d.close > d.open).sum()),
            "range_usd": (d.high - d.low).mean(), "range_pct": ((d.high - d.low) / d.close).mean(),
            "orders": len(o), "wins": int(o.label.sum()), "losses": int(len(o) - o.label.sum()),
            "win_rate": rate(o), "long_share": len(longs) / len(o) if len(o) else None,
            "short_share": len(shorts) / len(o) if len(o) else None,
            "long_win_rate": rate(longs), "short_win_rate": rate(shorts),
            "n_long": len(longs), "n_short": len(shorts), "long_wins": int(longs.label.sum()),
            "short_wins": int(shorts.label.sum()),
        }
        checks[name] = {"missing_weekdays": missing, "daily": d}

    # ---- double checks ----
    # (1) the test split's daily bars rebuilt directly from the raw M15 rows, without groupby
    raw = {}
    for t, op, hi, lo, cl in m15.itertuples(index=False, name=None):
        day = t[:10]
        if "2026-02-24" <= day <= "2026-09-30":
            b = raw.setdefault(day, [op, hi, lo, cl])
            b[1], b[2], b[3] = max(b[1], hi), min(b[2], lo), cl
    td = checks["test"]["daily"]
    rebuilt_same = list(raw) == list(td.day) and all(
        raw[r.day] == [r.open, r.high, r.low, r.close] for r in td.itertuples(index=False))
    # (2) order counts against labels.csv
    counts = labels.split.value_counts().to_dict()
    orders_ok = all(res[n]["orders"] == counts.get(n, 0) for n in names) and sum(res[n]["orders"] for n in names) == len(labels)
    test_ok = res["test"]["orders"] == 35 and res["test"]["wins"] == 8
    t = res["test"]
    print(f"Daily bars: " + ", ".join(f"{n} {res[n]['bars']}" for n in names))
    print(f"Test bars rebuilt from raw M15: {'identical' if rebuilt_same else 'DIFFERENT'}; orders match labels.csv: "
          f"{orders_ok}; test 35 orders with 8 wins: {test_ok}")

    # ---- chart ----
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(pd.to_datetime(daily.day), daily.close, color="black", linewidth=0.9)
    for name, first, last in SPLITS:
        ax.axvspan(pd.Timestamp(first), pd.Timestamp(last) + pd.Timedelta(days=1), color=SHADE[name], alpha=0.18,
                   label=f"{name} ({res[name]['net_pct'] * 100:+.1f}%)")
    ax.set_title("XAUUSD daily close (server day) with the data splits shaded")
    ax.set_ylabel("Close (USD)")
    ax.legend(loc="upper left")
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(CHART, dpi=150)
    plt.close(fig)

    # ---- report ----
    def row(label, f):
        return f"| {label} | " + " | ".join(f(res[n]) for n in names) + " |"
    na = lambda x, fn: "n/a" if x is None else fn(x)
    header = "| Measure | warm-up (not used) | train | validation | test |"
    table = [
        header, "|---|---|---|---|---|",
        row("Dates", lambda r: f"{r['first']} to {r['last']}"),
        row("Daily bars", lambda r: str(r["bars"])),
        row("Daily bars per calendar week", lambda r: f"{r['bars'] / r['weeks']:.2f}"),
        row("Net change (USD)", lambda r: f"{r['net_usd']:+,.2f}"),
        row("Net change (%)", lambda r: f"{r['net_pct'] * 100:+.2f}%"),
        row(f"Efficiency ratio ({ER_DAYS}-day), mean", lambda r: f"{r['er_mean']:.3f}"),
        row(f"Efficiency ratio ({ER_DAYS}-day), median", lambda r: f"{r['er_median']:.3f}"),
        row("Efficiency ratio values (days with a full window)", lambda r: str(r["er_n"])),
        row("Up days (close > open)", lambda r: f"{r['up']} of {r['bars']} = {pct(r['up'] / r['bars'], 1)}"),
        row("Average daily range (USD)", lambda r: f"{r['range_usd']:.2f}"),
        row("Average daily range (% of close)", lambda r: pct(r["range_pct"])),
        row("Layer 1 orders (filled)", lambda r: str(r["orders"])),
        row("Wins / losses", lambda r: f"{r['wins']} / {r['losses']}"),
        row("Win rate", lambda r: na(r["win_rate"], lambda x: pct(x, 1))),
        row("Long orders", lambda r: f"{r['n_long']} = {na(r['long_share'], lambda x: pct(x, 1))}"),
        row("Short orders", lambda r: f"{r['n_short']} = {na(r['short_share'], lambda x: pct(x, 1))}"),
        row("Win rate, long", lambda r: f"{r['long_wins']}/{r['n_long']} = {na(r['long_win_rate'], lambda x: pct(x, 1))}"),
        row("Win rate, short", lambda r: f"{r['short_wins']}/{r['n_short']} = {na(r['short_win_rate'], lambda x: pct(x, 1))}"),
    ]
    fd, ld = td.iloc[0], td.iloc[-1]
    miss_rows = [f"| {n} | {res[n]['bars']} | {len(weekdays(first, last))} | {len(checks[n]['missing_weekdays'])} | "
                 f"{', '.join(checks[n]['missing_weekdays']) or 'none'} |" for n, first, last in SPLITS]
    lines = [
        "# Back-test: Regime Check per Data Split", "",
        "Written by `backtest/regime_check.py`. Read-only: no model, setting or result is used or changed. "
        "Data: `data/interim/data_interim/XAUUSD_M15_20220701_20260930.csv` (the back-test's M15 data) and "
        "`layer2/labelling/labels.csv`. All dates are the broker's server day (New York + 7).", "",
        "![Daily close with the splits shaded](../charts/regime_chart.png)", "",
        "## Method", "",
        "- **Daily bars:** one per server day from the M15 candles: open = first M15 open, high = highest high, "
        "low = lowest low, close = last M15 close.",
        "- **Splits** by date, both ends included: warm-up 1 Jul 2022 to 30 Sep 2022 (reported, not used by any "
        "model), train 1 Oct 2022 to 19 Jul 2025, validation 20 Jul 2025 to 23 Feb 2026, test 24 Feb 2026 to "
        "30 Sep 2026.",
        "- **Net change:** last daily close of the split − first daily open of the split; in % of that open.",
        f"- **Efficiency ratio (Kaufman, {ER_DAYS} days):** |close[t] − close[t−{ER_DAYS}]| ÷ the sum of "
        f"|close[i] − close[i−1]| over those {ER_DAYS} days. 1 = a straight-line move, near 0 = back-and-forth. "
        f"Counted only for days whose whole {ER_DAYS}-day window lies inside the split, so the first {ER_DAYS} "
        "days of each split give no value; the mean and median are over the rest.",
        "- **Up days:** share of daily bars with close > open (equal counts as not up).",
        "- **Average daily range:** mean of high − low, in USD and as a % of that day's close.",
        "- **Layer 1 orders:** the filled orders in `labels.csv`, split by the server date of the confirmation "
        "candle; win = label 1 (8-point spread). Long = BULLISH, short = BEARISH.", "",
        "## Results", "",
        *table, "",
        "## Double check", "",
        "### 1. Daily bar counts", "",
        "Every weekday (Monday to Friday) in each split's date range, against the daily bars found. A weekday "
        "without a bar is a day the broker's gold market was closed. No bar falls on a Saturday or Sunday.", "",
        "| Split | Daily bars | Weekdays in range | Weekdays without a bar | Which |", "|---|---|---|---|---|",
        *miss_rows, "",
        f"Bars per calendar week: " + ", ".join(f"{n} {res[n]['bars'] / res[n]['weeks']:.2f}" for n in names)
        + " (5 = every weekday traded).", "",
        "### 2. Test split by hand, from its daily bars", "",
        f"The test split's {t['bars']} daily bars were also rebuilt directly from the raw M15 rows without "
        f"grouping (first open, highest high, lowest low, last close of each date): "
        f"**{'identical' if rebuilt_same else 'DIFFERENT'}** to the bars used above.", "",
        f"- First daily bar: {fd.day}, open **{fd.open:.2f}**.",
        f"- Last daily bar: {ld.day}, close **{ld.close:.2f}**.",
        f"- Net change: {ld.close:.2f} − {fd.open:.2f} = **{ld.close - fd.open:+.2f} USD**; "
        f"{ld.close - fd.open:+.2f} ÷ {fd.open:.2f} = **{(ld.close / fd.open - 1) * 100:+.2f}%**.",
        f"- Up days: {t['up']} of the {t['bars']} bars below have close > open: {t['up']} ÷ {t['bars']} = "
        f"**{pct(t['up'] / t['bars'], 1)}**.", "",
        "| # | Day | Open | High | Low | Close | Close > open |", "|---|---|---|---|---|---|---|",
        *[f"| {i} | {r.day} | {r.open:.2f} | {r.high:.2f} | {r.low:.2f} | {r.close:.2f} | {'yes' if r.close > r.open else 'no'} |"
          for i, r in enumerate(td.itertuples(index=False), 1)],
        "", "### 3. Orders against labels.csv", "",
        "| Split | Orders in labels.csv | Orders in the table |", "|---|---|---|",
        *[f"| {n} | {counts.get(n, 0)} | {res[n]['orders']} |" for n in names],
        f"| **total** | {len(labels)} | {sum(res[n]['orders'] for n in names)} |", "",
        f"**Result:** {'every split matches' if orders_ok else 'MISMATCH'}; the test split has {t['orders']} orders "
        f"with {t['wins']} wins ({'as required: 35 and 8' if test_ok else 'NOT 35 and 8'}).", "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {REPORT.relative_to(ROOT)} and {CHART.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
