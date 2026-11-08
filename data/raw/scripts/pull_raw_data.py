"""
CP2 Step 1 - raw data pull.

Pulls every series listed in the CP2 data specification into data/raw/ exactly
as the source returns it, and appends one row per file to data/MANIFEST.md.

Series pulled
    1. MT5   XAUUSD M15
    2. MT5   XAUUSD H4          (straight from the broker, never rebuilt)
    3. MT5   XAUUSD symbol info 
    4. Yahoo DX-Y.NYB  daily    (DXY)
    5. Yahoo ^GSPC     daily    (S&P 500)
    6. Yahoo ^TNX      daily    (US 10Y yield)

This script downloads only. No sorting, no de-duplication, no gap filling and
no timestamp conversion: cleaning rules are still being decided and belong in
the interim stage.

Timestamps in the MT5 files are BROKER SERVER time. Yahoo dates are
saved exactly as Yahoo returns them. Yahoo time needs to be in sync 
with Broker Time (master clock).
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

import pandas as pd

# ---------------------------------------------------------------- parameters

SYMBOL = "XAUUSD"

# Study window is 1 Oct 2022 to 30 Sep 2026 (30 Sep 2026 inclusive)
# 3 months warm up so start at 1 July 2022
# Year, Month, Date
PULL_START = (2022, 7, 1)
PULL_END = (2026, 10, 1)

# yfinance default has changed between versions, so it is always explicit.
AUTO_ADJUST = False

YAHOO_SERIES = [
    # (ticker, short name used in the file name, description)
    ("DX-Y.NYB", "DXY", "US Dollar Index"),
    ("^GSPC", "SPX", "S&P 500"),
    ("^TNX", "TNX", "US 10Y Treasury yield"),
]

YAHOO_RETRIES = 3
YAHOO_PAUSE_SECONDS = 5

DATA_DIR = ROOT / "data"

RAW_MT5 = DATA_DIR / "raw" / "mt5"
RAW_YAHOO = DATA_DIR / "raw" / "yahoo"
MANIFEST = DATA_DIR / "MANIFEST.md"

TAG = f"{PULL_START[0]}{PULL_START[1]:02d}{PULL_START[2]:02d}_20260930"

FILES = {
    "m15": RAW_MT5 / f"{SYMBOL}_M15_{TAG}.csv",
    "h4": RAW_MT5 / f"{SYMBOL}_H4_{TAG}.csv",
    "info": RAW_MT5 / f"{SYMBOL}_symbol_info.json",
    "DXY": RAW_YAHOO / f"DXY_D1_{TAG}.csv",
    "SPX": RAW_YAHOO / f"SPX_D1_{TAG}.csv",
    "TNX": RAW_YAHOO / f"TNX_D1_{TAG}.csv",
}

MANIFEST_HEADER = [
    "| file | source | symbol / ticker | timeframe | requested range |"
    " first timestamp | last timestamp | rows | pulled at | notes |",
    "|---|---|---|---|---|---|---|---|---|---|",
]

KL = ZoneInfo("Asia/Kuala_Lumpur")


def _date_str(d):
    return f"{d[0]:04d}-{d[1]:02d}-{d[2]:02d}"


def _rel(path):
    """Path as written in the manifest: relative to data/."""
    return path.relative_to(DATA_DIR).as_posix()


# ----------------------------------------------------------------- manifest

def append_manifest(rows):
    """Append one row per file. Writes the header if the file is new."""
    new = not MANIFEST.exists()
    with MANIFEST.open("a", encoding="utf-8") as fh:
        if new:
            fh.write("# Data manifest\n\n")
            fh.write("One row per file under `data/`. Appended by "
                     "`data/raw/scripts/pull_raw_data.py`.\n\n")
            fh.write("\n".join(MANIFEST_HEADER) + "\n")
        for r in rows:
            cells = [
                f"`{r['file']}`",
                r["source"],
                r["symbol"],
                r["timeframe"],
                r["requested"],
                str(r["first"]),
                str(r["last"]),
                f"{r['rows']:,}",
                r["pulled_at"],
                r["notes"],
            ]
            fh.write("| " + " | ".join(cells) + " |\n")
    print(f"\nmanifest  -> {_rel(MANIFEST)}  (+{len(rows)} rows)")

# ------------------------------------------------------------------ mt5 pull

def pull_mt5(pulled_at, rows):
    from data.mt5_client import connect, disconnect, fetch, symbol_report

    acc = connect()
    print(f"connected: {acc.login} on {acc.server}")
    server_name = acc.server

    info = symbol_report(SYMBOL)

    requested = (f"{_date_str(PULL_START)} 00:00 to "
                 f"{_date_str(PULL_END)} 00:00 (read by MT5 as broker time, end inclusive)")

    frames = {}
    print("\nFETCHING MT5")
    for key, timeframe in (("m15", "M15"), ("h4", "H4")):
        # cache=False: data/cache/ holds the CP1 prototype data and must not
        # be touched. We write to data/raw/mt5/ ourselves.
        df = fetch(SYMBOL, timeframe, PULL_START, PULL_END, cache=False)
        path = FILES[key]
        df.to_csv(path, index=False)
        print(f"  {timeframe:>3}  {len(df):>7,} bars  -> {path.name}")
        frames[key] = df

        rows.append({
            "file": _rel(path),
            "source": "Tickmill MT5 demo",
            "symbol": SYMBOL,
            "timeframe": timeframe,
            "requested": requested,
            "first": df.time.iloc[0],
            "last": df.time.iloc[-1],
            "rows": len(df),
            "pulled_at": pulled_at,
            "notes": (f"timestamps are broker server time (naive). "
                      f"GMT+2 winter, GMT+3 summer (US DST)"),
        })

    # Symbol info in one JSON.
    info_payload = {
        "symbol": SYMBOL,
        "description": info.description,
        "digits": info.digits,
        "point": info.point,
        "trade_tick_size": info.trade_tick_size,
        "trade_tick_value": info.trade_tick_value,
        "trade_contract_size": info.trade_contract_size,
        "volume_min": info.volume_min,
        "volume_step": info.volume_step,
        "volume_max": info.volume_max,
        "spread_at_pull_points": info.spread,
        "server": server_name,
        "pulled_at_local": pulled_at,
    }
    FILES["info"].write_text(json.dumps(info_payload, indent=2), encoding="utf-8")
    print(f"  info            -> {FILES['info'].name}")

    rows.append({
        "file": _rel(FILES["info"]),
        "source": "Tickmill MT5 demo",
        "symbol": SYMBOL,
        "timeframe": "n/a",
        "requested": "live symbol properties at pull time",
        "first": "n/a",
        "last": "n/a",
        "rows": len(info_payload),
        "pulled_at": pulled_at,
        "notes": (f"digits={info.digits}, point={info.point}, "
                  f"contract={info.trade_contract_size}, "
                  f"spread={info.spread} pts"),
    })

    disconnect()
    return frames


# ---------------------------------------------------------------- yahoo pull

def flatten_columns(df):
    """
    yfinance can return a MultiIndex header (field, ticker). Keep the field
    level only so the CSV has one header row.
    """
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
    return df


def download_ticker(ticker):
    """One download per ticker per run, at most YAHOO_RETRIES attempts."""
    import yfinance as yf

    start = _date_str(PULL_START)
    end = _date_str(PULL_END)          # Yahoo end is exclusive
    last_error = None

    for attempt in range(1, YAHOO_RETRIES + 1):
        try:
            df = yf.download(
                ticker,
                start=start,
                end=end,
                interval="1d",
                auto_adjust=AUTO_ADJUST,
                progress=False,
                actions=False,
                threads=False,
            )
            if df is not None and not df.empty:
                return flatten_columns(df.reset_index())
            last_error = "empty frame returned"
        except Exception as exc:                       # noqa: BLE001
            last_error = repr(exc)

        if attempt < YAHOO_RETRIES:
            print(f"    attempt {attempt} failed ({last_error}), "
                  f"retrying in {YAHOO_PAUSE_SECONDS}s")
            time.sleep(YAHOO_PAUSE_SECONDS)

    raise RuntimeError(
        f"yfinance could not return {ticker} after {YAHOO_RETRIES} attempts. "
        f"Last error: {last_error}. yfinance is unofficial and rate limits; "
        f"wait a few minutes and rerun."
    )


def tnx_scale_note(df):
    """
    ^TNX has been published both as the yield in percent (4.25) and as ten
    times that (42.5). Record which one this pull returned.
    """
    if "Close" not in df.columns:
        return "no Close column, scale not checked"
    med = float(pd.to_numeric(df["Close"], errors="coerce").median())
    if med > 20:
        return f"TNX scale: x10 (median close {med:.2f}, so 4.25% reads as 42.5)"
    return f"TNX scale: percent (median close {med:.2f}, so 4.25% reads as 4.25)"


def pull_yahoo(pulled_at, rows):
    requested = (f"{_date_str(PULL_START)} to {_date_str(PULL_END)} "
                 f"(end exclusive, so 2026-09-30 is included)")

    frames = {}
    print("\nFETCHING YAHOO")
    for ticker, name, desc in YAHOO_SERIES:
        print(f"  {name} ({ticker}) - {desc}")
        df = download_ticker(ticker)
        path = FILES[name]
        df.to_csv(path, index=False)

        date_col = df.columns[0]
        first, last = df[date_col].iloc[0], df[date_col].iloc[-1]
        print(f"    {len(df):>7,} rows  {first} .. {last}  -> {path.name}")
        frames[name] = df

        notes = [f"auto_adjust={AUTO_ADJUST}",
                 f"columns: {', '.join(map(str, df.columns))}",
                 "dates as returned by Yahoo, not converted to broker time"]
        if name == "TNX":
            notes.append(tnx_scale_note(df))
        if name == "DXY" and "Volume" in df.columns:
            vol = pd.to_numeric(df["Volume"], errors="coerce").fillna(0)
            if (vol == 0).all():
                notes.append("Volume is all zero (expected for DXY), kept anyway")

        rows.append({
            "file": _rel(path),
            "source": "Yahoo Finance via yfinance",
            "symbol": ticker,
            "timeframe": "D1",
            "requested": requested,
            "first": first,
            "last": last,
            "rows": len(df),
            "pulled_at": pulled_at,
            "notes": "; ".join(notes),
        })

    return frames


# ------------------------------------------------------------------- summary

def summarise(mt5_frames, yahoo_frames):
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)

    want = pd.Timestamp(*PULL_START)
    warnings = []

    for key, label in (("m15", "XAUUSD M15"), ("h4", "XAUUSD H4")):
        df = mt5_frames[key]
        first, last = df.time.iloc[0], df.time.iloc[-1]
        print(f"\n{label}")
        print(f"  rows  : {len(df):,}")
        print(f"  first : {first}")
        print(f"  last  : {last}")
        # Compare calendar dates, not exact timestamps. XAUUSD on Tickmill has
        # a daily session break from 00:00 to 01:00 server time, so the first
        # M15 bar of a day is 01:00 and the first H4 bar is 00:00. A later
        # DATE is the real sign that "Max bars in chart" truncated the pull.
        if pd.Timestamp(first).normalize() > want:
            warnings.append(
                f"{label} starts {first}, after {want.date()}. MT5 returned "
                f"fewer bars than asked for - check Tools > Options > Charts > "
                f"Max bars in chart is Unlimited, then rerun."
            )

    for name, label in (("DXY", "DXY"), ("SPX", "S&P 500"), ("TNX", "US 10Y")):
        df = yahoo_frames[name]
        date_col = df.columns[0]
        first, last = df[date_col].iloc[0], df[date_col].iloc[-1]
        print(f"\n{label} (D1)")
        print(f"  rows  : {len(df):,}")
        print(f"  first : {first}")
        print(f"  last  : {last}")
        # 1 Jul 2022 was a Friday, so the first daily bar should be that day.
        # Allow a few days for a market holiday before complaining.
        first_naive = pd.Timestamp(first)
        if first_naive.tzinfo is not None:
            first_naive = first_naive.tz_localize(None)
        if first_naive > want + pd.Timedelta(days=5):
            warnings.append(
                f"{label} starts {first}, more than 5 days after "
                f"{want.date()}. Yahoo may not have the full history."
            )

    print(f"\nsymbol info : {_rel(FILES['info'])}")
    if warnings:
        print("\n" + "-" * 70)
        print(f"WARNINGS ({len(warnings)})")
        for w in warnings:
            print(f"  ! {w}")
    else:
        print("\nAll series cover the requested window. No warnings.")


# ---------------------------------------------------------------------- main

def main():
    RAW_MT5.mkdir(parents=True, exist_ok=True)
    RAW_YAHOO.mkdir(parents=True, exist_ok=True)

    pulled_at = datetime.now(KL).strftime("%Y-%m-%d %H:%M:%S %Z")
    print(f"CP2 raw data pull - {pulled_at}")
    print(f"window {_date_str(PULL_START)} to 2026-09-30 "
          f"(warm-up buffer included)\n")

    rows = []
    mt5_frames = pull_mt5(pulled_at, rows)
    yahoo_frames = pull_yahoo(pulled_at, rows)

    append_manifest(rows)
    summarise(mt5_frames, yahoo_frames)
    print("\nDone.")


if __name__ == "__main__":
    main()
