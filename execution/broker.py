"""
Algorithm 3.8: place and manage live pending orders.

Execution only. This module never decides whether a signal is valid; that is
Layer 1's job (Algorithms 3.1 to 3.5). It converts an already-qualified zone
into a resting pending order and manages that order to a terminal state.

Safety behaviour:
  - refuses to run on anything other than a demo account
  - dry_run is True by default, so nothing is sent until you opt in
  - every action, including refusals, is written to the audit log
"""
import csv
from datetime import datetime
from pathlib import Path

import MetaTrader5 as mt5

# Corresponds to Table 3.5 in the proposal.
EXEC_PARAMS = dict(
    risk_percent=1.0,
    pending_expiry_bars=20,
    max_concurrent_setups=1,
    deviation_points=50,
    magic_number=230219,
    act_recency_bars=4,      # only act on breaks confirmed this recently
    enable_audit=True,
    dry_run=True,            # set False to actually send orders
)

AUDIT_PATH = Path(__file__).resolve().parents[1] / "execution" / "audit_log.csv"
AUDIT_FIELDS = ["logged_at", "event", "zone_origin", "bias", "break_type",
                "entry", "sl", "tp", "lot", "ticket", "retcode", "detail"]


class Broker:
    def __init__(self, symbol, params, exec_params=None):
        self.symbol = symbol
        self.params = params
        self.ex = dict(EXEC_PARAMS)
        if exec_params:
            self.ex.update(exec_params)
        self.register = {}          # zone origin index -> record
        self.info = None
        self._init_audit()

    # ------------------------------------------------------------ audit
    def _init_audit(self):
        if not self.ex["enable_audit"]:
            return
        AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
        if not AUDIT_PATH.exists():
            with open(AUDIT_PATH, "w", newline="") as f:
                csv.DictWriter(f, AUDIT_FIELDS).writeheader()

    def audit(self, event, zone=None, **kw):
        if not self.ex["enable_audit"]:
            return
        row = {k: "" for k in AUDIT_FIELDS}
        row["logged_at"] = datetime.now().isoformat(timespec="seconds")
        row["event"] = event
        if zone is not None:
            row.update(zone_origin=zone.origin, bias=zone.bias,
                       break_type=zone.break_type, entry=round(zone.entry, 2),
                       sl=round(zone.sl, 2), tp=round(zone.tp, 2))
        row.update({k: v for k, v in kw.items() if k in AUDIT_FIELDS})
        with open(AUDIT_PATH, "a", newline="") as f:
            csv.DictWriter(f, AUDIT_FIELDS).writerow(row)

    # ------------------------------------------------------------ connect
    def connect(self):
        if not mt5.initialize():
            raise RuntimeError(f"initialize failed: {mt5.last_error()}")
        acc = mt5.account_info()
        if acc.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
            mt5.shutdown()
            raise RuntimeError(
                "REFUSING TO RUN: this is not a demo account. "
                "The prototype is only sanctioned for demo operation.")
        if not mt5.symbol_select(self.symbol, True):
            raise RuntimeError(f"could not select {self.symbol}")
        self.info = mt5.symbol_info(self.symbol)
        self.audit("connected", detail=f"{acc.login}@{acc.server} "
                                       f"equity={acc.equity} "
                                       f"dry_run={self.ex['dry_run']}")
        return acc

    def disconnect(self):
        mt5.shutdown()

    # ------------------------------------------------- lines 3 to 7, sizing
    def compute_lot(self, entry, sl):
        acc = mt5.account_info()
        risk_amount = acc.equity * self.ex["risk_percent"] / 100.0
        stop_distance = abs(entry - sl)
        if stop_distance <= 0:
            return 0.0
        raw = risk_amount / (stop_distance * self.info.trade_contract_size)
        step = self.info.volume_step
        lot = (int(raw / step)) * step          # round DOWN, never exceed risk
        lot = max(self.info.volume_min, min(lot, self.info.volume_max))
        return round(lot, 2) if raw >= self.info.volume_min else 0.0

    def _stops_are_valid(self, entry, sl, tp):
        """Brokers reject stops closer than trade_stops_level."""
        min_dist = self.info.trade_stops_level * self.info.point
        if min_dist <= 0:
            return True, ""
        if abs(entry - sl) < min_dist:
            return False, f"SL closer than stops level ({min_dist:.2f})"
        if abs(tp - entry) < min_dist:
            return False, f"TP closer than stops level ({min_dist:.2f})"
        return True, ""

    def _filling_mode(self):
        mode = self.info.filling_mode
        if mode & 2:
            return mt5.ORDER_FILLING_RETURN
        if mode & 1:
            return mt5.ORDER_FILLING_IOC
        return mt5.ORDER_FILLING_FOK

    # ------------------------------------------------- lines 1 to 11, submit
    def submit_order(self, zone, bar_index):
        if zone.origin in self.register:
            return None                                   # line 1
        live = sum(1 for r in self.register.values()
                   if r["state"] in ("PENDING", "FILLED"))
        if live >= self.ex["max_concurrent_setups"]:       # line 2
            self.audit("skipped_concurrency", zone, detail=f"live={live}")
            return None

        lot = self.compute_lot(zone.entry, zone.sl)        # lines 3 to 6
        if lot <= 0:                                       # line 7
            self.audit("rejected_lot_too_small", zone, lot=lot)
            return None

        ok, why = self._stops_are_valid(zone.entry, zone.sl, zone.tp)
        if not ok:
            self.audit("rejected_stops_level", zone, lot=lot, detail=why)
            return None

        otype = (mt5.ORDER_TYPE_BUY_LIMIT if zone.bias == "BULLISH"
                 else mt5.ORDER_TYPE_SELL_LIMIT)          # line 8

        request = {
            "action": mt5.TRADE_ACTION_PENDING,
            "symbol": self.symbol,
            "volume": lot,
            "type": otype,
            "price": round(zone.entry, self.info.digits),
            "sl": round(zone.sl, self.info.digits),
            "tp": round(zone.tp, self.info.digits),
            "deviation": self.ex["deviation_points"],
            "magic": self.ex["magic_number"],
            "comment": f"L1 {zone.break_type}",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": self._filling_mode(),
        }

        if self.ex["dry_run"]:
            self.audit("dry_run_would_submit", zone, lot=lot,
                       detail=f"{'BUY' if otype == mt5.ORDER_TYPE_BUY_LIMIT else 'SELL'}_LIMIT")
            self.register[zone.origin] = dict(zone=zone, ticket=None,
                                              placed_bar=bar_index,
                                              state="DRY_RUN", lot=lot)
            return None

        result = mt5.order_send(request)                   # line 9
        if result is None or result.retcode != mt5.TRADE_RETCODE_DONE:  # line 10
            code = result.retcode if result else "none"
            self.audit("submit_failed", zone, lot=lot, retcode=code,
                       detail=(result.comment if result else str(mt5.last_error())))
            return None

        self.register[zone.origin] = dict(                 # line 11
            zone=zone, ticket=result.order, placed_bar=bar_index,
            state="PENDING", lot=lot)
        self.audit("pending_placed", zone, lot=lot, ticket=result.order,
                   retcode=result.retcode)
        return result.order

    # --------------------------------------------- lines 12 to 24, management
    def manage_orders(self, bar_index, bias):
        pending = {o.ticket for o in (mt5.orders_get(symbol=self.symbol) or [])}
        open_pos = {p.ticket: p for p in
                    (mt5.positions_get(symbol=self.symbol) or [])}

        for origin, rec in list(self.register.items()):
            zone, ticket = rec["zone"], rec["ticket"]

            if rec["state"] == "PENDING":
                age = bar_index - rec["placed_bar"]
                if age > self.ex["pending_expiry_bars"]:            # lines 13-15
                    self._cancel(rec, "EXPIRED_UNFILLED",
                                 detail=f"age={age} bars")
                    continue
                if bias != zone.bias:                                # lines 16-18
                    self._cancel(rec, "CANCELLED_BIAS_FLIP",
                                 detail=f"bias now {bias}")
                    continue
                if ticket not in pending:                            # line 19
                    rec["state"] = "FILLED"
                    rec["filled_bar"] = bar_index
                    self.audit("filled", zone, ticket=ticket, lot=rec["lot"])
                    continue

            if rec["state"] == "FILLED":                             # lines 21-23
                pos = open_pos.get(ticket)
                if pos is None:
                    rec["state"] = "CLOSED"
                    self.audit("closed", zone, ticket=ticket,
                               detail="closed at stop, target or manually")
                    continue
                held = bar_index - rec.get("filled_bar", bar_index)
                if held >= self.params["max_hold"]:
                    self._close_position(rec, pos)

    def _cancel(self, rec, new_state, detail=""):
        if self.ex["dry_run"]:
            rec["state"] = new_state
            self.audit(new_state.lower(), rec["zone"], detail="dry run " + detail)
            return
        res = mt5.order_send({"action": mt5.TRADE_ACTION_REMOVE,
                              "order": rec["ticket"]})
        ok = res is not None and res.retcode == mt5.TRADE_RETCODE_DONE
        rec["state"] = new_state if ok else "CANCEL_FAILED"
        self.audit(new_state.lower() if ok else "cancel_failed", rec["zone"],
                   ticket=rec["ticket"],
                   retcode=(res.retcode if res else "none"), detail=detail)

    def _close_position(self, rec, pos):
        if self.ex["dry_run"]:
            rec["state"] = "TIMED_OUT"
            self.audit("timed_out", rec["zone"], detail="dry run")
            return
        tick = mt5.symbol_info_tick(self.symbol)
        closing = (mt5.ORDER_TYPE_SELL if pos.type == mt5.POSITION_TYPE_BUY
                   else mt5.ORDER_TYPE_BUY)
        price = tick.bid if closing == mt5.ORDER_TYPE_SELL else tick.ask
        res = mt5.order_send({
            "action": mt5.TRADE_ACTION_DEAL, "symbol": self.symbol,
            "volume": pos.volume, "type": closing, "position": pos.ticket,
            "price": price, "deviation": self.ex["deviation_points"],
            "magic": self.ex["magic_number"], "comment": "L1 max_hold",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": self._filling_mode()})
        ok = res is not None and res.retcode == mt5.TRADE_RETCODE_DONE
        rec["state"] = "TIMED_OUT" if ok else "CLOSE_FAILED"
        self.audit("timed_out" if ok else "close_failed", rec["zone"],
                   ticket=pos.ticket,
                   retcode=(res.retcode if res else "none"))

    # ------------------------------------------------------------ reporting
    def summary(self):
        from collections import Counter
        return Counter(r["state"] for r in self.register.values())