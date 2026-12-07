"""
The only file that talks to MT5 (Chapter 6). Batch 1: read-only. Batch 3: the
order functions (place a limit order, cancel it, close a position at market,
list the program's own orders and positions, read a position's deals). Every
order carries live_params.MAGIC and its order key as the MT5 comment.

Comments are kept at 27 characters or fewer, the length of a live order key
("2026-09-01 10:15:00 BULLISH"), which the real server accepted. A
31-character comment was refused by the MetaTrader5 package before it reached
the server (-2, 'Invalid "comment" argument'), although MT5 documents 31 as
the limit.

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


# ---------------------------------------------------------------- orders (Batch 3)

def _server_text(seconds):
    """An MT5 time (seconds, on the server clock like the candles) as server time text."""
    return datetime.fromtimestamp(seconds, timezone.utc).strftime(FMT)


def _filling():
    """The filling mode the symbol allows: FOK, else IOC, else RETURN."""
    flags = mt5.symbol_info(lp.SYMBOL).filling_mode
    return mt5.ORDER_FILLING_FOK if flags & 1 else mt5.ORDER_FILLING_IOC if flags & 2 else mt5.ORDER_FILLING_RETURN


def _send(request):
    """order_send; returns ok, MT5's return code and reason, and the order, deal and price of the result."""
    r = mt5.order_send(request)
    if r is None:
        return {"ok": False, "retcode": None, "reason": str(mt5.last_error()), "order": None, "deal": None, "price": None}
    return {"ok": r.retcode == mt5.TRADE_RETCODE_DONE, "retcode": r.retcode, "reason": r.comment, "order": r.order,
            "deal": r.deal, "price": r.price}


def place_limit(key, direction, entry, sl, tp, lot):
    """A buy limit (BULLISH) or sell limit (BEARISH) at entry with SL and TP, good till cancelled."""
    return _send({"action": mt5.TRADE_ACTION_PENDING, "symbol": lp.SYMBOL, "volume": float(lot),
                  "type": mt5.ORDER_TYPE_BUY_LIMIT if direction == "BULLISH" else mt5.ORDER_TYPE_SELL_LIMIT,
                  "price": float(entry), "sl": float(sl), "tp": float(tp), "magic": lp.MAGIC, "comment": key,
                  "type_time": mt5.ORDER_TIME_GTC, "type_filling": _filling()})


def cancel_order(ticket):
    """Delete a pending order."""
    return _send({"action": mt5.TRADE_ACTION_REMOVE, "order": int(ticket)})


def close_position(position_id):
    """Close a whole position at market (bid for a buy, ask for a sell). position_id: the opening order's ticket."""
    found = [p for p in (mt5.positions_get(symbol=lp.SYMBOL) or ()) if p.identifier == int(position_id)]
    if not found:
        return {"ok": False, "retcode": None, "reason": f"position not found ({mt5.last_error()})", "order": None,
                "deal": None, "price": None}
    p, tick = found[0], mt5.symbol_info_tick(lp.SYMBOL)
    buy = p.type == mt5.POSITION_TYPE_BUY
    return _send({"action": mt5.TRADE_ACTION_DEAL, "symbol": lp.SYMBOL, "volume": p.volume, "position": p.ticket,
                  "type": mt5.ORDER_TYPE_SELL if buy else mt5.ORDER_TYPE_BUY, "price": tick.bid if buy else tick.ask,
                  "deviation": lp.CLOSE_DEVIATION, "magic": lp.MAGIC, "comment": p.comment,
                  "type_time": mt5.ORDER_TIME_GTC, "type_filling": _filling()})


def my_orders_and_positions():
    """The pending orders and open positions carrying MAGIC (no others). Times are server time. A position's id
    is the ticket of the order that opened it (its MT5 identifier)."""
    orders, positions = mt5.orders_get(symbol=lp.SYMBOL), mt5.positions_get(symbol=lp.SYMBOL)
    if orders is None or positions is None:
        raise ConnectionError(f"orders_get / positions_get failed: {mt5.last_error()}")
    return {"orders": [{"ticket": o.ticket, "key": o.comment, "price": o.price_open, "sl": o.sl, "tp": o.tp,
                        "lot": o.volume_current, "placed": _server_text(o.time_setup),
                        "type": "buy limit" if o.type == mt5.ORDER_TYPE_BUY_LIMIT else "sell limit"}
                       for o in orders if o.magic == lp.MAGIC],
            "positions": [{"id": p.identifier, "key": p.comment, "price": p.price_open, "sl": p.sl, "tp": p.tp,
                           "lot": p.volume, "opened": _server_text(p.time), "profit": p.profit,
                           "type": "buy" if p.type == mt5.POSITION_TYPE_BUY else "sell"}
                          for p in positions if p.magic == lp.MAGIC]}


DEAL_REASONS = {mt5.DEAL_REASON_SL: "SL", mt5.DEAL_REASON_TP: "TP", mt5.DEAL_REASON_EXPERT: "program",
                mt5.DEAL_REASON_CLIENT: "manual (desktop)", mt5.DEAL_REASON_MOBILE: "manual (mobile)",
                mt5.DEAL_REASON_WEB: "manual (web)", mt5.DEAL_REASON_SO: "stop out"}


def position_deals(ticket):
    """The deals of the position opened by order `ticket` (on a hedging account the position id is that ticket)."""
    deals = mt5.history_deals_get(position=int(ticket))
    if deals is None:
        raise ConnectionError(f"history_deals_get failed: {mt5.last_error()}")
    return [{"deal": d.ticket, "entry": "in" if d.entry == mt5.DEAL_ENTRY_IN else "out", "time": _server_text(d.time),
             "price": d.price, "lot": d.volume, "profit": d.profit, "commission": d.commission, "swap": d.swap,
             "reason": DEAL_REASONS.get(d.reason, f"reason {d.reason}")} for d in deals]
