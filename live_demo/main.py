"""
Live demo (Chapter 6), Batches 1 and 2: read-only MT5 connection, warm-up,
scheduler loop, logging and paper-mode decisions. No orders are sent.

Run from the repo root with .venv active:
    python -m live_demo.main

1. Connect to the Tickmill demo account in .env (refuses any other account).
2. Warm-up: the last WARMUP_DAYS of MT5 M15 candles, with the drop rule; H4 is
   rebuilt from the M15 with the interim stage's rebuild(); Layer 1's run()
   replays them silently. Zones from the warm-up are never traded: only orders
   whose zone is confirmed after the go-live candle are tradable.
3. Loop: after every M15 close (+ CLOSE_DELAY_S), fetch every candle closed
   since the last handled one (missed candles are caught up). A candle outside
   scheduled trading hours (00:00-00:45 server time, weekends, at or after an
   early close in live_params.EARLY_CLOSES) is logged as candle_dropped and
   never reaches Layer 1. The rest are appended, Layer 1 is re-run over the
   history (prefix-consistent: live_demo/reports/prefix_test_report.md), and
   for each new candle, in order: the candle, Layer 1's new tradable orders
   with their A, B and C decisions (paper mode, from Yahoo cross-market data),
   cancel signals, Layer 1's simulated fills, and final outcomes (TP, SL or
   max_hold, with R, by the labelling rule with the 8-point spread). A candle
   is never processed twice. MT5 disconnects are logged and retried; Ctrl+C
   shuts down cleanly.

Logs (live_demo/logs/, git-ignored): events.jsonl (one JSON event per line,
UTC times) and live.log (one readable line per event).
"""

import json
import sys
import time
from datetime import datetime, timedelta, timezone

import pandas as pd

from backtest.simulate import r_multiple
from data.interim.scripts.i4_rebuild_h4 import rebuild
from layer1.scripts import params
from layer1.scripts.main import run
from layer2.labelling.algo3_6_triple_barrier import VERTICAL, label_order
from live_demo import features
from live_demo import live_params as lp
from live_demo import mt5_gateway as gw
from live_demo.filter import Filters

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


# ---------------------------------------------------------------- Layer 1

def layer1(history):
    """Layer 1's run() over the M15 history, with H4 rebuilt from it."""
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


# ---------------------------------------------------------------- paper mode

class Paper:
    """Decisions, fills and outcomes of the tradable orders. macro(confirm_time) gives the cross-market series."""

    def __init__(self, filters, macro):
        self.filters, self.macro, self.exited = filters, macro, set()

    def decide(self, history, m15, o, brk, log):
        """Any failure (Yahoo, features, models) logs an error and the order gets no decision; the loop goes on."""
        f = order_fields(m15, o)
        try:
            series = self.macro(f["confirm_time"])
            feat = features.order_features(history, m15, o.zone, brk, f["key"], series, self.filters.norm)
            if feat is None:
                raise ValueError("not enough history for the features")
            d = self.filters.decide(feat)
            macro = features.last_closes(series, f["confirm_time"])
        except Exception as e:                            # noqa: BLE001
            log("error", f"{f['key']}: no decision ({type(e).__name__}: {e})", where="decision", key=f["key"],
                detail=f"{type(e).__name__}: {e}")
            return
        log("decision", f"{f['key']}: A {d['A']}, B {d['B']} (P {d['p_b_decimal']:.4f}), C {d['C']} "
            f"(P {d['p_c']:.4f}); counts: {d['counts']} -> {d['decision']}; macro last closes "
            + ", ".join(f"{c.upper()} {v[1]} ({v[0]})" for c, v in macro.items()),
            **f, **d, macro_last_close={c: {"date": v[0], "close": v[1]} for c, v in macro.items()})

    def outcomes(self, history, m15, orders, go_live):
        """{candle index: [(order, label, exit, R)]} of the tradable filled orders whose outcome is now final."""
        high, low, close = list(history.high), list(history.low), list(history.close)
        spread = lp.SPREAD_POINTS * params.POINT
        out = {}
        for o in orders:
            f = order_fields(m15, o)
            if o.placed <= go_live or o.status != "FILLED" or f["key"] in self.exited:
                continue
            label, reason, k, _, cut = label_order(high, low, close, o.end, o.zone.direction, f["entry"],
                                                   f["stop_loss"], f["take_profit"], spread, params.MAX_HOLD)
            if reason != VERTICAL or not cut:             # final: a barrier hit, or MAX_HOLD candles held
                r = r_multiple(reason, o.zone.direction, f["entry"], f["stop_loss"], close[k], spread)
                out.setdefault(k, []).append((o, label, "max_hold" if reason == VERTICAL else reason, r))
        return out


# ---------------------------------------------------------------- warm-up and processing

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


def warm_up(log, fetched):
    """fetched: the warm-up candles (time, time_utc, open, high, low, close, tickvol)."""
    started = time.time()
    history = drop_unscheduled(fetched, log)
    m15, ob, orders = layer1(history)
    go_live = len(history) - 1
    runtime = time.time() - started
    active = sum(z.status == "ACTIVE" for z in ob.zones)
    pending = sum(o.status == "PENDING" for o in orders)
    first, last = history.time.iloc[0], history.time.iloc[-1]
    log("warm_up_done", f"{len(history):,} candles kept ({len(fetched) - len(history)} dropped), {first} to {last} "
        f"server; {len(orders)} orders replayed; {runtime:.1f} s", candles=len(history),
        dropped=len(fetched) - len(history), first=first, last=last, orders_replayed=len(orders),
        runtime_s=round(runtime, 1))
    log("go_live", f"go-live at candle {last} server: {active} active zones and {pending} pending orders from "
        "warm-up ignored (never traded)", go_live_candle=last, go_live_candle_utc=history.time_utc.iloc[-1],
        active_zones_ignored=active, pending_orders_ignored=pending)
    last_seen = fetched.time.iloc[-1] if len(fetched) else last
    return history, go_live, last_seen


def process(history, fresh, go_live, log, paper):
    """Append the new candles, re-run Layer 1 once, log each new candle and what happened on it, in order."""
    start = len(history)
    history = pd.concat([history, fresh[history.columns]], ignore_index=True)
    t0 = time.time()
    m15, ob, orders = layer1(history)
    runtime = round(time.time() - t0, 1)
    breaks = {b["index"]: b for b in m15.breaks}
    exits = paper.outcomes(history, m15, orders, go_live)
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
            paper.decide(history, m15, o, breaks[o.zone.break_index], log)
        for o in cancelled:
            f = order_fields(m15, o)
            log("layer1_cancel", f"{f['key']}: {o.status} on {c.time}", **f, status=o.status, candle_time=c.time)
        for o in orders:
            if o.placed > go_live and o.status == "FILLED" and o.end == j:
                f = order_fields(m15, o)
                log("layer1_fill", f"{f['key']}: filled at {f['entry']} on {c.time}", **f, fill_time=c.time)
        for o, label, reason, r in exits.get(j, []):
            f = order_fields(m15, o)
            paper.exited.add(f["key"])
            log("layer1_exit", f"{f['key']}: {reason} on {c.time}, label {label}, R {r:+.2f}", **f,
                exit=reason, label=label, r_multiple=round(r, 4), close_time=c.time, fill_time=m15.time[o.end])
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
            f"server {acc['server']}; balance {acc['balance']:,.2f} {acc['currency']}; leverage 1:{acc['leverage']}; "
            f"filter that counts: {lp.FILTER} (paper mode)", **acc, specs=specs, filter=lp.FILTER,
            c=params.c, g=params.g, B=params.B, P=params.P, E=params.E)
        paper = Paper(Filters(), lambda confirm_time: features.fetch_macro())
        # warm-up from 00:00 server time WARMUP_DAYS ago, so Layer 1's first day (rule S4) is a whole day
        start = (gw.server_now() - timedelta(days=lp.WARMUP_DAYS)).replace(hour=0, minute=0, second=0, microsecond=0)
        history, go_live, last_seen = warm_up(log, gw.get_closed_candles(gw.server_to_utc(start), datetime.now(timezone.utc)))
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
                history = process(history, kept, go_live, log, paper)
    except KeyboardInterrupt:
        log("shutdown", "Ctrl+C: shutting down cleanly")
    except Exception as e:                                # noqa: BLE001
        log("error", f"{type(e).__name__}: {e}", where="main", detail=str(e))
        raise
    finally:
        gw.shutdown()


if __name__ == "__main__":
    sys.exit(main())
