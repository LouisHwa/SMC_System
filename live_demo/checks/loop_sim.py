"""
Loop simulation (Batch 1): the real main() and the real Layer 1, with the MT5
gateway replaced by a scripted fake (no MT5 contact) and the clock's sleep
replaced, to show the paths a short live run cannot produce on demand:

    loop 1: the terminal reports no connection -> mt5_disconnect, reconnect, mt5_reconnect
    loop 2: a catch-up batch of 3 closed candles: 2026-10-01 00:15 (daily break, dropped),
            01:00 and 01:15 (processed in order)
    loop 3: the same batch again -> nothing processed (no candle twice)
    loop 4: Ctrl+C (KeyboardInterrupt during the sleep) -> shutdown

The warm-up gets one month of stored candles (31 Aug to 30 Sep 2026) in place of MT5, and the
cross-market data comes from the stored interim series in place of Yahoo.
Logs go to a temporary folder, not live_demo/logs/.

Run from the repo root with .venv active:
    python -m live_demo.checks.loop_sim

Expected (fixed before the first run): startup, warm_up_done, go_live, mt5_disconnect,
mt5_reconnect, candle_dropped (00:15), candle (01:00), candle (01:15), shutdown;
exactly 2 candle events. Writes live_demo/reports/loop_sim_report.md.
"""

import json
import sys
import tempfile
import time
import types
from datetime import datetime
from pathlib import Path

import pandas as pd

from live_demo import live_params as lp
from live_demo import main as m
from live_demo import mt5_gateway as real_gw

REPORT = lp.REPORT_DIR / "loop_sim_report.md"
EXPECTED = ["startup", "warm_up_done", "go_live", "mt5_disconnect", "mt5_reconnect", "candle_dropped",
            "candle", "candle", "shutdown"]
BATCH = ["2026-10-01 00:15:00", "2026-10-01 01:00:00", "2026-10-01 01:15:00"]


DATA = lp.ROOT / "data" / "interim" / "data_interim"


def warm_month():
    m = pd.read_csv(DATA / "XAUUSD_M15_20220701_20260930.csv", usecols=["time", "open", "high", "low", "close", "tickvol"])
    m = m[m.time >= "2026-08-31"].reset_index(drop=True)
    m.insert(1, "time_utc", [real_gw.server_to_utc(datetime.strptime(t, "%Y-%m-%d %H:%M:%S")).strftime("%Y-%m-%d %H:%M:%S")
                             for t in m.time])
    return m


def stored_series():
    return [list(pd.read_csv(DATA / f"{c}_D1_20220701_20260930.csv", usecols=["Date", "available_from", "Close"])
                 .itertuples(index=False, name=None)) for c in ("DXY", "SPX", "TNX")]


def fake_gateway():
    calls = {"fetch": 0, "connected": 0}

    def get_closed_candles(from_utc, to_utc):
        calls["fetch"] += 1
        if calls["fetch"] == 1:                               # warm-up: one month of stored candles
            return warm_month()
        return pd.DataFrame({"time": BATCH,
                             "time_utc": [real_gw.server_to_utc(datetime.strptime(t, "%Y-%m-%d %H:%M:%S")).strftime("%Y-%m-%d %H:%M:%S") for t in BATCH],
                             "open": [4158.13, 4159.00, 4161.20], "high": [4158.50, 4162.40, 4163.10],
                             "low": [4157.90, 4157.10, 4159.80], "close": [4158.20, 4161.20, 4162.00],
                             "tickvol": [12, 1500, 1400]})

    def is_connected():
        calls["connected"] += 1
        return calls["connected"] != 1                        # loop 1: disconnected

    return types.SimpleNamespace(
        connect=lambda: None, shutdown=lambda: None, is_connected=is_connected,
        account_summary=lambda: {"login_matches_env": True, "server": "SIMULATED", "balance": 10000.0,
                                 "currency": "USD", "leverage": 1000},
        symbol_specs=lambda: {"symbol": "XAUUSD", "digits": 2}, get_closed_candles=get_closed_candles,
        server_to_utc=real_gw.server_to_utc)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    folder = Path(tempfile.mkdtemp(prefix="loop_sim_"))
    sleeps = {"n": 0}

    def sleep(_seconds):
        sleeps["n"] += 1
        if sleeps["n"] == 4:                                  # loop 4: Ctrl+C
            raise KeyboardInterrupt

    original_log = m.EventLog
    m.gw = fake_gateway()
    series = stored_series()
    m.features.fetch_macro = lambda: series                  # no Yahoo call in the simulation
    m.time = types.SimpleNamespace(time=time.time, sleep=sleep)
    m.EventLog = lambda: original_log(folder)
    m.main()

    events = [json.loads(line) for line in open(folder / "events.jsonl", encoding="utf-8")]
    names = [e["event"] for e in events]
    candles = [e["candle_time"] for e in events if e["event"] == "candle"]
    ok = names == EXPECTED and candles == BATCH[1:]
    print(f"\nevents: {names}\n{'PASS' if ok else 'FAIL'}: expected {EXPECTED}")
    lines = [
        "# Live demo: Loop Simulation", "",
        "Written by `live_demo/checks/loop_sim.py`: the real `main()` and Layer 1 with a scripted fake MT5 gateway "
        "(no MT5 contact). Loop 1: disconnected; loop 2: a batch of 3 closed candles, one in the daily break; "
        "loop 3: the same batch again; loop 4: Ctrl+C.", "",
        f"**Result: {'PASS' if ok else 'FAIL'}.** Expected events: {', '.join(EXPECTED)}. "
        f"Candle events: {', '.join(candles)} (each once).", "",
        "| # | Time (UTC) | Event | Fields |", "|---|---|---|---|",
        *[f"| {i} | {e['ts_utc']} | {e['event']} | "
          + ", ".join(f"{k}={v}" for k, v in e.items() if k not in ("ts_utc", "event", "specs", "gaps")) + " |"
          for i, e in enumerate(events, 1)], "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
