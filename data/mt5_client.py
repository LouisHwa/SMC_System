"""
MT5 connection and candle retrieval.

Times returned by MT5 are in BROKER SERVER time, not UTC. We keep them as
naive datetimes and treat broker time as the master clock for the whole
project, exactly as Section 3.2 specifies.
"""

from datetime import datetime, timezone
from pathlib import Path

import MetaTrader5 as mt5
import pandas as pd

CACHE = Path(__file__).resolve().parent / "cache"
CACHE.mkdir(exist_ok=True)

TIMEFRAMES = {
    "M15": mt5.TIMEFRAME_M15,
    "H1": mt5.TIMEFRAME_H1,
    "H4": mt5.TIMEFRAME_H4,
    "D1": mt5.TIMEFRAME_D1,
}


def connect():
    if not mt5.initialize():
        raise RuntimeError(f"initialize failed: {mt5.last_error()}. "
                           "Is the Tickmill terminal open and logged in?")
    return mt5.account_info()


def disconnect():
    mt5.shutdown()


def symbol_report(symbol):
    """Print the properties that every threshold in the project depends on."""
    if not mt5.symbol_select(symbol, True):
        raise RuntimeError(f"could not select {symbol}")
    info = mt5.symbol_info(symbol)
    print(f"\nSYMBOL {symbol}")
    print(f"  description   : {info.description}")
    print(f"  digits        : {info.digits}")
    print(f"  point         : {info.point}")
    print(f"  tick size     : {info.trade_tick_size}")
    print(f"  contract size : {info.trade_contract_size}")
    print(f"  spread now    : {info.spread} points")
    print(f"  min lot       : {info.volume_min}")
    print(f"  1 point in USD: {info.point}")
    print(f"  -> 500 points = {500 * info.point:.2f} USD")
    return info


def fetch(symbol, timeframe, start, end, cache=True):
    """
    Pull OHLCV between two dates. start and end are (year, month, day) in
    BROKER SERVER time, both ends inclusive.

    MT5 matches the requested clock reading directly against its server time
    bar labels; it does no timezone conversion. tzinfo=UTC is set only so
    Python does not shift a naive datetime by the PC's local offset (GMT+8)
    before handing it to MT5. It does not make the request UTC.
    """
    tf = TIMEFRAMES[timeframe]
    server_from = datetime(start[0], start[1], start[2], tzinfo=timezone.utc)
    server_to = datetime(end[0], end[1], end[2], tzinfo=timezone.utc)

    rates = mt5.copy_rates_range(symbol, tf, server_from, server_to)
    if rates is None or len(rates) == 0:
        raise RuntimeError(f"no data for {symbol} {timeframe}: {mt5.last_error()}")

    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")   # broker server time
    df = df.rename(columns={"tick_volume": "tickvol", "real_volume": "volume"})
    df = df[["time", "open", "high", "low", "close", "tickvol", "spread"]]

    if cache:
        path = CACHE / f"{symbol}_{timeframe}.csv"
        df.to_csv(path, index=False)
        print(f"  cached -> {path.name}")
    return df


def load_cached(symbol, timeframe):
    path = CACHE / f"{symbol}_{timeframe}.csv"
    df = pd.read_csv(path, parse_dates=["time"])
    return df


