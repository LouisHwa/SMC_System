"""
The only file that talks to MT5 (Chapter 6). Batch 1: read-only.

Clock: the broker's server time is New York + 7 hours (check V6; SERVER_SHIFT
in data/interim/scripts/common.py), so it follows the US daylight-saving dates:
GMT+3 from the second Sunday of March to the first Sunday of November, GMT+2
otherwise. The stored data and Layer 1 run on server time; every candle here
keeps its server time and also gets its UTC time. MT5 reads a requested time
as server time with no conversion, so requests are converted from UTC first.

The .env values are only passed to MT5; they are never printed or logged.
"""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import MetaTrader5 as mt5
import pandas as pd
from dotenv import dotenv_values

from data.interim.scripts.common import SERVER_SHIFT
from live_demo import live_params as lp

NY = ZoneInfo("America/New_York")
SHIFT = SERVER_SHIFT.to_pytimedelta()
M15 = timedelta(minutes=15)
FMT = "%Y-%m-%d %H:%M:%S"


# ---------------------------------------------------------------- clock

def server_to_utc(server):
    """Naive server time -> aware UTC. Server - 7 h is New York local time."""
    return (server - SHIFT).replace(tzinfo=NY, fold=0).astimezone(timezone.utc)


def utc_to_server(utc):
    """Aware UTC -> naive server time."""
    return utc.astimezone(NY).replace(tzinfo=None) + SHIFT


def server_now():
    return utc_to_server(datetime.now(timezone.utc))


def closed_only(candles, now_server):
    """Keep the candles that have closed (open + 15 min at or before now)."""
    return candles[pd.to_datetime(candles["time"]) + M15 <= now_server].reset_index(drop=True)


# ---------------------------------------------------------------- connection

def _env():
    env = dotenv_values(lp.ENV_FILE)
    missing = [k for k in (lp.ENV_LOGIN, lp.ENV_PASSWORD, lp.ENV_SERVER) if not env.get(k)]
    if missing:
        raise RuntimeError(f".env has no value for {', '.join(missing)}")      # key names only
    return env


def connect():
    """Log in with the .env values; refuse anything but the Tickmill demo account in .env."""
    env = _env()
    if not mt5.initialize(login=int(env[lp.ENV_LOGIN]), password=env[lp.ENV_PASSWORD], server=env[lp.ENV_SERVER]):
        raise ConnectionError(f"MT5 initialize failed: {mt5.last_error()}")
    acc = mt5.account_info()
    if acc is None or acc.login != int(env[lp.ENV_LOGIN]) or acc.server != env[lp.ENV_SERVER] \
            or acc.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
        mt5.shutdown()
        raise RuntimeError("the connected account is not the Tickmill demo account in .env (login, server or demo check)")
    if not mt5.symbol_select(lp.SYMBOL, True):
        raise RuntimeError(f"could not select {lp.SYMBOL}: {mt5.last_error()}")


def shutdown():
    mt5.shutdown()


def is_connected():
    info = mt5.terminal_info()
    return info is not None and info.connected


def account_summary():
    """Server, balance, currency, leverage; the login only as a match against .env, never the number."""
    acc = mt5.account_info()
    if acc is None:
        raise ConnectionError(f"account_info failed: {mt5.last_error()}")
    return {"login_matches_env": acc.login == int(_env()[lp.ENV_LOGIN]), "server": acc.server,
            "balance": acc.balance, "currency": acc.currency, "leverage": acc.leverage}


def find_gold_symbol():
    """Every symbol name on the server that contains XAU."""
    return sorted(s.name for s in (mt5.symbols_get("*XAU*") or ()))


def symbol_specs():
    s = mt5.symbol_info(lp.SYMBOL)
    if s is None:
        raise ConnectionError(f"symbol_info failed: {mt5.last_error()}")
    return {"symbol": s.name, "digits": s.digits, "point": s.point, "tick_size": s.trade_tick_size,
            "tick_value": s.trade_tick_value, "min_lot": s.volume_min, "lot_step": s.volume_step,
            "stops_level": s.trade_stops_level}


# ---------------------------------------------------------------- candles

def get_closed_candles(from_utc, to_utc):
    """M15 candles whose open time lies in [from_utc, to_utc] and that have closed.

    Returns a DataFrame: time (server, the Layer 1 clock), time_utc, open, high, low, close, tickvol.
    Raises ConnectionError when MT5 does not answer.
    """
    now = server_now()
    start, end = utc_to_server(from_utc), min(utc_to_server(to_utc), now)
    cols = ["time", "time_utc", "open", "high", "low", "close", "tickvol"]
    if end < start:
        return pd.DataFrame(columns=cols)
    # tzinfo=UTC only stops Python shifting a naive time by the PC's own offset; MT5 reads it as server time
    rates = mt5.copy_rates_range(lp.SYMBOL, mt5.TIMEFRAME_M15, start.replace(tzinfo=timezone.utc),
                                 end.replace(tzinfo=timezone.utc))
    if rates is None:
        raise ConnectionError(f"copy_rates_range failed: {mt5.last_error()}")
    if len(rates) == 0:
        return pd.DataFrame(columns=cols)
    digits = mt5.symbol_info(lp.SYMBOL).digits
    df = pd.DataFrame(rates)
    t = pd.to_datetime(df["time"], unit="s")                      # server clock
    out = pd.DataFrame({"time": t.dt.strftime(FMT),
                        "time_utc": [server_to_utc(x.to_pydatetime()).strftime(FMT) for x in t],
                        **{c: df[c].round(digits) for c in ("open", "high", "low", "close")},
                        "tickvol": df["tick_volume"].astype(int)})
    return closed_only(out, now)
