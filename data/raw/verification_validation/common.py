"""
Shared pieces for the raw data checks in data/raw/raw_data_verification_steps.md.

Every check module (v0_clock.py, v1_integrity.py, ...) imports from here:
file locations, the study window, the loader, the Result object and the
console printer. Nothing in this package ever writes to data/raw/.

Files are read as TEXT, exactly as stored. Each check parses only the columns
it needs, so a value that cannot be parsed is reported by the check instead of
being silently changed by the loader.
"""

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "data"
MANIFEST = DATA_DIR / "MANIFEST.md"
REPORT = DATA_DIR / "raw" / "raw_verification_report.md"
STEPS_DOC = "data/raw/raw_data_verification_steps.md"
FINDINGS_DOC = "data/raw/raw_verification_findings.md"     # what the results mean, written by hand

# ----------------------------------------------------------------- the files

TAG = "20220701_20260930"

FILES = {
    "M15": DATA_DIR / "raw" / "mt5" / f"XAUUSD_M15_{TAG}.csv",
    "H4": DATA_DIR / "raw" / "mt5" / f"XAUUSD_H4_{TAG}.csv",
    "DXY": DATA_DIR / "raw" / "yahoo" / f"DXY_D1_{TAG}.csv",
    "SPX": DATA_DIR / "raw" / "yahoo" / f"SPX_D1_{TAG}.csv",
    "TNX": DATA_DIR / "raw" / "yahoo" / f"TNX_D1_{TAG}.csv",
    "symbol_info": DATA_DIR / "raw" / "mt5" / "XAUUSD_symbol_info.json",
}

# Trading calendars, written from official notices BEFORE V4 runs (see V4b).
# One row per day of the window. Keyed by the raw frame they describe;
# XAUUSD covers both M15 and H4.
CAL_DIR = DATA_DIR / "raw" / "verification_validation" / "calendars"
CALENDAR_FILES = {
    "XAUUSD": CAL_DIR / "tickmill_xauusd_calendar_2022-07_2026-09.csv",
    "SPX": CAL_DIR / "GSPC_calendar_2022-07_2026-09.csv",
    "TNX": CAL_DIR / "TNX_calendar_2022-07_2026-09.csv",
    "DXY": CAL_DIR / "DX-Y.NYB_calendar_2022-07_2026-09.csv",
}
# Hand-recorded check of every source the calendars cite: Tickmill notices
# for XAUUSD, NYSE / Cboe / SIFMA / ICE / DTN for the cross-market calendars.
NOTICE_REVIEW = CAL_DIR / "notice_review_xauusd.csv"
NOTICE_REVIEW_YAHOO = CAL_DIR / "notice_review_yahoo.csv"

# Second sources for V9b, pulled once by data/raw/scripts/pull_second_source.py.
SECOND_SOURCE_DIR = DATA_DIR / "raw" / "verification_validation" / "second_source"
FRED_SERIES = ("DGS10", "SP500", "DEXUSEU", "DEXJPUS", "DEXUSUK", "DEXCAUS", "DEXSDUS", "DEXSZUS")
FRED_FILES = {sid: SECOND_SOURCE_DIR / "fred" / f"{sid}.csv" for sid in FRED_SERIES}
# FXTM XAUUSD M15 candles (a second broker), moved to Tickmill server time (New York + 7).
FXTM_FILE = SECOND_SOURCE_DIR / "FXTM_XAUUSD" / f"XAUUSD_M15_{TAG}.csv"

MT5_FRAMES = ("M15", "H4")
YAHOO_FRAMES = ("DXY", "SPX", "TNX")
FRAMES = MT5_FRAMES + YAHOO_FRAMES

TIME_COL = {**{n: "time" for n in MT5_FRAMES}, **{n: "Date" for n in YAHOO_FRAMES}}
OHLC_COLS = {**{n: ("open", "high", "low", "close") for n in MT5_FRAMES},
             **{n: ("Open", "High", "Low", "Close") for n in YAHOO_FRAMES}}

# Exact text formats written by data/raw/scripts/pull_raw_data.py.
MT5_TIME_FORMAT = "%Y-%m-%d %H:%M:%S"     # broker server time, no offset
YAHOO_DATE_FORMAT = "%Y-%m-%d"            # New York trading day, date only

# ---------------------------------------------------------------- the window

# Window the data must cover. 1 Jul to 30 Sep 2022 is warm-up only.
WINDOW_START = pd.Timestamp("2022-07-01")
WINDOW_END = pd.Timestamp("2026-09-30")

# Longest list of rows PRINTED to the console under one finding. The report
# always lists every row; later stages build on it.
CONSOLE_LIMIT = 25


# ------------------------------------------------------------------- loading

@dataclass
class RawData:
    frames: dict                 # name -> DataFrame of text, as stored
    symbol_info: dict
    files: dict = field(default_factory=lambda: dict(FILES))

    def rel(self, name):
        """Path as written in MANIFEST.md: relative to data/."""
        return self.files[name].relative_to(DATA_DIR).as_posix()


def load_raw():
    frames = {name: pd.read_csv(FILES[name], dtype=str) for name in FRAMES}
    symbol_info = json.loads(FILES["symbol_info"].read_text(encoding="utf-8"))
    return RawData(frames, symbol_info)


def load_calendars():
    """name -> calendar as text. Empty cells stay "" (not NaN): blank is meaningful."""
    return {name: pd.read_csv(path, dtype=str, keep_default_na=False)
            for name, path in CALENDAR_FILES.items()}


def load_notice_review():
    return pd.read_csv(NOTICE_REVIEW, dtype=str, keep_default_na=False)


def load_notice_review_yahoo():
    return pd.read_csv(NOTICE_REVIEW_YAHOO, dtype=str, keep_default_na=False)


def load_fred(sid):
    """FRED series as date -> float; days FRED leaves blank ('.') are NaN."""
    df = pd.read_csv(FRED_FILES[sid], dtype=str)
    return pd.Series(pd.to_numeric(df.iloc[:, 1], errors="coerce").values,
                     index=df.iloc[:, 0].values, name=sid)


def load_fxtm():
    """FXTM M15 candles: Tickmill server time -> open, high, low, close as floats."""
    df = pd.read_csv(FXTM_FILE, dtype=str)
    t = pd.to_datetime(df["time"], format=MT5_TIME_FORMAT)
    return pd.DataFrame({c: pd.to_numeric(df[c]).values for c in OHLC_COLS["M15"]}, index=t.values)


def parse_times(raw, name):
    """Timestamps parsed with the exact stored format. Unreadable -> NaT."""
    fmt = MT5_TIME_FORMAT if name in MT5_FRAMES else YAHOO_DATE_FORMAT
    return pd.to_datetime(raw.frames[name][TIME_COL[name]], format=fmt, errors="coerce")


def parse_numbers(raw, name, cols):
    """Numeric columns. Empty or not a number -> NaN."""
    df = raw.frames[name]
    return {c: pd.to_numeric(df[c], errors="coerce") for c in cols}


def fmt_time(name, t):
    """Cross-market rows are trading days, so show the date only."""
    if pd.isna(t):
        return "NaT"
    return str(t.date()) if name in YAHOO_FRAMES else str(t)


# -------------------------------------------------------------------- result

ORDER = {"PASS": 0, "WARN": 1, "FAIL": 2}


class Result:
    """Outcome of one check. Status only moves up: PASS -> WARN -> FAIL."""

    def __init__(self, cid, name, kind, rule):
        self.cid, self.name, self.kind, self.rule = cid, name, kind, rule
        self.status = "PASS"
        self.summary = []        # one line per finding, shown in the summary table
        self.details = []        # row level evidence: (label, item), every row
        self.extra_md = []       # markdown copied into the report as is

    def _raise(self, status):
        if ORDER[status] > ORDER[self.status]:
            self.status = status

    def info(self, msg):
        self.summary.append(msg)

    def warn(self, msg):
        self._raise("WARN")
        self.summary.append(f"WARN: {msg}")

    def fail(self, msg):
        self._raise("FAIL")
        self.summary.append(f"FAIL: {msg}")

    def list_rows(self, label, items):
        """Add every item as a detail line under label. Nothing is cut."""
        self.details += [(label, x) for x in items]


# ------------------------------------------------------------------- console

def print_result(r):
    """Console view. Long row lists are cut at CONSOLE_LIMIT; the report has them all."""
    print(f"\n{r.cid}  {r.status:<4}  {r.name}  ({r.kind})")
    print(f"    rule: {r.rule}")
    for s in r.summary:
        print(f"    - {s}")
    shown = {}
    for label, item in r.details:
        shown[label] = shown.get(label, 0) + 1
        if shown[label] <= CONSOLE_LIMIT:
            print(f"        {label}: {item}")
    for label, n in shown.items():
        if n > CONSOLE_LIMIT:
            print(f"        {label}: ... and {n - CONSOLE_LIMIT:,} more (all listed in the report)")


def standalone(run):
    """Entry point when one check module is run on its own: print, no report."""
    r = run(load_raw())
    print_result(r)
    print(f"\n(console only; run data/raw/verification_validation/run_all.py to write {REPORT.name})")
    sys.exit(1 if r.status == "FAIL" else 0)
