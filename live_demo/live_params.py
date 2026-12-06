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
WARMUP_DAYS = 31                # warm-up: the last month of MT5 M15 candles, replayed through Layer 1

ENV_FILE = ROOT / ".env"        # never printed, logged or committed
ENV_LOGIN, ENV_PASSWORD, ENV_SERVER = "TICKMILL_DEMO_ID", "TICKMILL_DEMO_PASSWORD", "TICKMILL_DEMO_SERVER"

# Scheduled trading hours of the live candles (the same idea as interim step I3). A live candle is
# dropped, logged as candle_dropped and never given to Layer 1 when it opens at 00:00-00:45 server
# time (the daily break), on a Saturday or Sunday, or at or after the close of an early-close day.
DAILY_BREAK_HOUR = 0                               # 00:00-00:45 server time
EARLY_CLOSES = [                                   # (server date, close time HH:MM server)
    # PROVISIONAL: Tickmill's 2026 notices were not found. Times taken from the same days in 2024 and
    # 2025 (last candles 20:30 and 21:45). Replace them with the notices' times once published.
    ("2026-12-24", "20:45"),
    ("2026-12-31", "22:00"),
]

# Decisions (Batch 2): every order gets the A, B and C decisions; only FILTER counts.
FILTER = "bilstm"               # "all" (A), "naive_bayes" (B) or "bilstm" (C)
SPREAD_POINTS = params.SPREAD_POINTS    # 8 points, the labelling rule's spread

# Real orders on the Tickmill demo (Batch 3). "paper": decisions only, nothing is sent to MT5.
# "live": the orders FILTER accepts are placed on MT5 and managed until they end.
MODE = "live"                   # "live" or "paper"
MAGIC = 260001                  # carried by every order of this program; the order key goes in the MT5 comment
RISK_FRACTION = 0.01            # lot = 1% of the balance / the SL loss of one lot, rounded down to the lot step
CLOSE_DEVIATION = 20            # points of slippage allowed when closing at market (max_hold)
DECISION_TRIES = 3              # a failing decision (Yahoo or any other error) is tried 3 times,
RETRY_WAIT_S = 60               # 1 minute apart, then that order is skipped

# Cross-market data from Yahoo, the training tickers and download setting (data/raw/scripts/pull_raw_data.py)
YAHOO_TICKERS = {"dxy": "DX-Y.NYB", "spx": "^GSPC", "tnx": "^TNX"}
YAHOO_AUTO_ADJUST = False
MACRO_LOOKBACK_DAYS = 60        # calendar days fetched per order (21 closes are needed)

LOG_DIR = ROOT / "live_demo" / "logs"
REPORT_DIR = ROOT / "live_demo" / "reports"
