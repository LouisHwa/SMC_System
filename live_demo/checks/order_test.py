"""
Order test (Batch 3, test 2): one real order on the Tickmill demo, through the
gateway's own order functions. Run on a trading day when the market is open
(Monday after 07:00 Malaysia time), with Algo Trading on in the MT5 terminal:

    python -m live_demo.checks.order_test

1. Place one 0.01 lot sell limit 50.00 above the bid (far from the price, so it
   cannot fill), SL 10.00 above it, TP 10.00 below it, with MAGIC and a test
   comment (place_limit, the symbol's own filling mode).
2. Confirm it is on MT5 with that price, SL, TP, lot and comment
   (my_orders_and_positions, which lists only orders carrying MAGIC).
3. Delete it (cancel_order).
4. Confirm it is gone and never filled (my_orders_and_positions, position_deals).
5. Open a 0.01 lot market buy with MAGIC and a test comment (26 characters;
   see the comment note in mt5_gateway.py), in the symbol's
   filling mode (a test-only request, sent with the gateway's _send).
6. Confirm my_orders_and_positions lists the position and position_deals shows
   one "in" deal with its price.
7. Close it (close_position).
8. Confirm the position is gone and position_deals shows an "out" deal with
   reason "program".

If a step fails, the order is still deleted and the position still closed
before the test ends.
Writes live_demo/reports/order_test_report.md.
"""

import sys
import time
from datetime import datetime, timezone

from live_demo import live_params as lp
from live_demo import mt5_gateway as gw

REPORT = lp.REPORT_DIR / "order_test_report.md"
LOT, DISTANCE, STOPS = 0.01, 50.0, 10.0
STEPS = 8


def deals_of(position_id, entry):
    """position_deals() with the given entry ("in" or "out"), waiting up to 5 s for the deal history."""
    for _ in range(5):
        found = [d for d in gw.position_deals(position_id) if d["entry"] == entry]
        if found:
            return found
        time.sleep(1)
    return []


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    steps, ticket, deleted, position, closed = [], None, False, None, False

    def step(name, ok, detail):
        steps.append((name, ok, detail))
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
        return ok

    gw.connect()                                          # refuses anything but the demo account in .env
    try:
        now = datetime.now(timezone.utc)
        algo = gw.mt5.terminal_info().trade_allowed
        filling = {gw.mt5.ORDER_FILLING_FOK: "FOK", gw.mt5.ORDER_FILLING_IOC: "IOC",
                   gw.mt5.ORDER_FILLING_RETURN: "RETURN"}[gw._filling()]
        bid = gw.mt5.symbol_info_tick(lp.SYMBOL).bid
        price = round(bid + DISTANCE, 2)
        sl, tp = round(price + STOPS, 2), round(price - STOPS, 2)
        key = f"order_test {gw.server_now():%Y-%m-%d %H:%M}"          # 27 characters
        r = gw.place_limit(key, "BEARISH", price, sl, tp, LOT)
        ticket = r["order"] if r["ok"] else None
        if step("1. place", r["ok"], f"sell limit {LOT} lot at {price} (bid {bid}), SL {sl}, TP {tp}, comment "
                f"'{key}', filling {filling}: MT5 {r['retcode']} {r['reason']}" + (f", ticket {ticket}" if ticket else "")):
            found = [o for o in gw.my_orders_and_positions()["orders"] if o["ticket"] == ticket]
            o = found[0] if found else {}
            step("2. on MT5", bool(found) and o["price"] == price and o["sl"] == sl and o["tp"] == tp
                 and o["lot"] == LOT and o["key"] == key and o["type"] == "sell limit",
                 f"found with magic {lp.MAGIC}: {o['type']} {o['lot']} lot at {o['price']}, SL {o['sl']}, TP {o['tp']}, "
                 f"comment '{o['key']}', placed {o['placed']} server" if found else "not found among the magic-tagged orders")
            r = gw.cancel_order(ticket)
            deleted = r["ok"]
            step("3. delete", r["ok"], f"MT5 {r['retcode']} {r['reason']}")
            left = [o for o in gw.my_orders_and_positions()["orders"] if o["ticket"] == ticket]
            deals = gw.position_deals(ticket)
            step("4. gone", not left and not deals, f"{'still listed' if left else 'no longer listed'}; "
                 f"{len(deals)} deals (never filled)" if not deals else f"{len(deals)} deals: it filled")

        key = f"order_test buy {gw.server_now():%m-%d %H:%M}"            # 26 characters (31 was refused)
        ask = gw.mt5.symbol_info_tick(lp.SYMBOL).ask
        r = gw._send({"action": gw.mt5.TRADE_ACTION_DEAL, "symbol": lp.SYMBOL, "volume": LOT,
                      "type": gw.mt5.ORDER_TYPE_BUY, "price": ask, "deviation": lp.CLOSE_DEVIATION, "magic": lp.MAGIC,
                      "comment": key, "type_time": gw.mt5.ORDER_TIME_GTC, "type_filling": gw._filling()})
        position = r["order"] if r["ok"] else None        # on a hedging account the position id is the order ticket
        if step("5. market buy", r["ok"], f"buy {LOT} lot at market (ask {ask}), comment '{key}' ({len(key)} "
                f"characters), filling {filling}: MT5 {r['retcode']} {r['reason']}"
                + (f", position {position}, price {r['price']}" if position else "")):
            found = [p for p in gw.my_orders_and_positions()["positions"] if p["id"] == position]
            p = found[0] if found else {}
            ins = deals_of(position, "in")
            step("6. position and in deal", bool(found) and p["key"] == key and p["lot"] == LOT and len(ins) == 1,
                 (f"listed with magic {lp.MAGIC}: {p['type']} {p['lot']} lot at {p['price']}, comment '{p['key']}', "
                  f"opened {p['opened']} server" if found else "not listed among the magic-tagged positions")
                 + f"; {len(ins)} in deal(s)" + (f": price {ins[0]['price']}, {ins[0]['time']} server" if ins else ""))
            r = gw.close_position(position)
            closed = r["ok"]
            step("7. close", r["ok"], f"MT5 {r['retcode']} {r['reason']}" + (f", price {r['price']}" if r["ok"] else ""))
            left = [p for p in gw.my_orders_and_positions()["positions"] if p["id"] == position]
            outs = deals_of(position, "out")
            step("8. gone, out deal", not left and len(outs) == 1 and outs[0]["reason"] == "program",
                 f"{'still listed' if left else 'no longer listed'}; {len(outs)} out deal(s)"
                 + (f": price {outs[0]['price']}, reason '{outs[0]['reason']}', profit {outs[0]['profit']:+.2f}"
                    if outs else ""))
    finally:
        if ticket is not None and not deleted:            # never leave the test order behind
            r = gw.cancel_order(ticket)
            print(f"clean-up delete of ticket {ticket}: MT5 {r['retcode']} {r['reason']}")
        if position is not None and not closed:           # nor the test position
            r = gw.close_position(position)
            print(f"clean-up close of position {position}: MT5 {r['retcode']} {r['reason']}")
        gw.shutdown()

    ok = len(steps) == STEPS and all(s[1] for s in steps)
    print(f"\n{'PASS' if ok else 'FAIL'}: {sum(s[1] for s in steps)} of {STEPS} steps pass")
    lines = [
        "# Live demo: Order Test (real orders on the Tickmill demo)", "",
        f"Written by `live_demo/checks/order_test.py`, run {now:%Y-%m-%d %H:%M} UTC. Steps 1-4: one 0.01 lot sell "
        f"limit {DISTANCE:.2f} above the bid (it cannot fill), SL {STOPS:.2f} above it and TP {STOPS:.2f} below it, "
        "placed, found, deleted and confirmed gone. Steps 5-8: one 0.01 lot market buy opened, found with its "
        "\"in\" deal, closed and confirmed gone with an \"out\" deal. Through the gateway's own order functions "
        "(`place_limit`, `my_orders_and_positions`, `cancel_order`, `position_deals`, `close_position`).", "",
        f"**Result: {'PASS' if ok else 'FAIL'}** ({sum(s[1] for s in steps)} of {STEPS} steps). Algo Trading in the "
        f"terminal: {'on' if algo else 'OFF (MT5 refuses orders from Python until it is turned on)'}.", "",
        "| Step | Result | Detail |", "|---|---|---|",
        *[f"| {n} | {'PASS' if s else 'FAIL'} | {d} |" for n, s, d in steps], "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
