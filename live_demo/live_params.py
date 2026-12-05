"""
Live demo settings (Chapter 6). Live-only values; every strategy value comes
from the frozen back-test params.py, imported here and never changed.
"""

from pathlib import Path

from layer1.scripts import params  # noqa: F401  (the frozen Table 3.1 and Layer 2 values)

ROOT = Path(__file__).resolve().parents[1]

SYMBOL = "XAUUSD"               # Tickmill demo gold symbol, confirmed with find_gold_symbol()
CLOSE_DELAY_S = 10              # wait after each M15 close before fetching it
RECONNECT_WAIT_S = 30           # wait between MT5 reconnect attempts

ENV_FILE = ROOT / ".env"        # never printed, logged or committed
ENV_LOGIN, ENV_PASSWORD, ENV_SERVER = "TICKMILL_DEMO_ID", "TICKMILL_DEMO_PASSWORD", "TICKMILL_DEMO_SERVER"

STORED_M15 = ROOT / "data" / "interim" / "data_interim" / "XAUUSD_M15_20220701_20260930.csv"
LIVE_FROM_SERVER = "2026-10-01 00:00:00"     # MT5 candles from here on extend the stored history

# Scheduled trading hours of the live candles (the same idea as interim step I3). A live candle is
# dropped, logged as candle_dropped and never given to Layer 1 when it opens at 00:00-00:45 server
# time (the daily break), on a Saturday or Sunday, or at or after the close of an early-close day.
DAILY_BREAK_HOUR = 0                               # 00:00-00:45 server time
EARLY_CLOSES = [                                   # (server date, close time HH:MM server), Tickmill notices
    # Empty: Tickmill's notices for 24 Dec and 31 Dec 2026 could not be found on 3 Dec 2026 (not published
    # yet, and tickmill.com refused the connection). Add them here, for example ("2026-12-24", "21:00").
]

LOG_DIR = ROOT / "live_demo" / "logs"
REPORT_DIR = ROOT / "live_demo" / "reports"
