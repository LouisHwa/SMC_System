"""
Live demo (Chapter 6), Batches 1 to 3: MT5 connection, warm-up, scheduler
loop, logging, decisions and (live_params.MODE = "live") real orders on the
Tickmill demo. In "paper" mode no order is sent.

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
   with their A, B and C decisions (from Yahoo cross-market data),
   cancel signals, Layer 1's simulated fills, and final outcomes (TP, SL or
   max_hold, with R, by the labelling rule with the 8-point spread). A candle
   is never processed twice. MT5 disconnects are logged and retried; Ctrl+C
   shuts down cleanly. A failing decision is tried DECISION_TRIES times,
   RETRY_WAIT_S apart, then that order is skipped (order_skipped).
4. Live mode (class Trader): an order the counting filter accepts is sized
   (RISK_FRACTION of the balance / the SL loss of one lot, rounded down to the
   lot step; below the minimum lot: order_skipped) and placed as a pending
   limit order with SL and TP, MAGIC and its order key as the comment
   (order_sent; a refusal is order_rejected). Every batch of candles: MT5 fills
   and closes since the last batch (mt5_fill, mt5_close with SL, TP or
   max_hold), a Layer 1 cancel or expiry deletes the pending order
   (order_cancelled), so does Layer 1's own exit (layer1_exit) when MT5 never
   filled it, and a position held MAX_HOLD candles (the fill candle is
   candle 1) is closed at market. After a restart's warm-up, the program's
   orders and positions on MT5 (found by MAGIC) are taken over
   (mt5_recovered): a match with a Layer 1 order keeps its cancels and exit
   even though it was placed before the new go-live; a position with no
   match keeps its SL and TP and its max_hold (mt5_unmatched); a pending
   order with no match is deleted.

Logs (live_demo/logs/, git-ignored): events.jsonl (one JSON event per line,
UTC times) and live.log (one readable line per event).
"""

import json
import math
import sys
import time
from datetime import datetime, timedelta, timezone

import pandas as pd

from backtest.simulate import r_multiple
from data.interim.scripts.i4_rebuild_h4 import rebuild
from layer1.scripts import params
from layer1.scripts.algo3_5_orders import FILLED, PENDING
from layer1.scripts.main import run
from layer2.labelling.algo3_6_triple_barrier import VERTICAL, label_order
from live_demo import features
from live_demo import live_params as lp
from live_demo import mt5_gateway as gw
from live_demo.filter import ACCEPT, Filters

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


def tradable(m15, o, go_live, recovered=()):
    """An order the program follows: zone confirmed after go_live, or taken over from MT5 after a restart."""
    return o.placed > go_live or order_fields(m15, o)["key"] in recovered


def signals(m15, orders, j, go_live, recovered=()):
    """Orders placed on candle j (zone confirmed after go_live), and tradable orders cancelled or expired on it."""
    placed = [o for o in orders if o.placed == j and o.placed > go_live]
    cancelled = [o for o in orders if o.end == j and o.status in ENDED and tradable(m15, o, go_live, recovered)]
    return placed, cancelled


def lot_size(balance, entry, stop_loss, specs):
    """(lot, unrounded lot): RISK_FRACTION of the balance / the SL loss of one lot (from tick size and tick
    value), rounded down to the lot step. lot is None below the minimum lot."""
    loss_per_lot = abs(entry - stop_loss) / specs["tick_size"] * specs["tick_value"]
    raw = lp.RISK_FRACTION * balance / loss_per_lot
    lot = round(math.floor(raw / specs["lot_step"] + 1e-9) * specs["lot_step"], 8)   # 1e-9: 0.2 stays 0.2
    return (lot if lot >= specs["min_lot"] else None), raw


def candle_of(server_time):
    """The open time of the M15 candle a server time falls in."""
    return server_time[:14] + f"{int(server_time[14:16]) // 15 * 15:02d}:00"


# ---------------------------------------------------------------- paper mode

class Paper:
    """Decisions, fills and outcomes of the tradable orders. macro(confirm_time) gives the cross-market series.
    recovered: keys of orders taken over from MT5 after a restart (live mode only; empty in paper mode)."""

    def __init__(self, filters, macro):
        self.filters, self.macro, self.exited, self.recovered = filters, macro, set(), set()

    def decide(self, history, m15, o, brk, log):
        """The decision dict, or None. Any failure (Yahoo, features, models) logs an error and is tried again
        RETRY_WAIT_S later; after DECISION_TRIES failures the order is skipped. The loop goes on."""
        f, tries = order_fields(m15, o), lp.DECISION_TRIES
        for attempt in range(1, tries + 1):
            try:
                series = self.macro(f["confirm_time"])
                feat = features.order_features(history, m15, o.zone, brk, f["key"], series, self.filters.norm)
                if feat is None:
                    raise ValueError("not enough history for the features")
                d = self.filters.decide(feat)
                macro = features.last_closes(series, f["confirm_time"])
                break
            except Exception as e:                        # noqa: BLE001
                log("error", f"{f['key']}: decision attempt {attempt} of {tries} failed ({type(e).__name__}: {e})",
                    where="decision", key=f["key"], attempt=attempt, detail=f"{type(e).__name__}: {e}")
                if attempt < tries:
                    time.sleep(lp.RETRY_WAIT_S)
        else:
            log("order_skipped", f"{f['key']}: no decision after {tries} attempts; order skipped", **f,
                reason=f"decision failed {tries} times")
            return None
        log("decision", f"{f['key']}: A {d['A']}, B {d['B']} (P {d['p_b_decimal']:.4f}), C {d['C']} "
            f"(P {d['p_c']:.4f}); counts: {d['counts']} -> {d['decision']}; macro last closes "
            + ", ".join(f"{c.upper()} {v[1]} ({v[0]})" for c, v in macro.items()),
            **f, **d, macro_last_close={c: {"date": v[0], "close": v[1]} for c, v in macro.items()})
        return d

    def outcomes(self, history, m15, orders, go_live):
        """{candle index: [(order, label, exit, R)]} of the tradable filled orders whose outcome is now final."""
        high, low, close = list(history.high), list(history.low), list(history.close)
        spread = lp.SPREAD_POINTS * params.POINT
        out = {}
        for o in orders:
            f = order_fields(m15, o)
            if o.status != FILLED or f["key"] in self.exited or not tradable(m15, o, go_live, self.recovered):
                continue
            label, reason, k, _, cut = label_order(high, low, close, o.end, o.zone.direction, f["entry"],
                                                   f["stop_loss"], f["take_profit"], spread, params.MAX_HOLD)
            if reason != VERTICAL or not cut:             # final: a barrier hit, or MAX_HOLD candles held
                r = r_multiple(reason, o.zone.direction, f["entry"], f["stop_loss"], close[k], spread)
                out.setdefault(k, []).append((o, label, "max_hold" if reason == VERTICAL else reason, r))
        return out

    # live-mode steps (class Trader); in paper mode nothing is sent to MT5
    def sync(self, history, log):
        pass

    def cancel(self, key, reason, log):
        pass

    def max_hold(self, history, log):
        pass


# ---------------------------------------------------------------- live mode: real orders on the MT5 demo

class Trader(Paper):
    """The accepted orders become pending limit orders on the MT5 demo and are followed until they end.
    tracked: {key: ticket (the order's, also its position id), state ("pending" or "open"), lot, entry,
    matched (to a Layer 1 order), and once filled fill_price and fill_candle; cancel: why it is to be deleted}."""

    def __init__(self, filters, macro):
        super().__init__(filters, macro)
        self.tracked = {}

    def decide(self, history, m15, o, brk, log):
        d = super().decide(history, m15, o, brk, log)
        if d is not None and d["decision"] == ACCEPT:
            self.place(order_fields(m15, o), o.status, log)
        return d

    def place(self, f, status, log):
        key = f["key"]
        if status != PENDING:                             # a catch-up batch only: Layer 1 already ended the order
            log("order_skipped", f"{key}: Layer 1 order already {status} (catch-up); not placed", **f,
                reason=f"Layer 1 order already {status}")
            return
        try:
            balance, specs = gw.account_summary()["balance"], gw.symbol_specs()
            lot, raw = lot_size(balance, f["entry"], f["stop_loss"], specs)
            if lot is None:
                log("order_skipped", f"{key}: lot {raw:.4f} is below the minimum {specs['min_lot']}; not placed", **f,
                    reason="lot below the minimum", balance=balance, lot_unrounded=round(raw, 6))
                return
            r = gw.place_limit(key, f["direction"], f["entry"], f["stop_loss"], f["take_profit"], lot)
        except Exception as e:                            # noqa: BLE001
            log("error", f"{key}: order not placed ({type(e).__name__}: {e})", where="place", key=key,
                detail=f"{type(e).__name__}: {e}")
            return
        side = "buy" if f["direction"] == "BULLISH" else "sell"
        if not r["ok"]:
            log("order_rejected", f"{key}: MT5 refused the {side} limit: {r['retcode']} {r['reason']}", **f,
                action="place", lot=lot, retcode=r["retcode"], reason=r["reason"])
            return
        self.tracked[key] = {"ticket": r["order"], "state": "pending", "lot": lot, "entry": f["entry"], "matched": True}
        log("order_sent", f"{key}: {side} limit {lot} lot at {f['entry']} SL {f['stop_loss']} TP {f['take_profit']} "
            f"(ticket {r['order']}; balance {balance:,.2f}, risk {lp.RISK_FRACTION:.0%})", **f, ticket=r["order"],
            lot=lot, lot_unrounded=round(raw, 6), balance=balance)

    def cancel(self, key, reason, log):
        """Delete the program's pending MT5 order for key, if it has one. A refused delete is tried every batch."""
        t = self.tracked.get(key)
        if t is None or t["state"] != "pending":
            return
        t["cancel"] = reason
        self._try_cancel(key, log)

    def _try_cancel(self, key, log):
        t = self.tracked[key]
        try:
            r = gw.cancel_order(t["ticket"])
        except Exception as e:                            # noqa: BLE001
            log("error", f"{key}: delete failed ({type(e).__name__}: {e}); tried again next batch", where="cancel",
                key=key, detail=f"{type(e).__name__}: {e}")
            return
        if not r["ok"]:
            log("order_rejected", f"{key}: MT5 refused to delete order {t['ticket']}: {r['retcode']} {r['reason']} "
                "(checked again next batch)", key=key, action="cancel", ticket=t["ticket"], retcode=r["retcode"],
                reason=r["reason"])
            return
        del self.tracked[key]
        log("order_cancelled", f"{key}: pending order {t['ticket']} deleted ({t['cancel']})", key=key,
            ticket=t["ticket"], reason=t["cancel"])

    def sync(self, history, log):
        """MT5 fills and closes since the last batch; deletes MT5 refused earlier are tried again. A pending order
        no longer listed has filled if it is an open position (price and time from the position) or has an "in"
        deal; only when it is neither is it gone without a fill."""
        try:
            mine = gw.my_orders_and_positions()
            pending, positions = {o["ticket"] for o in mine["orders"]}, {p["id"]: p for p in mine["positions"]}
            open_ = set(positions)
            for key, t in list(self.tracked.items()):
                if t["state"] == "pending" and t["ticket"] not in pending:
                    p = positions.get(t["ticket"])                # an open position: it filled, even if its
                    if p is not None:                             # deal is not in the history yet
                        fill = {"price": p["price"], "time": p["opened"], "lot": p["lot"]}
                    else:
                        fill = next((d for d in gw.position_deals(t["ticket"]) if d["entry"] == "in"), None)
                    if fill is None:
                        del self.tracked[key]
                        log("order_cancelled", f"{key}: pending order {t['ticket']} is gone from MT5 without a fill "
                            "(not deleted by the program)", key=key, ticket=t["ticket"],
                            reason="gone from MT5 without a fill")
                        continue
                    t.update(state="open", fill_price=fill["price"], fill_candle=candle_of(fill["time"]))
                    log("mt5_fill", f"{key}: filled at {fill['price']} on {fill['time']} server ({fill['lot']} lot; "
                        f"Layer 1 entry {t['entry']})", key=key, ticket=t["ticket"], fill_price=fill["price"],
                        fill_time=fill["time"], fill_candle=t["fill_candle"], lot=fill["lot"], entry=t["entry"])
                if t["state"] == "open" and t["ticket"] not in open_:
                    out = [d for d in gw.position_deals(t["ticket"]) if d["entry"] == "out"]
                    if out:
                        self._closed(key, t, out[-1], log)
                elif t["state"] == "pending" and t.get("cancel"):
                    self._try_cancel(key, log)
        except Exception as e:                            # noqa: BLE001
            log("error", f"MT5 sync failed ({type(e).__name__}: {e}); tried again next batch", where="mt5_sync",
                detail=f"{type(e).__name__}: {e}")

    def _closed(self, key, t, deal, log, **extra):
        exit_ = "max_hold" if deal["reason"] == "program" else deal["reason"]   # the program closes only at max_hold
        del self.tracked[key]
        log("mt5_close", f"{key}: closed by {exit_} at {deal['price']} on {deal['time']} server, profit "
            f"{deal['profit']:+.2f}", key=key, ticket=t["ticket"], exit=exit_, close_price=deal["price"],
            close_time=deal["time"], profit=deal["profit"], commission=deal["commission"], swap=deal["swap"],
            lot=deal["lot"], fill_price=t.get("fill_price"), fill_candle=t.get("fill_candle"), matched=t["matched"],
            **extra)

    def max_hold(self, history, log):
        """Close at market every position held MAX_HOLD candles (the fill candle is candle 1)."""
        for key, t in list(self.tracked.items()):
            if t["state"] != "open":
                continue
            held = int((history.time >= t["fill_candle"]).sum())
            if held < params.MAX_HOLD:
                continue
            try:
                r = gw.close_position(t["ticket"])
                if not r["ok"]:
                    log("order_rejected", f"{key}: MT5 refused the max_hold close: {r['retcode']} {r['reason']} "
                        "(tried again next batch)", key=key, action="close", ticket=t["ticket"],
                        retcode=r["retcode"], reason=r["reason"], candles_held=held)
                    continue
                out = [d for d in gw.position_deals(t["ticket"]) if d["entry"] == "out"]
            except Exception as e:                        # noqa: BLE001
                log("error", f"{key}: max_hold close failed ({type(e).__name__}: {e}); tried again next batch",
                    where="max_hold", key=key, detail=f"{type(e).__name__}: {e}")
                continue
            if out:                                       # otherwise the next sync logs the close
                self._closed(key, t, out[-1], log, candles_held=held)

    def recover(self, history, go_live, log):
        """After a restart's warm-up: take over the program's pending orders and open positions on MT5."""
        m15, _, orders = layer1(history)
        by_key = {order_fields(m15, o)["key"]: o for o in orders}
        mine = gw.my_orders_and_positions()
        for p in mine["orders"]:
            key, o = p["key"], by_key.get(p["key"])
            self.tracked[key] = {"ticket": p["ticket"], "state": "pending", "lot": p["lot"], "entry": p["price"],
                                 "matched": o is not None}
            log("mt5_recovered", f"{key}: pending {p['type']} {p['lot']} lot at {p['price']} SL {p['sl']} TP {p['tp']} "
                f"(ticket {p['ticket']}, placed {p['placed']} server); Layer 1 match: "
                f"{'yes, ' + o.status if o else 'no'}", key=key, kind="pending order", ticket=p["ticket"],
                entry=p["price"], stop_loss=p["sl"], take_profit=p["tp"], lot=p["lot"], placed=p["placed"],
                matched=o is not None, layer1_status=o.status if o else None)
            if o is not None:
                self.recovered.add(key)
        for p in mine["positions"]:
            key, o = p["key"], by_key.get(p["key"])
            t = {"ticket": p["id"], "state": "open", "lot": p["lot"], "entry": p["price"], "matched": o is not None,
                 "fill_price": p["price"], "fill_candle": candle_of(p["opened"])}
            self.tracked[key] = t
            held = int((history.time >= t["fill_candle"]).sum())
            log("mt5_recovered", f"{key}: open {p['type']} {p['lot']} lot at {p['price']} SL {p['sl']} TP {p['tp']} "
                f"(id {p['id']}, filled {p['opened']} server, {held} candles held so far); Layer 1 match: "
                f"{'yes' if o else 'no'}", key=key, kind="open position", ticket=p["id"], fill_price=p["price"],
                stop_loss=p["sl"], take_profit=p["tp"], lot=p["lot"], fill_time=p["opened"],
                fill_candle=t["fill_candle"], candles_held=held, matched=o is not None)
            if o is None:
                log("mt5_unmatched", f"{key}: open position with no Layer 1 match; keeps its SL and TP, max_hold "
                    f"from its fill candle {t['fill_candle']}", key=key, kind="open position", ticket=p["id"])
            else:
                self.recovered.add(key)
        # Layer 1 trades that already ended before go-live (their layer1_exit is never logged)
        ended = {order_fields(m15, o)["key"] for k, done in self.outcomes(history, m15, orders, go_live).items()
                 if k <= go_live for o, *_ in done}
        self.exited |= ended
        for key, t in list(self.tracked.items()):
            o = by_key.get(key)
            if t["state"] != "pending":
                continue
            if o is None:
                log("mt5_unmatched", f"{key}: pending order with no Layer 1 match; deleted (nothing could cancel it "
                    "later)", key=key, kind="pending order", ticket=t["ticket"])
                self.cancel(key, "no Layer 1 match after a restart", log)
            elif o.status in ENDED:
                self.cancel(key, f"Layer 1 order {o.status} before go-live", log)
            elif key in ended:
                self.cancel(key, "Layer 1 trade ended (layer1_exit) before go-live; MT5 never filled it", log)
        self.max_hold(history, log)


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


def process(history, fresh, go_live, log, trader):
    """Append the new candles, re-run Layer 1 once, log each new candle and what happened on it, in order.
    trader: Paper (paper mode) or Trader (live mode: MT5 sync first, max_hold closes last)."""
    start = len(history)
    history = pd.concat([history, fresh[history.columns]], ignore_index=True)
    trader.sync(history, log)
    t0 = time.time()
    m15, ob, orders = layer1(history)
    runtime = round(time.time() - t0, 1)
    breaks = {b["index"]: b for b in m15.breaks}
    exits = trader.outcomes(history, m15, orders, go_live)
    for j in range(start, len(history)):
        c = history.iloc[j]
        log("candle", f"{c.time} server ({c.time_utc} UTC) O {c.open} H {c.high} L {c.low} C {c.close}",
            candle_time=c.time, candle_time_utc=c.time_utc, open=c.open, high=c.high, low=c.low, close=c.close,
            tickvol=int(c.tickvol), index=j, layer1_runtime_s=runtime)
        placed, cancelled = signals(m15, orders, j, go_live, trader.recovered)
        for o in placed:
            f = order_fields(m15, o)
            log("layer1_order", f"{f['direction']} limit {f['entry']} SL {f['stop_loss']} TP {f['take_profit']} "
                f"(k {f['k_time']}, confirmed {f['confirm_time']})", **f)
            trader.decide(history, m15, o, breaks[o.zone.break_index], log)
        for o in cancelled:
            f = order_fields(m15, o)
            log("layer1_cancel", f"{f['key']}: {o.status} on {c.time}", **f, status=o.status, candle_time=c.time)
            trader.cancel(f["key"], f"Layer 1 order {o.status}", log)
        for o in orders:
            if o.status == FILLED and o.end == j and tradable(m15, o, go_live, trader.recovered):
                f = order_fields(m15, o)
                log("layer1_fill", f"{f['key']}: filled at {f['entry']} on {c.time}", **f, fill_time=c.time)
        for o, label, reason, r in exits.get(j, []):
            f = order_fields(m15, o)
            trader.exited.add(f["key"])
            log("layer1_exit", f"{f['key']}: {reason} on {c.time}, label {label}, R {r:+.2f}", **f,
                exit=reason, label=label, r_multiple=round(r, 4), close_time=c.time, fill_time=m15.time[o.end])
            trader.cancel(f["key"], "Layer 1 trade ended (layer1_exit); MT5 never filled it", log)
    trader.max_hold(history, log)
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
            f"filter that counts: {lp.FILTER}; mode: {lp.MODE}", **acc, specs=specs, filter=lp.FILTER, mode=lp.MODE,
            magic=lp.MAGIC, c=params.c, g=params.g, B=params.B, P=params.P, E=params.E)
        trader = (Trader if lp.MODE == "live" else Paper)(Filters(), lambda confirm_time: features.fetch_macro())
        # warm-up from 00:00 server time WARMUP_DAYS ago, so Layer 1's first day (rule S4) is a whole day
        start = (gw.server_now() - timedelta(days=lp.WARMUP_DAYS)).replace(hour=0, minute=0, second=0, microsecond=0)
        history, go_live, last_seen = warm_up(log, gw.get_closed_candles(gw.server_to_utc(start), datetime.now(timezone.utc)))
        if lp.MODE == "live":
            trader.recover(history, go_live, log)          # orders and positions left on MT5 by the last run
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
                history = process(history, kept, go_live, log, trader)
    except KeyboardInterrupt:
        log("shutdown", "Ctrl+C: shutting down cleanly" + ("; orders and positions stay on MT5 and are taken "
                                                           "over at the next start" if lp.MODE == "live" else ""))
    except Exception as e:                                # noqa: BLE001
        log("error", f"{type(e).__name__}: {e}", where="main", detail=str(e))
        raise
    finally:
        gw.shutdown()


if __name__ == "__main__":
    sys.exit(main())
