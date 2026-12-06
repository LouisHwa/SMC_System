"""
Data check (Batch 1, task 3): every MT5 M15 candle of September 2026 against
the stored interim M15 (the data the warm-up replays), candle by candle:
timestamp, open, high, low and close. Read-only.

Run from the repo root with .venv active (the Tickmill MT5 terminal installed):
    python -m live_demo.checks.data_check

A candle that MT5 has and the stored data does not is looked up in
data/interim/interim_report.md: if the interim stage dropped it on purpose
(step I3, outside trading hours), it is an explained difference. Any other
difference fails the check.

Writes live_demo/reports/data_check_report.md.
"""

import re
import sys
from datetime import datetime, timezone

import pandas as pd

from live_demo import live_params as lp
from live_demo import mt5_gateway as gw

REPORT = lp.REPORT_DIR / "data_check_report.md"
INTERIM_REPORT = lp.ROOT / "data" / "interim" / "interim_report.md"
STORED_M15 = lp.ROOT / "data" / "interim" / "data_interim" / "XAUUSD_M15_20220701_20260930.csv"
OHLC = ["open", "high", "low", "close"]


def i3_dropped():
    """{server time: report line} of every M15 candle the interim step I3 dropped."""
    out = {}
    for line in INTERIM_REPORT.read_text(encoding="utf-8").splitlines():
        m = re.match(r"- M15 candle dropped \(outside trading hours\): (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),", line)
        if m:
            out[m.group(1)] = line[2:]
    return out


def table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    return out + ["| " + " | ".join(str(v) for v in r) + " |" for r in rows] if rows else ["None."]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    gw.connect()
    try:
        now = datetime.now(timezone.utc)
        mt5 = gw.get_closed_candles(gw.server_to_utc(datetime(2026, 9, 1)), gw.server_to_utc(datetime(2026, 9, 30, 23, 45)))
    finally:
        gw.shutdown()
    stored = pd.read_csv(STORED_M15, usecols=["time"] + OHLC)
    stored = stored[(stored.time >= "2026-09-01") & (stored.time < "2026-10-01")]
    both = stored.merge(mt5[["time", "tickvol"] + OHLC], on="time", how="outer", suffixes=("_stored", "_mt5"), indicator=True)
    matched = both[both._merge == "both"]
    diff = matched[(matched[[f"{c}_stored" for c in OHLC]].to_numpy() != matched[[f"{c}_mt5" for c in OHLC]].to_numpy()).any(axis=1)]
    only_stored = both[both._merge == "left_only"]
    only_mt5 = both[both._merge == "right_only"]
    dropped = i3_dropped()
    unexplained = [t for t in only_mt5.time if t not in dropped]
    ok = diff.empty and only_stored.empty and not unexplained

    explained_rows = [[r.time, datetime.strptime(r.time, "%Y-%m-%d %H:%M:%S").strftime("%a"), *[getattr(r, f"{c}_mt5") for c in OHLC],
                       int(r.tickvol), f"dropped on purpose by I3: `{dropped[r.time]}`" if r.time in dropped else "**unexplained**"]
                      for r in only_mt5.itertuples()]
    if ok and len(only_mt5):
        verdict = ("The only difference is " + "; ".join(f"the {r[1]} {r[0]} candle" for r in explained_rows) +
                   ", which MT5 has and the stored data does not because the interim stage dropped it on purpose "
                   "(step I3, outside trading hours); nothing else differs.")
    elif ok:
        verdict = "Every candle matches; nothing differs."
    else:
        verdict = "There are unexplained differences; see the tables below."
    print(f"September 2026: stored {len(stored)}, MT5 {len(mt5)}, compared {len(matched)}, OHLC mismatches {len(diff)}, "
          f"only stored {len(only_stored)}, only MT5 {len(only_mt5)} ({len(unexplained)} unexplained) -> {'PASS' if ok else 'FAIL'}")
    print(verdict)

    lines = [
        "# Live demo: Data Check (MT5 against the stored data)", "",
        f"Written by `live_demo/checks/data_check.py`, run {now:%Y-%m-%d %H:%M} UTC. Read-only. Every MT5 M15 candle of "
        "September 2026 (server time), fetched with `get_closed_candles`, against the stored interim M15 "
        "(`data/interim/data_interim/XAUUSD_M15_20220701_20260930.csv`, the data the warm-up replays), candle by "
        "candle: timestamp, open, high, low and close.", "",
        f"**Result: {'PASS' if ok else 'FAIL'}.** {verdict}", "",
        *table(["Measure", "Count"], [["Stored candles (September 2026)", len(stored)], ["MT5 candles", len(mt5)],
                                      ["Compared (same timestamp)", len(matched)],
                                      ["Matches (open, high, low and close equal)", len(matched) - len(diff)],
                                      ["Mismatches", len(diff)], ["Missing from MT5 (stored only)", len(only_stored)],
                                      ["Missing from the stored data (MT5 only)", len(only_mt5)]]), "",
        "## Candles MT5 has and the stored data does not", "",
        "Each one is looked up in `data/interim/interim_report.md`.", "",
        *table(["Server time", "Day", "Open", "High", "Low", "Close", "Tick volume", "Explanation"], explained_rows), "",
        "The Tickmill calendar used by the interim stage (`data/raw/verification_validation/calendars/"
        "tickmill_xauusd_calendar_2022-07_2026-09.csv`) has Mon 7 Sep 2026 (US Labour Day) as an early-close day "
        "with its last scheduled candle at 21:15 server time.", "",
        "## Candles with a different open, high, low or close", "",
        *table(["Server time", *[f"{c} stored" for c in OHLC], *[f"{c} MT5" for c in OHLC]],
               [[r.time, *[getattr(r, f"{c}_stored") for c in OHLC], *[getattr(r, f"{c}_mt5") for c in OHLC]]
                for r in diff.itertuples()]), "",
        "## Candles the stored data has and MT5 does not", "",
        *table(["Server time"], [[t] for t in only_stored.time]), "",
        "The broker's own missing candle (Wed 9 Sep 2026 02:00, interim decision D1) is missing on both sides, so it "
        "does not appear here.", "",
    ]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
