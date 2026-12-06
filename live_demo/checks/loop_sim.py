"""
Loop simulation, no MT5 contact.

Part 1 (Batch 1): the real main() and the real Layer 1, with the MT5 gateway
replaced by a scripted fake and the clock's sleep replaced, to show the paths
a short live run cannot produce on demand:

    loop 1: the terminal reports no connection -> mt5_disconnect, reconnect, mt5_reconnect
    loop 2: a catch-up batch of 3 closed candles: 2026-10-01 00:15 (daily break, dropped),
            01:00 and 01:15 (processed in order)
    loop 3: the same batch again -> nothing processed (no candle twice)
    loop 4: Ctrl+C (KeyboardInterrupt during the sleep) -> shutdown

The warm-up gets one month of stored candles (31 Aug to 30 Sep 2026) in place of MT5, and the
cross-market data comes from the stored interim series in place of Yahoo. It runs in the
mode set in live_params (live: the restart take-over finds nothing on the empty fake broker).
Expected (fixed before the first run): startup, warm_up_done, go_live, mt5_disconnect,
mt5_reconnect, candle_dropped (00:15), candle (01:00), candle (01:15), shutdown;
exactly 2 candle events.

Part 2 (Batch 3): live mode against a fake MT5 broker. The real gateway order functions
(place_limit, cancel_order, close_position, my_orders_and_positions, position_deals,
symbol_specs) run against a fake MetaTrader5 module that keeps orders, positions and deals
and fills them on synthetic candles; the real process() and Trader run on top. Layer 1 is
replaced by a script of orders (Layer 1 itself is checked by the prefix and replay tests),
and the decision by a fixed C ACCEPT (or a failing Yahoo download). The fake broker fills
a buy limit when a candle's low reaches the entry and a sell limit when its high does,
closes at SL or TP when a candle reaches them, and refuses any filling mode but IOC (the
only one XAUUSD allows on the Tickmill demo). Synthetic candles: open 4000, high 4001,
low 3999, close 4000, every 15 minutes from Thu 2026-10-01 01:00 server time, skipping the
daily break and weekends; a few candles are changed per scenario. Balance 10,000 USD,
tick size 0.01, tick value 1.00, minimum lot and lot step 0.01. Scenarios and their
expected events (fixed before the first run) are in SCENARIOS below.

Logs go to temporary folders, not live_demo/logs/.

Run from the repo root with .venv active:
    python -m live_demo.checks.loop_sim

Writes live_demo/reports/loop_sim_report.md.
"""

import json
import sys
import tempfile
import time
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

import MetaTrader5 as real_mt5
import pandas as pd

from layer1.scripts.algo3_5_orders import CANCELLED, FILLED, Order
from live_demo import live_params as lp
from live_demo import main as m
from live_demo import mt5_gateway as real_gw

REPORT = lp.REPORT_DIR / "loop_sim_report.md"
EXPECTED = ["startup", "warm_up_done", "go_live", "mt5_disconnect", "mt5_reconnect", "candle_dropped",
            "candle", "candle", "shutdown"]
BATCH = ["2026-10-01 00:15:00", "2026-10-01 01:00:00", "2026-10-01 01:15:00"]
FMT = "%Y-%m-%d %H:%M:%S"
EVENT_LOG = m.EventLog
REAL_LAYER1 = m.layer1

DATA = lp.ROOT / "data" / "interim" / "data_interim"


def utc_text(server_text):
    return real_gw.server_to_utc(datetime.strptime(server_text, FMT)).strftime(FMT)


def warm_month():
    m15 = pd.read_csv(DATA / "XAUUSD_M15_20220701_20260930.csv", usecols=["time", "open", "high", "low", "close", "tickvol"])
    m15 = m15[m15.time >= "2026-08-31"].reset_index(drop=True)
    m15.insert(1, "time_utc", [utc_text(t) for t in m15.time])
    return m15


def stored_series():
    return [list(pd.read_csv(DATA / f"{c}_D1_20220701_20260930.csv", usecols=["Date", "available_from", "Close"])
                 .itertuples(index=False, name=None)) for c in ("DXY", "SPX", "TNX")]


# ---------------------------------------------------------------- fake MetaTrader5 module (Part 2, also Part 1's empty broker)

def seconds(server_text):
    """A server time as MT5 gives it: seconds on the server clock."""
    return int(datetime.strptime(server_text, FMT).replace(tzinfo=timezone.utc).timestamp())


def plus(server_text, minutes=0, secs=0):
    return (datetime.strptime(server_text, FMT) + timedelta(minutes=minutes, seconds=secs)).strftime(FMT)


class FakeMT5:
    """The MetaTrader5 calls the gateway's order functions use; constants come from the real module."""

    SPREAD = 0.08

    def __init__(self, candles=None, lag=False):
        self.candles, self.now, self.lag = candles, -1, lag       # lag: a deal shows in the history one batch late
        self.orders, self.positions, self.deals, self.requests = {}, {}, [], []
        self.next_ticket, self.next_deal = 1001, 5001

    def __getattr__(self, name):                          # ORDER_TYPE_BUY_LIMIT, DEAL_REASON_SL, ...
        return getattr(real_mt5, name)

    def last_error(self):
        return 1, "Success"

    def symbol_info(self, symbol):
        return types.SimpleNamespace(name=symbol, digits=2, point=0.01, trade_tick_size=0.01, trade_tick_value=1.0,
                                     volume_min=0.01, volume_step=0.01, trade_stops_level=0,
                                     filling_mode=2)             # IOC only, as on the Tickmill demo

    def symbol_info_tick(self, symbol):
        bid = float(self.candles.close[self.now])
        return types.SimpleNamespace(bid=bid, ask=round(bid + self.SPREAD, 2))

    def orders_get(self, symbol=None):
        return tuple(self.orders.values())

    def positions_get(self, symbol=None, ticket=None):
        return tuple(self.positions.values())

    def history_deals_get(self, position=None):
        return tuple(d for d in self.deals if d.position_id == position and d.visible_from <= self.now)

    # -- book keeping
    def add_order(self, ticket, key, buy, price, sl, tp, lot, placed_text, magic=lp.MAGIC, placed_at=-1):
        self.orders[ticket] = types.SimpleNamespace(
            ticket=ticket, comment=key, price_open=price, sl=sl, tp=tp, volume_current=lot, magic=magic,
            time_setup=seconds(placed_text), placed_at=placed_at,
            type=real_mt5.ORDER_TYPE_BUY_LIMIT if buy else real_mt5.ORDER_TYPE_SELL_LIMIT)

    def add_deal(self, position_id, entry, when, price, lot, profit, reason):
        self.deals.append(types.SimpleNamespace(ticket=self.next_deal, position_id=position_id, entry=entry,
                                                time=seconds(when), price=price, volume=lot, profit=profit,
                                                commission=0.0, swap=0.0, reason=reason,
                                                visible_from=self.now + 1 if self.lag else self.now))
        self.next_deal += 1

    def open_position(self, ticket, key, buy, price, sl, tp, lot, when, magic=lp.MAGIC):
        self.positions[ticket] = types.SimpleNamespace(
            ticket=ticket, identifier=ticket, comment=key, price_open=price, sl=sl, tp=tp, volume=lot, magic=magic,
            time=seconds(when), profit=0.0, type=real_mt5.POSITION_TYPE_BUY if buy else real_mt5.POSITION_TYPE_SELL)
        self.add_deal(ticket, real_mt5.DEAL_ENTRY_IN, when, price, lot, 0.0, real_mt5.DEAL_REASON_EXPERT)

    def close(self, ticket, price, when, reason):
        p = self.positions.pop(ticket)
        sign = 1 if p.type == real_mt5.POSITION_TYPE_BUY else -1
        profit = round(sign * (price - p.price_open) * p.volume * 100, 2)     # 1.00 USD per 0.01 per lot
        self.add_deal(ticket, real_mt5.DEAL_ENTRY_OUT, when, price, p.volume, profit, reason)

    def advance(self, n):
        """Candle n has closed: fill the pending orders placed before it, then SL and TP."""
        self.now = n
        c = self.candles.iloc[n]
        for o in [o for o in self.orders.values() if o.placed_at < n]:
            buy = o.type == real_mt5.ORDER_TYPE_BUY_LIMIT
            if (buy and c.low <= o.price_open) or (not buy and c.high >= o.price_open):
                del self.orders[o.ticket]
                self.open_position(o.ticket, o.comment, buy, o.price_open, o.sl, o.tp, o.volume_current,
                                   plus(c.time, 7), o.magic)
        for p in list(self.positions.values()):
            buy = p.type == real_mt5.POSITION_TYPE_BUY
            hit_sl = c.low <= p.sl if buy else c.high >= p.sl
            hit_tp = c.high >= p.tp if buy else c.low <= p.tp
            if hit_sl or hit_tp:
                self.close(p.ticket, p.sl if hit_sl else p.tp, plus(c.time, 12),
                           real_mt5.DEAL_REASON_SL if hit_sl else real_mt5.DEAL_REASON_TP)

    def order_send(self, req):
        self.requests.append(dict(req))
        done = lambda **kw: types.SimpleNamespace(retcode=real_mt5.TRADE_RETCODE_DONE, comment="Request executed",
                                                  **{"order": 0, "deal": 0, "price": 0.0, **kw})
        refuse = lambda code, why: types.SimpleNamespace(retcode=code, comment=why, order=0, deal=0, price=0.0)
        if req["action"] == real_mt5.TRADE_ACTION_REMOVE:
            if req["order"] not in self.orders:
                return refuse(real_mt5.TRADE_RETCODE_INVALID, "Invalid request")
            del self.orders[req["order"]]
            return done(order=req["order"])
        if req.get("type_filling") != real_mt5.ORDER_FILLING_IOC:
            return refuse(real_mt5.TRADE_RETCODE_INVALID_FILL, "Unsupported filling mode")
        tick = self.symbol_info_tick(req["symbol"])
        if req["action"] == real_mt5.TRADE_ACTION_PENDING:
            buy = req["type"] == real_mt5.ORDER_TYPE_BUY_LIMIT
            steps = req["volume"] / 0.01
            if len(req["comment"]) > 31 or req["magic"] != lp.MAGIC or req["type_time"] != real_mt5.ORDER_TIME_GTC:
                return refuse(real_mt5.TRADE_RETCODE_INVALID, "Invalid request")
            if req["volume"] < 0.01 or abs(steps - round(steps)) > 1e-9:
                return refuse(real_mt5.TRADE_RETCODE_INVALID_VOLUME, "Invalid volume")
            if (buy and req["price"] >= tick.ask) or (not buy and req["price"] <= tick.bid):
                return refuse(real_mt5.TRADE_RETCODE_INVALID_PRICE, "Invalid price")
            if not (req["sl"] < req["price"] < req["tp"] if buy else req["tp"] < req["price"] < req["sl"]):
                return refuse(real_mt5.TRADE_RETCODE_INVALID_STOPS, "Invalid stops")
            ticket, self.next_ticket = self.next_ticket, self.next_ticket + 1
            self.add_order(ticket, req["comment"], buy, req["price"], req["sl"], req["tp"], req["volume"],
                           plus(self.candles.time[self.now], 15, 10), placed_at=self.now)
            return done(order=ticket)
        if req["action"] == real_mt5.TRADE_ACTION_DEAL:
            p = self.positions.get(req.get("position"))
            buy = p is not None and p.type == real_mt5.POSITION_TYPE_BUY
            if p is None or req["volume"] != p.volume or req["type"] != (real_mt5.ORDER_TYPE_SELL if buy else
                                                                       real_mt5.ORDER_TYPE_BUY) \
                    or req["price"] != (tick.bid if buy else tick.ask) or "deviation" not in req:
                return refuse(real_mt5.TRADE_RETCODE_INVALID, "Invalid request")
            self.close(p.ticket, req["price"], plus(self.candles.time[self.now], 15, 10), real_mt5.DEAL_REASON_EXPERT)
            return done(order=self.next_ticket, deal=self.next_deal - 1, price=req["price"])
        return refuse(real_mt5.TRADE_RETCODE_INVALID, "Invalid request")


def order_gateway(**extra):
    """The real gateway order functions (they call the fake MetaTrader5 set on real_gw.mt5)."""
    return types.SimpleNamespace(
        place_limit=real_gw.place_limit, cancel_order=real_gw.cancel_order, close_position=real_gw.close_position,
        my_orders_and_positions=real_gw.my_orders_and_positions, position_deals=real_gw.position_deals,
        symbol_specs=real_gw.symbol_specs,
        account_summary=lambda: {"login_matches_env": True, "server": "SIMULATED", "balance": 10000.0,
                                 "currency": "USD", "leverage": 1000}, **extra)


# ---------------------------------------------------------------- Part 1

def fake_gateway():
    calls = {"fetch": 0, "connected": 0}

    def get_closed_candles(from_utc, to_utc):
        calls["fetch"] += 1
        if calls["fetch"] == 1:                               # warm-up: one month of stored candles
            return warm_month()
        return pd.DataFrame({"time": BATCH, "time_utc": [utc_text(t) for t in BATCH],
                             "open": [4158.13, 4159.00, 4161.20], "high": [4158.50, 4162.40, 4163.10],
                             "low": [4157.90, 4157.10, 4159.80], "close": [4158.20, 4161.20, 4162.00],
                             "tickvol": [12, 1500, 1400]})

    def is_connected():
        calls["connected"] += 1
        return calls["connected"] != 1                        # loop 1: disconnected

    g = order_gateway(connect=lambda: None, shutdown=lambda: None, is_connected=is_connected,
                      get_closed_candles=get_closed_candles, server_to_utc=real_gw.server_to_utc)
    g.symbol_specs = lambda: {"symbol": "XAUUSD", "digits": 2}
    g.server_now = real_gw.server_now
    return g


def part1():
    folder = Path(tempfile.mkdtemp(prefix="loop_sim_"))
    sleeps = {"n": 0}

    def sleep(_seconds):
        sleeps["n"] += 1
        if sleeps["n"] == 4:                                  # loop 4: Ctrl+C
            raise KeyboardInterrupt

    real_gw.mt5 = FakeMT5()                                   # an empty broker for the live-mode take-over
    m.gw = fake_gateway()
    series = stored_series()
    m.features.fetch_macro = lambda: series                  # no Yahoo call in the simulation
    m.time = types.SimpleNamespace(time=time.time, sleep=sleep)
    m.EventLog = lambda: EVENT_LOG(folder)
    m.main()
    m.EventLog = EVENT_LOG

    events = [json.loads(line) for line in open(folder / "events.jsonl", encoding="utf-8")]
    names = [e["event"] for e in events]
    candles = [e["candle_time"] for e in events if e["event"] == "candle"]
    ok = names == EXPECTED and candles == BATCH[1:]
    print(f"\nPart 1 events: {names}\n{'PASS' if ok else 'FAIL'}: expected {EXPECTED}")
    return ok, events


# ---------------------------------------------------------------- Part 2: scenarios

def synthetic(n=300, start="2026-10-01 01:00:00"):
    times, t = [], datetime.strptime(start, FMT)
    while len(times) < n:
        if t.weekday() < 5 and t.hour != lp.DAILY_BREAK_HOUR:
            times.append(t.strftime(FMT))
        t += timedelta(minutes=15)
    return pd.DataFrame({"time": times, "time_utc": [utc_text(x) for x in times], "open": 4000.0, "high": 4001.0,
                         "low": 3999.0, "close": 4000.0, "tickvol": 1000})


def scripted_layer1(scripts):
    """Layer 1 replaced by a script: each order appears on its confirmation candle and fills or ends as scripted."""
    def layer1(history):
        n, orders = len(history), []
        for s in scripts:
            if s["placed"] > n - 1:
                continue
            zone = types.SimpleNamespace(k=s["k"], direction=s["dir"], break_index=0, confirm=s["placed"])
            o = Order(zone, s["entry"], s["sl"], s["tp"], placed=s["placed"])
            if s.get("fill") is not None and s["fill"] <= n - 1:
                o.status, o.end = FILLED, s["fill"]
            elif s.get("end") is not None and s["end"][0] <= n - 1:
                o.end, o.status = s["end"]
            orders.append(o)
        return types.SimpleNamespace(time=list(history.time), breaks=[{"index": 0}]), types.SimpleNamespace(zones=[]), orders
    return layer1


DECISION = {"A": "ACCEPT", "B": "REJECT", "C": "ACCEPT", "p_b": "1/4", "p_b_decimal": 0.25,
            "p_c_seeds": [0.41, 0.40, 0.42, 0.39, 0.43], "p_c": 0.41, "X1": "short", "X2": "high",
            "zone_size_atr": 0.5, "counts": "C", "decision": "ACCEPT"}
FILTERS = types.SimpleNamespace(norm=None, decide=lambda feat: dict(DECISION))
G = 10                                                    # go-live candle of scenarios 1-4 and 6-8
R = 280                                                   # go-live candle of the restart scenario


def key(candles, k, direction):
    return f"{candles.time[k]} {direction}"


def run(candles, scripts, go_live, last, macro_fail=0, preload=None, restart=False, lag=False):
    folder = Path(tempfile.mkdtemp(prefix="loop_sim_s_"))
    log = EVENT_LOG(folder)
    fake = FakeMT5(candles, lag)
    fake.now = go_live
    if preload:
        preload(fake)
    real_gw.mt5, m.gw, m.layer1 = fake, order_gateway(), scripted_layer1(scripts)
    sleeps, calls = [], {"n": 0}
    m.time = types.SimpleNamespace(time=time.time, sleep=sleeps.append)
    m.features.order_features = lambda *a: "features"
    m.features.last_closes = lambda series, t: {"dxy": ("2026-09-30", 98.1), "spx": ("2026-09-30", 6650.0),
                                                "tnx": ("2026-09-30", 4.1)}

    def macro(_confirm_time):
        calls["n"] += 1
        if calls["n"] <= macro_fail:
            raise ConnectionError("Yahoo download failed (simulated)")
        return "series"

    trader = m.Trader(FILTERS, macro)
    history = candles.iloc[:go_live + 1].reset_index(drop=True)
    if restart:
        trader.recover(history, go_live, log)
    for n in range(go_live + 1, last + 1):
        fake.advance(n)
        history = m.process(history, candles.iloc[n:n + 1].reset_index(drop=True), go_live, log, trader)
    events = [json.loads(line) for line in open(folder / "events.jsonl", encoding="utf-8")]
    return events, fake, sleeps


def first(events, name, **match):
    return next((e for e in events if e["event"] == name and all(e.get(k) == v for k, v in match.items())), {})


def candle_index(events, name, **match):
    """The synthetic candle index of the last 'candle' event before the first matching event."""
    idx = None
    for e in events:
        if e["event"] == "candle":
            idx = e["index"]
        elif e["event"] == name and all(e.get(k) == v for k, v in match.items()):
            return idx
    return None


def buy(entry, sl, tp, **kw):
    return {"dir": "BULLISH", "entry": entry, "sl": sl, "tp": tp, **kw}


def sell(entry, sl, tp, **kw):
    return {"dir": "BEARISH", "entry": entry, "sl": sl, "tp": tp, **kw}


def changed(candles, **rows):
    """rows: c<index>=(high, low, close)."""
    out = candles.copy()
    for name, (h, lo, c) in rows.items():
        out.loc[int(name[1:]), ["high", "low", "close"]] = [h, lo, c]
    return out


TRADE_SEQ = ["layer1_order", "decision", "order_sent"]


def scenarios():
    base = synthetic()
    out = []

    # 1. placed, filled, TP
    c = changed(base, c13=(4001.0, 3994.0, 3996.0), c16=(4006.0, 3999.0, 4004.0))
    k1 = key(c, 8, "BULLISH")
    ev, fake, _ = run(c, [buy(3995.0, 3990.0, 4005.0, k=8, placed=11, fill=13)], G, 17)
    req = fake.requests[0] if fake.requests else {}
    out.append(("1. Placed, filled, TP",
                "Buy limit 3995, SL 3990 ($5), TP 4005, confirmed on candle 11; candle 13 dips to 3994 (fill), "
                "candle 16 reaches 4006 (TP).",
                TRADE_SEQ + ["mt5_fill", "layer1_fill", "mt5_close", "layer1_exit"], ev,
                [("order_sent lot 0.2", first(ev, "order_sent").get("lot") == 0.2),
                 ("request: buy limit, IOC filling, GTC, magic, comment = order key",
                  req.get("type") == real_mt5.ORDER_TYPE_BUY_LIMIT and req.get("type_filling") == real_mt5.ORDER_FILLING_IOC
                  and req.get("type_time") == real_mt5.ORDER_TIME_GTC and req.get("magic") == lp.MAGIC
                  and req.get("comment") == k1),
                 ("mt5_fill at 3995 in candle 13", first(ev, "mt5_fill").get("fill_price") == 3995.0
                  and first(ev, "mt5_fill").get("fill_candle") == c.time[13]),
                 ("mt5_close: TP at 4005, profit +200.00",
                  first(ev, "mt5_close").get("exit") == "TP" and first(ev, "mt5_close").get("close_price") == 4005.0
                  and first(ev, "mt5_close").get("profit") == 200.0),
                 ("layer1_exit TP", first(ev, "layer1_exit").get("exit") == "TP"),
                 ("nothing left on the broker", not fake.orders and not fake.positions)]))

    # 2. filled, SL (a sell)
    c = changed(base, c13=(4006.0, 3999.0, 4004.0), c15=(4011.0, 4001.0, 4008.0))
    ev, fake, _ = run(c, [sell(4005.0, 4010.0, 3995.0, k=8, placed=11, fill=13)], G, 16)
    out.append(("2. Filled, SL",
                "Sell limit 4005, SL 4010 ($5), TP 3995, confirmed on candle 11; candle 13 reaches 4006 (fill), "
                "candle 15 reaches 4011 (SL).",
                TRADE_SEQ + ["mt5_fill", "layer1_fill", "mt5_close", "layer1_exit"], ev,
                [("order_sent lot 0.2", first(ev, "order_sent").get("lot") == 0.2),
                 ("request: sell limit", fake.requests[0].get("type") == real_mt5.ORDER_TYPE_SELL_LIMIT),
                 ("mt5_close: SL at 4010, profit -100.00",
                  first(ev, "mt5_close").get("exit") == "SL" and first(ev, "mt5_close").get("close_price") == 4010.0
                  and first(ev, "mt5_close").get("profit") == -100.0),
                 ("layer1_exit SL", first(ev, "layer1_exit").get("exit") == "SL"),
                 ("nothing left on the broker", not fake.orders and not fake.positions)]))

    # 3. cancelled by Layer 1
    ev, fake, _ = run(base, [buy(3995.0, 3990.0, 4005.0, k=8, placed=11, end=(14, CANCELLED))], G, 15)
    out.append(("3. Cancelled by Layer 1",
                "Buy limit 3995 confirmed on candle 11, never reached; Layer 1 cancels it on candle 14.",
                TRADE_SEQ + ["layer1_cancel", "order_cancelled"], ev,
                [("order_cancelled on candle 14, reason Layer 1 order CANCELLED",
                  candle_index(ev, "order_cancelled") == 14
                  and first(ev, "order_cancelled").get("reason") == "Layer 1 order CANCELLED"),
                 ("request: remove", fake.requests[-1].get("action") == real_mt5.TRADE_ACTION_REMOVE),
                 ("nothing left on the broker", not fake.orders and not fake.positions)]))

    # 4. max_hold
    c = changed(base, c13=(4001.0, 3994.0, 3996.0))
    ev, fake, _ = run(c, [buy(3995.0, 3990.0, 4005.0, k=8, placed=11, fill=13)], G, 290)
    close = first(ev, "mt5_close")
    out.append(("4. max_hold",
                f"Buy limit 3995 filled in candle 13 ({c.time[13]}); prices then stay between SL and TP. The fill "
                f"candle is candle 1, so candle 288 ({c.time[288]}, after a weekend that does not count) is the "
                "276th.",
                TRADE_SEQ + ["mt5_fill", "layer1_fill", "layer1_exit", "mt5_close"], ev,
                [("no close up to candle 287 (275 held); mt5_close after candle 288",
                  candle_index(ev, "mt5_close") == 288),
                 ("mt5_close: max_hold, 276 candles held, at the bid 4000, profit +100.00",
                  close.get("exit") == "max_hold" and close.get("candles_held") == 276
                  and close.get("close_price") == 4000.0 and close.get("profit") == 100.0),
                 ("layer1_exit max_hold on candle 288", first(ev, "layer1_exit").get("exit") == "max_hold"
                  and candle_index(ev, "layer1_exit") == 288),
                 ("request: market sell closing the position, IOC, deviation 20",
                  fake.requests[-1].get("action") == real_mt5.TRADE_ACTION_DEAL
                  and fake.requests[-1].get("type") == real_mt5.ORDER_TYPE_SELL
                  and fake.requests[-1].get("type_filling") == real_mt5.ORDER_FILLING_IOC
                  and fake.requests[-1].get("deviation") == lp.CLOSE_DEVIATION),
                 ("nothing left on the broker", not fake.orders and not fake.positions)]))

    # 5. restart: positions and orders left on MT5 by the last run
    c = changed(base, c282=(4001.0, 3993.0, 3995.0))
    kx, ky = key(c, R - 30, "BEARISH"), key(c, R - 20, "BULLISH")
    ka, kd = "2026-09-25 10:00:00 BEARISH", "2026-09-28 15:00:00 BULLISH"

    def preload(fake):
        fake.add_order(7001, kx, False, 4004.0, 4009.0, 3994.0, 0.2, c.time[R - 10], placed_at=R - 10)
        fake.add_order(7002, ky, True, 3950.0, 3940.0, 3970.0, 0.1, c.time[R - 5], placed_at=R - 5)
        fake.add_order(7003, kd, True, 3900.0, 3890.0, 3920.0, 0.1, c.time[R - 40], placed_at=R - 40)
        fake.add_order(7004, "manual order", True, 3800.0, 3790.0, 3820.0, 0.01, c.time[R - 3], magic=0,
                       placed_at=R - 3)
        fake.open_position(9001, ka, False, 4003.0, 4100.0, 3900.0, 0.1, plus(c.time[R - 269], 7))

    scripts = [sell(4004.0, 4009.0, 3994.0, k=R - 30, placed=R - 10, fill=R + 1),            # X
               buy(3950.0, 3940.0, 3970.0, k=R - 20, placed=R - 5, end=(R + 3, CANCELLED))]  # Y
    ev, fake, _ = run(c, scripts, R, R + 7, preload=preload, restart=True)
    cancelled = {e["key"]: (e["reason"], candle_index(ev, "order_cancelled", key=e["key"]))
                 for e in ev if e["event"] == "order_cancelled"}
    rec_a = first(ev, "mt5_recovered", key=ka)
    out.append(("5. Restart with a position and pending orders on MT5",
                f"Go-live on candle {R} ({c.time[R]}). On MT5 before the restart: X, a sell limit matched to a Layer 1 "
                f"order confirmed on candle {R - 10} (before go-live) that Layer 1 fills on candle {R + 1} while MT5 "
                f"does not (prices never reach 4004), and whose Layer 1 trade hits TP on candle {R + 2}; Y, a buy limit "
                f"matched to a Layer 1 order confirmed on candle {R - 5} (before go-live) that Layer 1 cancels on "
                f"candle {R + 3}; D, a pending order with no Layer 1 match; a sell position with no Layer 1 match "
                f"filled in candle {R - 269}, so 270 candles held at go-live; and a manual order without the magic "
                "number.",
                ["mt5_recovered", "mt5_recovered", "mt5_recovered", "mt5_recovered", "mt5_unmatched",
                 "mt5_unmatched", "order_cancelled", "layer1_fill", "layer1_exit", "order_cancelled", "layer1_cancel",
                 "order_cancelled", "mt5_close"], ev,
                [("4 recovered (X, Y, D, the position); the manual order ignored",
                  sorted(e["key"] for e in ev if e["event"] == "mt5_recovered") == sorted([kx, ky, kd, ka])),
                 ("the position: 270 candles held at go-live, no Layer 1 match",
                  rec_a.get("candles_held") == 270 and rec_a.get("matched") is False),
                 ("D deleted at the restart (no Layer 1 match)",
                  cancelled.get(kd, ("",))[0] == "no Layer 1 match after a restart"),
                 (f"X: layer1_fill logged on candle {R + 1} although confirmed before go-live",
                  candle_index(ev, "layer1_fill", key=kx) == R + 1),
                 (f"X deleted on candle {R + 2} by Layer 1's exit (MT5 never filled it)",
                  cancelled.get(kx) == ("Layer 1 trade ended (layer1_exit); MT5 never filled it", R + 2)),
                 (f"Y deleted on candle {R + 3} by the Layer 1 cancel although confirmed before go-live",
                  cancelled.get(ky) == ("Layer 1 order CANCELLED", R + 3)),
                 (f"the position closed by max_hold after candle {R + 6} (276 held), at the ask 4000.08, profit +29.20",
                  candle_index(ev, "mt5_close") == R + 6 and first(ev, "mt5_close").get("exit") == "max_hold"
                  and first(ev, "mt5_close").get("candles_held") == 276
                  and first(ev, "mt5_close").get("close_price") == 4000.08
                  and first(ev, "mt5_close").get("profit") == 29.2),
                 ("only the manual order is left on the broker", list(fake.orders) == [7004] and not fake.positions)]))

    # 6. Yahoo fails twice, then works
    ev, fake, sleeps = run(base, [buy(3995.0, 3990.0, 4005.0, k=8, placed=11)], G, 11, macro_fail=2)
    out.append(("6. Yahoo fails twice, then works",
                "Buy limit confirmed on candle 11; the cross-market download fails on attempts 1 and 2.",
                ["layer1_order", "error", "error", "decision", "order_sent"], ev,
                [("two 60 s waits", sleeps == [60, 60]),
                 ("errors are attempts 1 and 2", [e.get("attempt") for e in ev if e["event"] == "error"] == [1, 2]),
                 ("one order on the broker", len(fake.orders) == 1)]))

    # 7. Yahoo fails 3 times
    ev, fake, sleeps = run(base, [buy(3995.0, 3990.0, 4005.0, k=8, placed=11)], G, 11, macro_fail=3)
    out.append(("7. Yahoo fails 3 times",
                "Buy limit confirmed on candle 11; the cross-market download fails on all 3 attempts.",
                ["layer1_order", "error", "error", "error", "order_skipped"], ev,
                [("two 60 s waits (none after the third attempt)", sleeps == [60, 60]),
                 ("order_skipped: decision failed 3 times",
                  first(ev, "order_skipped").get("reason") == "decision failed 3 times"),
                 ("nothing sent to the broker", not fake.requests and not fake.orders)]))

    # 8. lot sizing
    specs = {"tick_size": 0.01, "tick_value": 1.0, "lot_step": 0.01, "min_lot": 0.01}
    ev, fake, _ = run(base, [buy(3995.0, 3983.0, 4019.0, k=7, placed=11),       # SL $12
                             buy(3995.0, 3845.0, 4295.0, k=8, placed=11)], G, 11)  # SL $150
    skipped = first(ev, "order_skipped")
    out.append(("8. Lot sizing",
                "Balance 10,000 USD, risk 1% = 100 USD, loss per lot = SL distance / 0.01 x 1.00. Unit checks of "
                "lot_size(), then two orders confirmed on candle 11: SL $12 and SL $150.",
                TRADE_SEQ + ["layer1_order", "decision", "order_skipped"], ev,
                [("SL $5: 100 / 500 = 0.20", m.lot_size(10000.0, 4000.0, 3995.0, specs)[0] == 0.2),
                 ("SL $12: 100 / 1,200 = 0.0833 -> 0.08", m.lot_size(10000.0, 4000.0, 3988.0, specs)[0] == 0.08),
                 ("SL $150: 100 / 15,000 = 0.0067 -> below 0.01, None",
                  m.lot_size(10000.0, 4000.0, 3850.0, specs)[0] is None),
                 ("order_sent lot 0.08 (SL $12)", first(ev, "order_sent").get("lot") == 0.08),
                 ("order_skipped: lot below the minimum (SL $150, unrounded 0.006667)",
                  skipped.get("reason") == "lot below the minimum" and skipped.get("lot_unrounded") == 0.006667),
                 ("one order on the broker, 0.08 lot", [o.volume_current for o in fake.orders.values()] == [0.08])]))

    # 9. deal history one batch behind the positions
    c = changed(base, c13=(4001.0, 3994.0, 3996.0), c16=(4006.0, 3999.0, 4004.0))
    ev, fake, _ = run(c, [buy(3995.0, 3990.0, 4005.0, k=8, placed=11, fill=13)], G, 18, lag=True)
    fill, close = first(ev, "mt5_fill"), first(ev, "mt5_close")
    out.append(("9. Deal history one batch late",
                "As scenario 1, but every deal shows in MT5's deal history one batch after it happens: after "
                "candle 13 the order is already an open position while position_deals() shows no deal yet, and "
                "after candle 16 the position is gone while its TP deal shows only after candle 17.",
                TRADE_SEQ + ["mt5_fill", "layer1_fill", "layer1_exit", "mt5_close"], ev,
                [("mt5_fill after candle 13 from the position: 3995, fill candle 13",
                  candle_index(ev, "mt5_fill") == 12 and fill.get("fill_price") == 3995.0
                  and fill.get("fill_candle") == c.time[13]),
                 ("no order_cancelled (not taken as gone without a fill)", not first(ev, "order_cancelled")),
                 ("mt5_close once the deal shows (after candle 17): TP at 4005, profit +200.00",
                  candle_index(ev, "mt5_close") == 16 and close.get("exit") == "TP"
                  and close.get("close_price") == 4005.0 and close.get("profit") == 200.0),
                 ("nothing left on the broker", not fake.orders and not fake.positions)]))
    return out


# ---------------------------------------------------------------- report

def fields(e):
    return ", ".join(f"{k}={v}" for k, v in e.items() if k not in ("ts_utc", "event", "specs", "gaps"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ok1, events1 = part1()
    results = []
    for title, setup, expected, ev, checks in scenarios():
        seq = [e["event"] for e in ev if e["event"] != "candle"]
        ok = seq == expected and all(c for _, c in checks)
        results.append((title, setup, expected, seq, ev, checks, ok))
        print(f"{'PASS' if ok else 'FAIL'}: {title}" + ("" if seq == expected else f"\n  got      {seq}\n  expected {expected}")
              + "".join(f"\n  check failed: {d}" for d, c in checks if not c))
    ok_all = ok1 and all(r[-1] for r in results)
    print(f"\n{'PASS' if ok_all else 'FAIL'}: Part 1 {'PASS' if ok1 else 'FAIL'}, Part 2 "
          f"{sum(r[-1] for r in results)} of {len(results)} scenarios pass")

    candles1 = [e["candle_time"] for e in events1 if e["event"] == "candle"]
    lines = [
        "# Live demo: Loop Simulation", "",
        "Written by `live_demo/checks/loop_sim.py`. No MT5 contact.", "",
        f"**Result: {'PASS' if ok_all else 'FAIL'}.** Part 1 (Batch 1 loop): {'PASS' if ok1 else 'FAIL'}. "
        f"Part 2 (Batch 3 orders against a fake MT5 broker): {sum(r[-1] for r in results)} of {len(results)} "
        "scenarios pass.", "",
        "## Part 1: the loop", "",
        f"The real `main()` and Layer 1 in `{lp.MODE}` mode with a scripted fake MT5 gateway and an empty fake "
        "broker. Loop 1: disconnected; loop 2: a batch of 3 closed candles, one in the daily break; loop 3: the same "
        "batch again; loop 4: Ctrl+C.", "",
        f"**{'PASS' if ok1 else 'FAIL'}.** Expected events: {', '.join(EXPECTED)}. "
        f"Candle events: {', '.join(candles1)} (each once).", "",
        "| # | Time (UTC) | Event | Fields |", "|---|---|---|---|",
        *[f"| {i} | {e['ts_utc']} | {e['event']} | {fields(e)} |" for i, e in enumerate(events1, 1)], "",
        "## Part 2: real orders against a fake MT5 broker", "",
        "The real gateway order functions (`place_limit`, `cancel_order`, `close_position`, "
        "`my_orders_and_positions`, `position_deals`, `symbol_specs`) run against a fake MetaTrader5 module that "
        "keeps orders, positions and deals; the real `process()` and `Trader` run on top. Layer 1 is replaced by a "
        "script of orders (Layer 1 itself is checked by the prefix and replay tests) and the decision by a fixed "
        "C ACCEPT, or a failing Yahoo download. The fake broker fills a buy limit when a candle's low reaches the "
        "entry and a sell limit when its high does, closes at SL or TP when a candle reaches them, closes at market "
        "at the bid (buy) or ask (bid + 0.08, sell), and refuses any filling mode but IOC, the only one XAUUSD "
        "allows on the Tickmill demo. Synthetic candles: open 4000, high 4001, low 3999, close 4000, every 15 "
        "minutes from Thu 2026-10-01 01:00 server time, skipping the daily break and weekends; candle 0 is "
        "2026-10-01 01:00. Balance 10,000 USD, tick size 0.01, tick value 1.00, minimum lot and lot step 0.01. "
        "Go-live is candle 10 (candle 280 in scenario 5). Expected events were fixed before the first run; the "
        "sequence compares every event except `candle`.", "",
        "| Scenario | Expected events (without `candle`) | Result |", "|---|---|---|",
        *[f"| {r[0]} | {', '.join(r[2])} | {'PASS' if r[-1] else 'FAIL'} |" for r in results], "",
    ]
    for title, setup, expected, seq, ev, checks, ok in results:
        trading = [e for e in ev if e["event"] != "candle"]
        lines += [f"### {title}: {'PASS' if ok else 'FAIL'}", "", setup, "",
                  f"Expected: {', '.join(expected)}.", "", f"Logged: {', '.join(seq)}.", "",
                  "| Check | Result |", "|---|---|",
                  *[f"| {d} | {'PASS' if c else 'FAIL'} |" for d, c in checks], "",
                  "Events other than `candle` (each is logged after the candle shown):", "",
                  "| # | After candle | Event | Fields |", "|---|---|---|---|"]
        last, rows = None, []
        for e in ev:
            if e["event"] == "candle":
                last = f"{e['index']} ({e['candle_time']})"
            else:
                rows.append(f"| {len(rows) + 1} | {last or 'restart / go-live'} | {e['event']} | {fields(e)} |")
        lines += rows + ["", f"<details><summary>Full event log: all {len(ev)} events, "
                             f"{len(ev) - len(trading)} of them candles</summary>", "",
                         "| # | Event | Fields |", "|---|---|---|",
                         *[f"| {i} | {e['event']} | {fields(e)} |" for i, e in enumerate(ev, 1)], "", "</details>", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
