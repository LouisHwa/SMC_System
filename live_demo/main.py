"""
Live demo, Batch 1 (Chapter 6): read-only MT5 connection, warm-up replay,
scheduler loop and logging. No orders are sent.

Run from the repo root with .venv active:
    python -m live_demo.main

1. Connect to the Tickmill demo account in .env (refuses any other account).
2. Warm-up: the stored interim M15 (1 Jul 2022 to 30 Sep 2026) plus the MT5 M15
   candles from 1 Oct 2026 up to the last closed one; the join is checked; H4
   is rebuilt from the M15 with the interim stage's rebuild(); Layer 1's run()
   replays the whole history silently.
3. Go-live: zones from the replay are kept in Layer 1's state but never traded.
   Only orders whose zone is confirmed after the go-live candle are tradable.
4. Loop: after every M15 close (+ CLOSE_DELAY_S), fetch every candle closed
   since the last handled one (so missed candles are caught up). A candle
   outside scheduled trading hours (00:00-00:45 server time, weekends, at or
   after an early close in live_params.EARLY_CLOSES) is logged as
   candle_dropped and never reaches Layer 1. The rest are appended, Layer 1 is
   re-run over the whole history (prefix-consistent: see
   live_demo/reports/prefix_test_report.md) and log the candle and any
   tradable order or cancel signal it produced. A candle is never processed
   twice. MT5 disconnects are logged and retried; Ctrl+C shuts down cleanly.

Logs (live_demo/logs/, git-ignored): events.jsonl (one JSON event per line,
UTC times) and live.log (one readable line per event).
"""

import json
import sys
import time
from datetime import datetime, timedelta, timezone

import pandas as pd

from data.interim.scripts.i4_rebuild_h4 import rebuild
from layer1.scripts import params
from layer1.scripts.main import run
from live_demo import live_params as lp
from live_demo import mt5_gateway as gw

FMT = "%Y-%m-%d %H:%M:%S"
M15 = timedelta(minutes=15)
ENDED = {"CANCELLED", "EXPIRED-UNFILLED"}             # Layer 1 order endings that are cancel signals


# ---------------------------------------------------------------- logging

class EventLog:
    """events.jsonl: one JSON object per line; live.log: one readable line per event."""

    def __init__(self, folder=lp.LOG_DIR):
        folder.mkdir(parents=True, exist_ok=True)
        self.jsonl, self.text = folder / "events.jsonl", folder / "live.log"

    def __call__(self, event, message="", **fields):
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z"
        with open(self.jsonl, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts_utc": ts, "event": event, **fields}, default=str) + "\n")
        line = f"{ts} {event:<20} {message}"
        with open(self.text, "a", encoding="utf-8") as f:
            f.write(line + "\n")
        print(line, flush=True)


# ---------------------------------------------------------------- pure helpers (unit-tested)

def next_m15_close(now_utc):
    """The first M15 boundary strictly after now_utc."""
    floor = now_utc.replace(minute=now_utc.minute - now_utc.minute % 15, second=0, microsecond=0)
    return floor + M15


def new_candles(fetched, last_time):
    """Rows of fetched strictly after last_time (server time text), in time order, no duplicates."""
    if fetched.empty:
        return fetched
    out = fetched[fetched["time"] > last_time].drop_duplicates("time").sort_values("time")
    return out.reset_index(drop=True)


def drop_reason(server_time, early_closes=None):
    """Why a live candle is outside scheduled trading hours, or None if it is kept."""
    early_closes = lp.EARLY_CLOSES if early_closes is None else early_closes
    t = datetime.strptime(server_time, FMT)
    if t.weekday() >= 5:
        return "weekend"
    if t.hour == lp.DAILY_BREAK_HOUR:
        return "daily break 00:00-00:45"
    for day, close in early_closes:
        if server_time[:10] == day and server_time[11:16] >= close:
            return f"at or after the early close {close}"
    return None


def join_gaps(times):
    """Every step longer than 15 minutes that is not the daily 23:45 -> 01:00 break or the weekend."""
    gaps = []
    for a, b in zip(times, times[1:]):
        ta, tb = datetime.strptime(a, FMT), datetime.strptime(b, FMT)
        if tb - ta <= M15:
            continue
        daily = a[11:16] == "23:45" and b[11:16] == "01:00" and (tb.date() - ta.date()).days == 1
        weekend = a[11:16] == "23:45" and b[11:16] == "01:00" and ta.weekday() == 4 and (tb.date() - ta.date()).days == 3
        if not (daily or weekend):
            gaps.append((a, b))
    return gaps


# ---------------------------------------------------------------- Layer 1

def layer1(history):
    """Layer 1's run() over the whole M15 history, with H4 rebuilt from it."""
    h4 = rebuild(history)
    h4[["open", "high", "low", "close"]] = h4[["open", "high", "low", "close"]].astype(float)
    rows = lambda df: list(df[["time", "open", "high", "low", "close"]].itertuples(index=False, name=None))
    m15, _, ob, orders, _ = run(rows(history), rows(h4), params)
    return m15, ob, orders


def order_fields(m15, o):
    return {"key": f"{m15.time[o.zone.k]} {o.zone.direction}", "k_time": m15.time[o.zone.k],
            "direction": o.zone.direction, "confirm_time": m15.time[o.placed], "entry": round(o.entry, 2),
            "stop_loss": round(o.stop_loss, 2), "take_profit": round(o.take_profit, 2)}


def signals(m15, orders, j, go_live):
    """Tradable orders (zone confirmed after go_live) that were placed or cancelled on candle j."""
    placed = [o for o in orders if o.placed == j and o.placed > go_live]
    cancelled = [o for o in orders if o.placed > go_live and o.end == j and o.status in ENDED]
    return placed, cancelled


# ---------------------------------------------------------------- warm-up and loop

def load_stored():
    df = pd.read_csv(lp.STORED_M15, usecols=["time", "open", "high", "low", "close", "tickvol"])
    return df.assign(time_utc=[gw.server_to_utc(datetime.strptime(t, FMT)).strftime(FMT) for t in df.time])


def drop_unscheduled(candles, log):
    """Log and remove the candles outside scheduled trading hours; they never reach Layer 1."""
    if candles.empty:                                     # (an empty list would select no columns)
        return candles
    keep = []
    for c in candles.itertuples(index=False):
        reason = drop_reason(c.time)
        if reason:
            log("candle_dropped", f"{c.time} server ({c.time_utc} UTC): {reason}", candle_time=c.time,
                candle_time_utc=c.time_utc, reason=reason)
        keep.append(reason is None)
    return candles[keep].reset_index(drop=True)


def warm_up(log):
    started = time.time()
    stored = load_stored()
    fetched = gw.get_closed_candles(gw.server_to_utc(datetime.strptime(lp.LIVE_FROM_SERVER, FMT)),
                                    datetime.now(timezone.utc))
    live = drop_unscheduled(fetched, log)
    history = pd.concat([stored, live[stored.columns]], ignore_index=True)
    times = list(history.time)
    increasing = all(a < b for a, b in zip(times, times[1:]))
    gaps = join_gaps(times)
    if not increasing or history.time.duplicated().any():
        raise RuntimeError("the joined history is not strictly increasing or has duplicate candles")
    m15, ob, orders = layer1(history)
    go_live = len(history) - 1
    runtime = time.time() - started
    active = sum(z.status == "ACTIVE" for z in ob.zones)
    pending = sum(o.status == "PENDING" for o in orders)
    log("warm_up_done", f"{len(history):,} candles ({len(stored):,} stored + {len(live):,} from MT5, "
        f"{len(fetched) - len(live)} MT5 candles dropped), {times[0]} to {times[-1]} server; join: strictly "
        f"increasing, no duplicates, {len(gaps)} gaps besides the daily break and weekends; {len(orders)} orders "
        f"replayed; {runtime:.1f} s",
        candles=len(history), stored=len(stored), from_mt5=len(live), mt5_dropped=len(fetched) - len(live),
        first=times[0], last=times[-1], join_increasing=increasing, join_duplicates=0, gaps=gaps,
        orders_replayed=len(orders), runtime_s=round(runtime, 1))
    log("go_live", f"go-live at candle {times[-1]} server: {active} active zones and {pending} pending orders from "
        "replay ignored (never traded)", go_live_candle=times[-1], go_live_candle_utc=history.time_utc.iloc[-1],
        active_zones_ignored=active, pending_orders_ignored=pending)
    last_seen = max(times[-1], fetched.time.iloc[-1]) if len(fetched) else times[-1]
    return history, go_live, last_seen


def process(history, fresh, go_live, log):
    """Append the new candles, re-run Layer 1 once, log each new candle and its signals in order."""
    start = len(history)
    history = pd.concat([history, fresh[history.columns]], ignore_index=True)
    t0 = time.time()
    m15, ob, orders = layer1(history)
    runtime = round(time.time() - t0, 1)
    for j in range(start, len(history)):
        c = history.iloc[j]
        log("candle", f"{c.time} server ({c.time_utc} UTC) O {c.open} H {c.high} L {c.low} C {c.close}",
            candle_time=c.time, candle_time_utc=c.time_utc, open=c.open, high=c.high, low=c.low, close=c.close,
            tickvol=int(c.tickvol), index=j, layer1_runtime_s=runtime)
        placed, cancelled = signals(m15, orders, j, go_live)
        for o in placed:
            f = order_fields(m15, o)
            log("layer1_order", f"{f['direction']} limit {f['entry']} SL {f['stop_loss']} TP {f['take_profit']} "
                f"(k {f['k_time']}, confirmed {f['confirm_time']})", **f)
        for o in cancelled:
            f = order_fields(m15, o)
            log("layer1_cancel", f"{f['key']}: {o.status} on {c.time}", **f, status=o.status, candle_time=c.time)
    return history


def reconnect(log, reason):
    log("mt5_disconnect", reason, reason=reason)
    attempt = 0
    while True:
        attempt += 1
        try:
            gw.shutdown()
            gw.connect()
            log("mt5_reconnect", f"reconnected after {attempt} attempt(s)", attempts=attempt)
            return
        except (ConnectionError, RuntimeError) as e:
            log("error", f"reconnect attempt {attempt} failed: {e}", where="reconnect", detail=str(e))
            time.sleep(lp.RECONNECT_WAIT_S)


def main():
    log = EventLog()
    try:
        gw.connect()
        acc, specs = gw.account_summary(), gw.symbol_specs()
        log("startup", f"symbol {lp.SYMBOL}; login matches .env: {'yes' if acc['login_matches_env'] else 'NO'}; "
            f"server {acc['server']}; balance {acc['balance']:,.2f} {acc['currency']}; leverage 1:{acc['leverage']}",
            **acc, specs=specs, c=params.c, g=params.g, B=params.B, P=params.P, E=params.E)
        history, go_live, last_seen = warm_up(log)        # last_seen: newest candle handled, kept or dropped
        while True:
            target = next_m15_close(datetime.now(timezone.utc)) + timedelta(seconds=lp.CLOSE_DELAY_S)
            time.sleep(max(0.0, (target - datetime.now(timezone.utc)).total_seconds()))
            try:
                if not gw.is_connected():
                    raise ConnectionError("terminal reports no connection to the trade server")
                fetched = gw.get_closed_candles(gw.server_to_utc(datetime.strptime(last_seen, FMT)),
                                                datetime.now(timezone.utc))
            except ConnectionError as e:
                reconnect(log, str(e))
                continue
            fresh = new_candles(fetched, last_seen)
            if fresh.empty:                               # weekends and closures: nothing new, sleep again
                continue
            last_seen = fresh.time.iloc[-1]
            kept = drop_unscheduled(fresh, log)
            if not kept.empty:
                history = process(history, kept, go_live, log)
    except KeyboardInterrupt:
        log("shutdown", "Ctrl+C: shutting down cleanly")
    except Exception as e:                                # noqa: BLE001
        log("error", f"{type(e).__name__}: {e}", where="main", detail=str(e))
        raise
    finally:
        gw.shutdown()


if __name__ == "__main__":
    sys.exit(main())
