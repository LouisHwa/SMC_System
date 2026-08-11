"""
Order path proof.

Places one pending limit order far from the current price so it cannot fill,
confirms the broker accepted it, then cancels it. Proves connectivity, lot
sizing, stops level compliance, order acceptance and cancellation without
waiting for a real setup to appear.

    python scripts/test_order.py             dry run, sends nothing
    python scripts/test_order.py --live      actually sends and cancels

Nothing can fill: the limit sits 5 percent away from market.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import MetaTrader5 as mt5

from layer1.params import PARAMS
from execution.broker import Broker

SYMBOL = "XAUUSD"
LIVE = "--live" in sys.argv


class FakeZone:
    """Stands in for a real zone so the same code path is exercised."""
    def __init__(self, entry, sl, tp):
        self.origin, self.bias, self.break_type = -1, "BULLISH", "TEST"
        self.entry, self.sl, self.tp = entry, sl, tp
        self.status, self.created, self.ended = "ACTIVE", 0, None
        self.top, self.bottom, self.size = entry, sl, entry - sl


broker = Broker(SYMBOL, PARAMS, {"dry_run": not LIVE, "risk_percent": 1.0})
acc = broker.connect()
info = broker.info
tick = mt5.symbol_info_tick(SYMBOL)

print("=" * 62)
print(f"account   : {acc.login} on {acc.server}")
print(f"equity    : {acc.equity} {acc.currency}")
print(f"mode      : {'LIVE' if LIVE else 'DRY RUN'}")
print("=" * 62)
print(f"bid / ask       : {tick.bid} / {tick.ask}")
print(f"digits / point  : {info.digits} / {info.point}")
print(f"volume min/step : {info.volume_min} / {info.volume_step}")
print(f"contract size   : {info.trade_contract_size}")
print(f"stops level     : {info.trade_stops_level} points "
      f"({info.trade_stops_level * info.point:.2f} USD)")
print(f"filling mode    : {info.filling_mode}")
print(f"trade allowed   : {mt5.terminal_info().trade_allowed}")

# a buy limit 5 percent below market, with a 10 USD stop, so it cannot fill
entry = round(tick.ask * 0.95, info.digits)
sl = round(entry - 10.0, info.digits)
tp = round(entry + 20.0, info.digits)
zone = FakeZone(entry, sl, tp)

lot = broker.compute_lot(entry, sl)
print(f"\nplanned order   : BUY LIMIT {lot} lots @ {entry}  "
      f"sl {sl}  tp {tp}")
print(f"risk check      : {lot * abs(entry - sl) * info.trade_contract_size:.2f} "
      f"{acc.currency} at 1 percent of {acc.equity}")

if lot <= 0:
    print("\nFAILED: computed lot is below the broker minimum.")
    broker.disconnect()
    sys.exit(1)

print("\nsubmitting...")
ticket = broker.submit_order(zone, bar_index=0)

if not LIVE:
    print("dry run complete. Nothing was sent. Re-run with --live.")
    broker.disconnect()
    sys.exit(0)

if ticket is None:
    print("SUBMIT FAILED. Check execution/audit_log.csv for the return code.")
    broker.disconnect()
    sys.exit(1)

print(f"ACCEPTED. ticket {ticket}")
orders = mt5.orders_get(symbol=SYMBOL) or []
mine = [o for o in orders if o.ticket == ticket]
if mine:
    o = mine[0]
    print(f"confirmed resting: type={o.type} vol={o.volume_current} "
          f"price={o.price_open} sl={o.sl} tp={o.tp} magic={o.magic}")
else:
    print("WARNING: order not visible in orders_get")

print("\nwaiting 5 seconds, then cancelling...")
time.sleep(5)

rec = broker.register[zone.origin]
broker._cancel(rec, "CANCELLED_TEST", detail="order path proof")
still = [o for o in (mt5.orders_get(symbol=SYMBOL) or []) if o.ticket == ticket]
print("cancelled." if not still else "WARNING: order still present")

print(f"\nregister: {dict(broker.summary())}")
print("audit log: execution/audit_log.csv")
broker.disconnect()