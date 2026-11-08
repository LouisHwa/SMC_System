"""
Pull the gold second source used by V9b: FXTM's XAUUSD M15 candles, from an
FXTM MT5 demo account, into
data/raw/verification_validation/second_source/FXTM_XAUUSD/.

Read only: it downloads candles and places no orders. The MT5 terminal must be
logged into the FXTM demo account (it refuses to run on any other broker, so
Tickmill is never compared with itself). data/mt5_client.py is not used.

FXTM's server clock is not Tickmill's. FXTM keeps European daylight saving
(GMT+2 in winter, GMT+3 in summer, as Athens); Tickmill keeps New York + 7.
They differ by one hour in the weeks when US and European clocks are out of
step. Each FXTM time is read as Athens time and moved to Tickmill server time
(New York + 7), so both files label the same 15 minutes the same way. The
script then checks that every first candle after the daily break lands at
01:00 server, as V6 checks for Tickmill, and prints any that do not.

Saved columns: time (Tickmill server time), fxtm_time (as FXTM returned it),
open, high, low, close, tickvol. Appends one row to second_source/SOURCES.md.

Usage (terminal open and logged into the FXTM demo):
    python data/raw/scripts/pull_second_broker.py
"""

import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import MetaTrader5 as mt5
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "verification_validation" / "second_source"
FXTM_DIR = OUT / "FXTM_XAUUSD"
FXTM_FILE = FXTM_DIR / "XAUUSD_M15_20220701_20260930.csv"
SOURCES = OUT / "SOURCES.md"

SYMBOL = "XAUUSD"
START, END = pd.Timestamp("2022-07-01"), pd.Timestamp("2026-10-01")    # Tickmill server time, end exclusive
FXTM_CLOCK = "Europe/Athens"
KL = ZoneInfo("Asia/Kuala_Lumpur")


def main():
    if not mt5.initialize():
        print(f"initialize failed: {mt5.last_error()}. Is the terminal open and logged into FXTM?")
        return 1
    acc = mt5.account_info()
    if "FXTM" not in acc.company.upper():
        print(f"logged into {acc.company} ({acc.server}), not FXTM: log into the FXTM demo first")
        mt5.shutdown()
        return 1
    mt5.symbol_select(SYMBOL, True)
    # A wide request (two days either side); the window is cut on Tickmill server time below.
    rates = mt5.copy_rates_range(SYMBOL, mt5.TIMEFRAME_M15, datetime(2022, 6, 28, tzinfo=timezone.utc),
                                 datetime(2026, 10, 3, tzinfo=timezone.utc))
    error = mt5.last_error()
    mt5.shutdown()
    if rates is None or len(rates) == 0:
        print(f"no candles returned: {error}")
        return 1
    pulled_at = datetime.now(KL).strftime("%Y-%m-%d %H:%M:%S %Z")

    df = pd.DataFrame(rates)
    fxtm_time = pd.to_datetime(df["time"], unit="s")
    ny = (fxtm_time.dt.tz_localize(FXTM_CLOCK, ambiguous="raise", nonexistent="raise")
          .dt.tz_convert("America/New_York").dt.tz_localize(None))
    out = pd.DataFrame({"time": ny + pd.Timedelta(hours=7), "fxtm_time": fxtm_time,
                        "open": df["open"], "high": df["high"], "low": df["low"], "close": df["close"],
                        "tickvol": df["tick_volume"]})
    out = out[(out["time"] >= START) & (out["time"] < END)].reset_index(drop=True)

    # Clock check: the first candle after the daily break (a gap of 45 minutes or more) opens at 01:00.
    reopen = out.loc[out["time"].diff() >= pd.Timedelta(minutes=45), "time"]
    off = reopen[reopen.dt.strftime("%H:%M") != "01:00"]
    print(f"  clock check: {len(reopen):,} reopens after a break, {len(reopen) - len(off):,} at 01:00 server; "
          f"{len(off)} not at 01:00{':' if len(off) else ''}")
    for t in off:
        print(f"    {t}")

    for col in ("open", "high", "low", "close"):
        out[col] = out[col].map("{:.2f}".format)
    for col in ("time", "fxtm_time"):
        out[col] = out[col].dt.strftime("%Y-%m-%d %H:%M:%S")
    FXTM_DIR.mkdir(parents=True, exist_ok=True)
    out.to_csv(FXTM_FILE, index=False, lineterminator="\n")
    print(f"  {len(out):,} M15 candles  {out['time'].iloc[0]} .. {out['time'].iloc[-1]} (Tickmill server time)")

    with SOURCES.open("a", encoding="utf-8") as fh:
        fh.write(f"| `FXTM_XAUUSD/{FXTM_FILE.name}` | FXTM XAUUSD M15 candles, moved from FXTM time "
                 f"({FXTM_CLOCK}) to Tickmill server time (New York + 7) | Compared with Tickmill XAUUSD M15 | "
                 f"MT5 copy_rates_range, {acc.server} ({acc.company}), {SYMBOL} M15 | {pulled_at} | {len(out):,} | "
                 f"{out['time'].iloc[0]} | {out['time'].iloc[-1]} | 0 |\n")
    print(f"sources -> {SOURCES.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
