# Live demo: Order Test (real orders on the Tickmill demo)

Written by `live_demo/checks/order_test.py`, run 2026-12-07 03:04 UTC. Steps 1-4: one 0.01 lot sell limit 50.00 above the bid (it cannot fill), SL 10.00 above it and TP 10.00 below it, placed, found, deleted and confirmed gone. Steps 5-8: one 0.01 lot market buy opened, found with its "in" deal, closed and confirmed gone with an "out" deal. Through the gateway's own order functions (`place_limit`, `my_orders_and_positions`, `cancel_order`, `position_deals`, `close_position`).

**Result: PASS** (8 of 8 steps). Algo Trading in the terminal: on.

| Step | Result | Detail |
|---|---|---|
| 1. place | PASS | sell limit 0.01 lot at 3829.25 (bid 3779.25), SL 3839.25, TP 3819.25, comment 'order_test 2026-12-07 05:04', filling IOC: MT5 10009 Request executed, ticket 393255878 |
| 2. on MT5 | PASS | found with magic 260001: sell limit 0.01 lot at 3829.25, SL 3839.25, TP 3819.25, comment 'order_test 2026-12-07 05:04', placed 2026-12-07 05:04:10 server |
| 3. delete | PASS | MT5 10009 Request executed |
| 4. gone | PASS | no longer listed; 0 deals (never filled) |
| 5. market buy | PASS | buy 0.01 lot at market (ask 3779.46), comment 'order_test buy 12-07 05:04' (26 characters), filling IOC: MT5 10009 Request executed, position 393255880, price 3779.46 |
| 6. position and in deal | PASS | listed with magic 260001: buy 0.01 lot at 3779.46, comment 'order_test buy 12-07 05:04', opened 2026-12-07 05:04:11 server; 1 in deal(s): price 3779.46, 2026-12-07 05:04:11 server |
| 7. close | PASS | MT5 10009 Request executed, price 3779.35 |
| 8. gone, out deal | PASS | no longer listed; 1 out deal(s): price 3779.35, reason 'program', profit -0.11 |
