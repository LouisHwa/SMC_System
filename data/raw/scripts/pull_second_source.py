"""
Pull the second-source series used by V9b from FRED (Federal Reserve Bank of
St. Louis) into data/raw/verification_validation/second_source/fred/.

Download only, exactly as FRED returns it (FRED writes "." or an empty cell
for a day with no value; that is kept). Appends one row per file to
data/raw/verification_validation/second_source/SOURCES.md with the URL, pull time,
rows and date range. V9b reads these files and never fetches.

Series
    DGS10    10-year Treasury constant maturity yield, percent (vs Yahoo ^TNX)
    SP500    S&P 500 index close (vs Yahoo ^GSPC)
    DEXUSEU  USD per EUR, noon New York buying rate (H.10)      \
    DEXJPUS  JPY per USD                                        |  the six
    DEXUSUK  USD per GBP                                        |  US Dollar
    DEXCAUS  CAD per USD                                        |  Index
    DEXSDUS  SEK per USD                                        |  currencies
    DEXSZUS  CHF per USD                                        /

Usage:
    python data/raw/scripts/pull_second_source.py
"""

import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "data" / "raw" / "verification_validation" / "second_source"
FRED_DIR = OUT / "fred"
SOURCES = OUT / "SOURCES.md"

START, END = "2022-07-01", "2026-09-30"
# series -> (what it is, what V9b uses it for). DEX = FRED's daily exchange
# rates (noon New York buying rates, Federal Reserve H.10 release).
SERIES = {
    "DGS10": ("10-year US Treasury constant-maturity yield, percent", "Compared with Yahoo ^TNX"),
    "SP500": ("S&P 500 index, daily close", "Compared with Yahoo ^GSPC"),
    "DEXUSEU": ("US dollars per euro (EURUSD), noon New York", "Rebuilds DXY (weight 57.6%)"),
    "DEXJPUS": ("Japanese yen per US dollar (USDJPY), noon New York", "Rebuilds DXY (weight 13.6%)"),
    "DEXUSUK": ("US dollars per British pound (GBPUSD), noon New York", "Rebuilds DXY (weight 11.9%)"),
    "DEXCAUS": ("Canadian dollars per US dollar (USDCAD), noon New York", "Rebuilds DXY (weight 9.1%)"),
    "DEXSDUS": ("Swedish kronor per US dollar (USDSEK), noon New York", "Rebuilds DXY (weight 4.2%)"),
    "DEXSZUS": ("Swiss francs per US dollar (USDCHF), noon New York", "Rebuilds DXY (weight 3.6%)"),
}
URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={id}&cosd={start}&coed={end}"
KL = ZoneInfo("Asia/Kuala_Lumpur")


def main():
    FRED_DIR.mkdir(parents=True, exist_ok=True)
    pulled_at = datetime.now(KL).strftime("%Y-%m-%d %H:%M:%S %Z")
    new = not SOURCES.exists()
    rows = []
    for sid, (what, use) in SERIES.items():
        url = URL.format(id=sid, start=START, end=END)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (SMC_System V9b)"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read()
        path = FRED_DIR / f"{sid}.csv"
        path.write_bytes(body)
        df = pd.read_csv(path, dtype=str)
        dates = df.iloc[:, 0]
        blank = int(pd.to_numeric(df.iloc[:, 1], errors="coerce").isna().sum())
        rows.append(f"| `fred/{sid}.csv` | {what} | {use} | {url} | {pulled_at} | {len(df):,} | {dates.iloc[0]} | "
                    f"{dates.iloc[-1]} | {blank} |")
        print(f"  {sid:<8} {len(df):>5} rows  {dates.iloc[0]} .. {dates.iloc[-1]}  ({blank} without a value)")

    with SOURCES.open("a", encoding="utf-8") as fh:
        if new:
            fh.write("# Second sources for V9b\n\nOne row per file. Appended by "
                     "`data/raw/scripts/pull_second_source.py`. Pulled at is Malaysia time (GMT+8).\n\n"
                     "| file | what it is | used for in V9b | url | pulled at | rows | first date | "
                     "last date | rows without a value |\n"
                     "|---|---|---|---|---|---|---|---|---|\n")
        fh.write("\n".join(rows) + "\n")
    print(f"sources -> {SOURCES.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    sys.exit(main())
