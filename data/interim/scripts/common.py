"""
Shared pieces for the interim (data preparation) processes in data/interim/interim_plan.md.

Every process module (i1_one_clock.py, i2_trim_window.py, ...) imports from
here: file locations, the raw loader, the Step object and the console printer.
Paths, the window and the calendars come from the raw checks' common.py, so
both stages read the same files.

The raw files are read as TEXT, exactly as stored, and written back as text:
a process only changes what it says it changes. Nothing in data/raw/ is
ever written.
"""

import pandas as pd

from data.raw.verification_validation.common import (
    CALENDAR_FILES, CONSOLE_LIMIT, DATA_DIR, FILES, FRAMES, MT5_FRAMES, MT5_TIME_FORMAT, OHLC_COLS, TIME_COL,
    WINDOW_END, WINDOW_START, YAHOO_DATE_FORMAT, YAHOO_FRAMES, load_calendars,
)

INTERIM_DIR = DATA_DIR / "interim"
REPORT = INTERIM_DIR / "interim_report.md"
PLAN_DOC = "data/interim/interim_plan.md"
RAW_REPORT = "data/raw/raw_verification_report.md"
STEPS_DOC = "data/raw/raw_data_verification_steps.md"
FINDINGS_DOC = "data/raw/raw_verification_findings.md"

# Cleaned files: same names as the raw files, in data/interim/data_interim/.
OUT_FILES = {name: INTERIM_DIR / "data_interim" / FILES[name].name for name in FRAMES}

SERVER_SHIFT = pd.Timedelta(hours=7)        # server time = New York + 7 (V6)

# The points carried forward from the V&V (raw_verification_findings.md, section 2):
# what the checks found, which check found it, and the interim process that handles
# it ("none" = no cleaning needed, see the plan; "later" = not in this stage).
POINTS = [
    (1, "2 flat candles in M15 and 7 flat candles in TNX", "V2", "I3, I5"),
    (2, "1 extra bar in H4 after 2026-09-30, with no M15 candles behind it", "V3, V5", "I2"),
    (3, "In M15, 1 candle is missing and 7 fall outside trading hours; 6 H4 candles are built from more "
        "or fewer M15 candles than usual, but all 6 still match M15", "V4a, V5", "I3, I4"),
    (4, "31 missing DXY rows: US holidays on which ICE traded but Yahoo printed no row", "V4a", "I6"),
    (5, "The spread is 0 on 27.5% of M15 and 43.1% of H4 candles: not usable", "V7", "I3, I4"),
    (6, "Tick volume's quarterly median rises about 4x over the window", "V7", "later (features)"),
    (7, "29 gold days with no DXY row, 31 with no SPX or TNX row (US holidays)", "V8", "I6"),
    (8, "Cross-market data has no time of day: each value is known only from its market's close",
     "V0, V6, V8", "I1, I6"),
    (9, "2,241 M15 candles with no FXTM candle at the same time", "V9b", "none"),
    (10, "447 M15 candles differ from FXTM by more than 0.1% (344 at 01:00)", "V9b", "I3"),
    (11, "TNX differs from FRED on 1 date, DXY on 5; the DXY close of 5 Mar 2025 is stale", "V9b", "I5"),
    (12, "21 isolated wicks, 7 only at Tickmill; 1 opening jump given back by 84%", "V10", "I3"),
]


# ------------------------------------------------------------------- loading

def load_raw_frames():
    """name -> raw file as text. Empty cells stay "" so nothing is changed by reading."""
    return {name: pd.read_csv(FILES[name], dtype=str, keep_default_na=False) for name in FRAMES}


def server_times(df, name):
    """The time column parsed with its exact stored format."""
    fmt = MT5_TIME_FORMAT if name in MT5_FRAMES else YAHOO_DATE_FORMAT
    return pd.to_datetime(df[TIME_COL[name]], format=fmt)


# ---------------------------------------------------------------------- step

class Step:
    """Outcome of one process: what the V&V found, what was done, and every row changed."""

    def __init__(self, pid, name, from_vv, done):
        self.pid, self.name = pid, name
        self.from_vv = from_vv       # V&V findings this process acts on
        self.done = done             # what the process does, in one line
        self.summary = []            # one line per result
        self.details = []            # (label, row): every row changed, nothing cut
        self.problems = 0            # results that should not happen (I7)

    def info(self, msg):
        self.summary.append(msg)

    def problem(self, msg):
        self.problems += 1
        self.summary.append(f"PROBLEM: {msg}")

    def list_rows(self, label, items):
        self.details += [(label, x) for x in items]


# ------------------------------------------------------------------- console

def print_step(s):
    """Console view. Long row lists are cut at CONSOLE_LIMIT; the report has them all."""
    print(f"\n{s.pid}  {s.name}")
    print(f"    done: {s.done}")
    for line in s.summary:
        print(f"    - {line}")
    shown = {}
    for label, item in s.details:
        shown[label] = shown.get(label, 0) + 1
        if shown[label] <= CONSOLE_LIMIT:
            print(f"        {label}: {item}")
    for label, n in shown.items():
        if n > CONSOLE_LIMIT:
            print(f"        {label}: ... and {n - CONSOLE_LIMIT:,} more (all listed in the report)")


def standalone(run, earlier=()):
    """Entry point when one process module is run on its own: runs the earlier
    processes first (each needs the one before), prints this one, writes nothing."""
    data = load_raw_frames()
    for before in earlier:
        data, _ = before(data)
    _, step = run(data)
    print_step(step)
    print(f"\n(console only; run data/interim/scripts/run_all.py to write the files and {REPORT.name})")
