# Live demo: Loop Simulation

Written by `live_demo/checks/loop_sim.py`. No MT5 contact.

**Result: PASS.** Part 1 (Batch 1 loop): PASS. Part 2 (Batch 3 orders against a fake MT5 broker): 9 of 9 scenarios pass.

## Part 1: the loop

The real `main()` and Layer 1 in `live` mode with a scripted fake MT5 gateway and an empty fake broker. Loop 1: disconnected; loop 2: a batch of 3 closed candles, one in the daily break; loop 3: the same batch again; loop 4: Ctrl+C.

**PASS.** Expected events: startup, warm_up_done, go_live, mt5_disconnect, mt5_reconnect, candle_dropped, candle, candle, shutdown. Candle events: 2026-10-01 01:00:00, 2026-10-01 01:15:00 (each once).

| # | Time (UTC) | Event | Fields |
|---|---|---|---|
| 1 | 2026-12-06T09:01:51.013Z | startup | login_matches_env=True, server=SIMULATED, balance=10000.0, currency=USD, leverage=1000, filter=bilstm, mode=live, magic=260001, c=0.2, g=0.4, B=0.1, P=5, E=276 |
| 2 | 2026-12-06T09:01:51.825Z | warm_up_done | candles=2105, dropped=0, first=2026-08-31 01:00:00, last=2026-09-30 23:45:00, orders_replayed=7, runtime_s=0.1 |
| 3 | 2026-12-06T09:01:51.825Z | go_live | go_live_candle=2026-09-30 23:45:00, go_live_candle_utc=2026-09-30 20:45:00, active_zones_ignored=0, pending_orders_ignored=0 |
| 4 | 2026-12-06T09:01:51.862Z | mt5_disconnect | reason=terminal reports no connection to the trade server |
| 5 | 2026-12-06T09:01:51.862Z | mt5_reconnect | attempts=1 |
| 6 | 2026-12-06T09:01:51.868Z | candle_dropped | candle_time=2026-10-01 00:15:00, candle_time_utc=2026-09-30 21:15:00, reason=daily break 00:00-00:45 |
| 7 | 2026-12-06T09:01:51.897Z | candle | candle_time=2026-10-01 01:00:00, candle_time_utc=2026-09-30 22:00:00, open=4159.0, high=4162.4, low=4157.1, close=4161.2, tickvol=1500, index=2105, layer1_runtime_s=0.0 |
| 8 | 2026-12-06T09:01:51.903Z | candle | candle_time=2026-10-01 01:15:00, candle_time_utc=2026-09-30 22:15:00, open=4161.2, high=4163.1, low=4159.8, close=4162.0, tickvol=1400, index=2106, layer1_runtime_s=0.0 |
| 9 | 2026-12-06T09:01:51.903Z | shutdown |  |

## Part 2: real orders against a fake MT5 broker

The real gateway order functions (`place_limit`, `cancel_order`, `close_position`, `my_orders_and_positions`, `position_deals`, `symbol_specs`) run against a fake MetaTrader5 module that keeps orders, positions and deals; the real `process()` and `Trader` run on top. Layer 1 is replaced by a script of orders (Layer 1 itself is checked by the prefix and replay tests) and the decision by a fixed C ACCEPT, or a failing Yahoo download. The fake broker fills a buy limit when a candle's low reaches the entry and a sell limit when its high does, closes at SL or TP when a candle reaches them, closes at market at the bid (buy) or ask (bid + 0.08, sell), and refuses any filling mode but IOC, the only one XAUUSD allows on the Tickmill demo. Synthetic candles: open 4000, high 4001, low 3999, close 4000, every 15 minutes from Thu 2026-10-01 01:00 server time, skipping the daily break and weekends; candle 0 is 2026-10-01 01:00. Balance 10,000 USD, tick size 0.01, tick value 1.00, minimum lot and lot step 0.01. Go-live is candle 10 (candle 280 in scenario 5). Expected events were fixed before the first run; the sequence compares every event except `candle`.

| Scenario | Expected events (without `candle`) | Result |
|---|---|---|
| 1. Placed, filled, TP | layer1_order, decision, order_sent, mt5_fill, layer1_fill, mt5_close, layer1_exit | PASS |
| 2. Filled, SL | layer1_order, decision, order_sent, mt5_fill, layer1_fill, mt5_close, layer1_exit | PASS |
| 3. Cancelled by Layer 1 | layer1_order, decision, order_sent, layer1_cancel, order_cancelled | PASS |
| 4. max_hold | layer1_order, decision, order_sent, mt5_fill, layer1_fill, layer1_exit, mt5_close | PASS |
| 5. Restart with a position and pending orders on MT5 | mt5_recovered, mt5_recovered, mt5_recovered, mt5_recovered, mt5_unmatched, mt5_unmatched, order_cancelled, layer1_fill, layer1_exit, order_cancelled, layer1_cancel, order_cancelled, mt5_close | PASS |
| 6. Yahoo fails twice, then works | layer1_order, error, error, decision, order_sent | PASS |
| 7. Yahoo fails 3 times | layer1_order, error, error, error, order_skipped | PASS |
| 8. Lot sizing | layer1_order, decision, order_sent, layer1_order, decision, order_skipped | PASS |
| 9. Deal history one batch late | layer1_order, decision, order_sent, mt5_fill, layer1_fill, layer1_exit, mt5_close | PASS |

### 1. Placed, filled, TP: PASS

Buy limit 3995, SL 3990 ($5), TP 4005, confirmed on candle 11; candle 13 dips to 3994 (fill), candle 16 reaches 4006 (TP).

Expected: layer1_order, decision, order_sent, mt5_fill, layer1_fill, mt5_close, layer1_exit.

Logged: layer1_order, decision, order_sent, mt5_fill, layer1_fill, mt5_close, layer1_exit.

| Check | Result |
|---|---|
| order_sent lot 0.2 | PASS |
| request: buy limit, IOC filling, GTC, magic, comment = order key | PASS |
| mt5_fill at 3995 in candle 13 | PASS |
| mt5_close: TP at 4005, profit +200.00 | PASS |
| layer1_exit TP | PASS |
| nothing left on the broker | PASS |

Events other than `candle` (each is logged after the candle shown):

| # | After candle | Event | Fields |
|---|---|---|---|
| 1 | 11 (2026-10-01 03:45:00) | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 2 | 11 (2026-10-01 03:45:00) | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 3 | 11 (2026-10-01 03:45:00) | order_sent | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |
| 4 | 12 (2026-10-01 04:00:00) | mt5_fill | key=2026-10-01 03:00:00 BULLISH, ticket=1001, fill_price=3995.0, fill_time=2026-10-01 04:22:00, fill_candle=2026-10-01 04:15:00, lot=0.2, entry=3995.0 |
| 5 | 13 (2026-10-01 04:15:00) | layer1_fill | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, fill_time=2026-10-01 04:15:00 |
| 6 | 15 (2026-10-01 04:45:00) | mt5_close | key=2026-10-01 03:00:00 BULLISH, ticket=1001, exit=TP, close_price=4005.0, close_time=2026-10-01 05:12:00, profit=200.0, commission=0.0, swap=0.0, lot=0.2, fill_price=3995.0, fill_candle=2026-10-01 04:15:00, matched=True |
| 7 | 16 (2026-10-01 05:00:00) | layer1_exit | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, exit=TP, label=1, r_multiple=2.0, close_time=2026-10-01 05:00:00, fill_time=2026-10-01 04:15:00 |

<details><summary>Full event log: all 14 events, 7 of them candles</summary>

| # | Event | Fields |
|---|---|---|
| 1 | candle | candle_time=2026-10-01 03:45:00, candle_time_utc=2026-10-01 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=11, layer1_runtime_s=0.0 |
| 2 | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 3 | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 4 | order_sent | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |
| 5 | candle | candle_time=2026-10-01 04:00:00, candle_time_utc=2026-10-01 01:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=12, layer1_runtime_s=0.0 |
| 6 | mt5_fill | key=2026-10-01 03:00:00 BULLISH, ticket=1001, fill_price=3995.0, fill_time=2026-10-01 04:22:00, fill_candle=2026-10-01 04:15:00, lot=0.2, entry=3995.0 |
| 7 | candle | candle_time=2026-10-01 04:15:00, candle_time_utc=2026-10-01 01:15:00, open=4000.0, high=4001.0, low=3994.0, close=3996.0, tickvol=1000, index=13, layer1_runtime_s=0.0 |
| 8 | layer1_fill | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, fill_time=2026-10-01 04:15:00 |
| 9 | candle | candle_time=2026-10-01 04:30:00, candle_time_utc=2026-10-01 01:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=14, layer1_runtime_s=0.0 |
| 10 | candle | candle_time=2026-10-01 04:45:00, candle_time_utc=2026-10-01 01:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=15, layer1_runtime_s=0.0 |
| 11 | mt5_close | key=2026-10-01 03:00:00 BULLISH, ticket=1001, exit=TP, close_price=4005.0, close_time=2026-10-01 05:12:00, profit=200.0, commission=0.0, swap=0.0, lot=0.2, fill_price=3995.0, fill_candle=2026-10-01 04:15:00, matched=True |
| 12 | candle | candle_time=2026-10-01 05:00:00, candle_time_utc=2026-10-01 02:00:00, open=4000.0, high=4006.0, low=3999.0, close=4004.0, tickvol=1000, index=16, layer1_runtime_s=0.0 |
| 13 | layer1_exit | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, exit=TP, label=1, r_multiple=2.0, close_time=2026-10-01 05:00:00, fill_time=2026-10-01 04:15:00 |
| 14 | candle | candle_time=2026-10-01 05:15:00, candle_time_utc=2026-10-01 02:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=17, layer1_runtime_s=0.0 |

</details>

### 2. Filled, SL: PASS

Sell limit 4005, SL 4010 ($5), TP 3995, confirmed on candle 11; candle 13 reaches 4006 (fill), candle 15 reaches 4011 (SL).

Expected: layer1_order, decision, order_sent, mt5_fill, layer1_fill, mt5_close, layer1_exit.

Logged: layer1_order, decision, order_sent, mt5_fill, layer1_fill, mt5_close, layer1_exit.

| Check | Result |
|---|---|
| order_sent lot 0.2 | PASS |
| request: sell limit | PASS |
| mt5_close: SL at 4010, profit -100.00 | PASS |
| layer1_exit SL | PASS |
| nothing left on the broker | PASS |

Events other than `candle` (each is logged after the candle shown):

| # | After candle | Event | Fields |
|---|---|---|---|
| 1 | 11 (2026-10-01 03:45:00) | layer1_order | key=2026-10-01 03:00:00 BEARISH, k_time=2026-10-01 03:00:00, direction=BEARISH, confirm_time=2026-10-01 03:45:00, entry=4005.0, stop_loss=4010.0, take_profit=3995.0 |
| 2 | 11 (2026-10-01 03:45:00) | decision | key=2026-10-01 03:00:00 BEARISH, k_time=2026-10-01 03:00:00, direction=BEARISH, confirm_time=2026-10-01 03:45:00, entry=4005.0, stop_loss=4010.0, take_profit=3995.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 3 | 11 (2026-10-01 03:45:00) | order_sent | key=2026-10-01 03:00:00 BEARISH, k_time=2026-10-01 03:00:00, direction=BEARISH, confirm_time=2026-10-01 03:45:00, entry=4005.0, stop_loss=4010.0, take_profit=3995.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |
| 4 | 12 (2026-10-01 04:00:00) | mt5_fill | key=2026-10-01 03:00:00 BEARISH, ticket=1001, fill_price=4005.0, fill_time=2026-10-01 04:22:00, fill_candle=2026-10-01 04:15:00, lot=0.2, entry=4005.0 |
| 5 | 13 (2026-10-01 04:15:00) | layer1_fill | key=2026-10-01 03:00:00 BEARISH, k_time=2026-10-01 03:00:00, direction=BEARISH, confirm_time=2026-10-01 03:45:00, entry=4005.0, stop_loss=4010.0, take_profit=3995.0, fill_time=2026-10-01 04:15:00 |
| 6 | 14 (2026-10-01 04:30:00) | mt5_close | key=2026-10-01 03:00:00 BEARISH, ticket=1001, exit=SL, close_price=4010.0, close_time=2026-10-01 04:57:00, profit=-100.0, commission=0.0, swap=0.0, lot=0.2, fill_price=4005.0, fill_candle=2026-10-01 04:15:00, matched=True |
| 7 | 15 (2026-10-01 04:45:00) | layer1_exit | key=2026-10-01 03:00:00 BEARISH, k_time=2026-10-01 03:00:00, direction=BEARISH, confirm_time=2026-10-01 03:45:00, entry=4005.0, stop_loss=4010.0, take_profit=3995.0, exit=SL, label=0, r_multiple=-1.0, close_time=2026-10-01 04:45:00, fill_time=2026-10-01 04:15:00 |

<details><summary>Full event log: all 13 events, 6 of them candles</summary>

| # | Event | Fields |
|---|---|---|
| 1 | candle | candle_time=2026-10-01 03:45:00, candle_time_utc=2026-10-01 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=11, layer1_runtime_s=0.0 |
| 2 | layer1_order | key=2026-10-01 03:00:00 BEARISH, k_time=2026-10-01 03:00:00, direction=BEARISH, confirm_time=2026-10-01 03:45:00, entry=4005.0, stop_loss=4010.0, take_profit=3995.0 |
| 3 | decision | key=2026-10-01 03:00:00 BEARISH, k_time=2026-10-01 03:00:00, direction=BEARISH, confirm_time=2026-10-01 03:45:00, entry=4005.0, stop_loss=4010.0, take_profit=3995.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 4 | order_sent | key=2026-10-01 03:00:00 BEARISH, k_time=2026-10-01 03:00:00, direction=BEARISH, confirm_time=2026-10-01 03:45:00, entry=4005.0, stop_loss=4010.0, take_profit=3995.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |
| 5 | candle | candle_time=2026-10-01 04:00:00, candle_time_utc=2026-10-01 01:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=12, layer1_runtime_s=0.0 |
| 6 | mt5_fill | key=2026-10-01 03:00:00 BEARISH, ticket=1001, fill_price=4005.0, fill_time=2026-10-01 04:22:00, fill_candle=2026-10-01 04:15:00, lot=0.2, entry=4005.0 |
| 7 | candle | candle_time=2026-10-01 04:15:00, candle_time_utc=2026-10-01 01:15:00, open=4000.0, high=4006.0, low=3999.0, close=4004.0, tickvol=1000, index=13, layer1_runtime_s=0.0 |
| 8 | layer1_fill | key=2026-10-01 03:00:00 BEARISH, k_time=2026-10-01 03:00:00, direction=BEARISH, confirm_time=2026-10-01 03:45:00, entry=4005.0, stop_loss=4010.0, take_profit=3995.0, fill_time=2026-10-01 04:15:00 |
| 9 | candle | candle_time=2026-10-01 04:30:00, candle_time_utc=2026-10-01 01:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=14, layer1_runtime_s=0.0 |
| 10 | mt5_close | key=2026-10-01 03:00:00 BEARISH, ticket=1001, exit=SL, close_price=4010.0, close_time=2026-10-01 04:57:00, profit=-100.0, commission=0.0, swap=0.0, lot=0.2, fill_price=4005.0, fill_candle=2026-10-01 04:15:00, matched=True |
| 11 | candle | candle_time=2026-10-01 04:45:00, candle_time_utc=2026-10-01 01:45:00, open=4000.0, high=4011.0, low=4001.0, close=4008.0, tickvol=1000, index=15, layer1_runtime_s=0.0 |
| 12 | layer1_exit | key=2026-10-01 03:00:00 BEARISH, k_time=2026-10-01 03:00:00, direction=BEARISH, confirm_time=2026-10-01 03:45:00, entry=4005.0, stop_loss=4010.0, take_profit=3995.0, exit=SL, label=0, r_multiple=-1.0, close_time=2026-10-01 04:45:00, fill_time=2026-10-01 04:15:00 |
| 13 | candle | candle_time=2026-10-01 05:00:00, candle_time_utc=2026-10-01 02:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=16, layer1_runtime_s=0.0 |

</details>

### 3. Cancelled by Layer 1: PASS

Buy limit 3995 confirmed on candle 11, never reached; Layer 1 cancels it on candle 14.

Expected: layer1_order, decision, order_sent, layer1_cancel, order_cancelled.

Logged: layer1_order, decision, order_sent, layer1_cancel, order_cancelled.

| Check | Result |
|---|---|
| order_cancelled on candle 14, reason Layer 1 order CANCELLED | PASS |
| request: remove | PASS |
| nothing left on the broker | PASS |

Events other than `candle` (each is logged after the candle shown):

| # | After candle | Event | Fields |
|---|---|---|---|
| 1 | 11 (2026-10-01 03:45:00) | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 2 | 11 (2026-10-01 03:45:00) | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 3 | 11 (2026-10-01 03:45:00) | order_sent | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |
| 4 | 14 (2026-10-01 04:30:00) | layer1_cancel | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, status=CANCELLED, candle_time=2026-10-01 04:30:00 |
| 5 | 14 (2026-10-01 04:30:00) | order_cancelled | key=2026-10-01 03:00:00 BULLISH, ticket=1001, reason=Layer 1 order CANCELLED |

<details><summary>Full event log: all 10 events, 5 of them candles</summary>

| # | Event | Fields |
|---|---|---|
| 1 | candle | candle_time=2026-10-01 03:45:00, candle_time_utc=2026-10-01 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=11, layer1_runtime_s=0.0 |
| 2 | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 3 | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 4 | order_sent | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |
| 5 | candle | candle_time=2026-10-01 04:00:00, candle_time_utc=2026-10-01 01:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=12, layer1_runtime_s=0.0 |
| 6 | candle | candle_time=2026-10-01 04:15:00, candle_time_utc=2026-10-01 01:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=13, layer1_runtime_s=0.0 |
| 7 | candle | candle_time=2026-10-01 04:30:00, candle_time_utc=2026-10-01 01:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=14, layer1_runtime_s=0.0 |
| 8 | layer1_cancel | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, status=CANCELLED, candle_time=2026-10-01 04:30:00 |
| 9 | order_cancelled | key=2026-10-01 03:00:00 BULLISH, ticket=1001, reason=Layer 1 order CANCELLED |
| 10 | candle | candle_time=2026-10-01 04:45:00, candle_time_utc=2026-10-01 01:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=15, layer1_runtime_s=0.0 |

</details>

### 4. max_hold: PASS

Buy limit 3995 filled in candle 13 (2026-10-01 04:15:00); prices then stay between SL and TP. The fill candle is candle 1, so candle 288 (2026-10-06 04:00:00, after a weekend that does not count) is the 276th.

Expected: layer1_order, decision, order_sent, mt5_fill, layer1_fill, layer1_exit, mt5_close.

Logged: layer1_order, decision, order_sent, mt5_fill, layer1_fill, layer1_exit, mt5_close.

| Check | Result |
|---|---|
| no close up to candle 287 (275 held); mt5_close after candle 288 | PASS |
| mt5_close: max_hold, 276 candles held, at the bid 4000, profit +100.00 | PASS |
| layer1_exit max_hold on candle 288 | PASS |
| request: market sell closing the position, IOC, deviation 20 | PASS |
| nothing left on the broker | PASS |

Events other than `candle` (each is logged after the candle shown):

| # | After candle | Event | Fields |
|---|---|---|---|
| 1 | 11 (2026-10-01 03:45:00) | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 2 | 11 (2026-10-01 03:45:00) | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 3 | 11 (2026-10-01 03:45:00) | order_sent | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |
| 4 | 12 (2026-10-01 04:00:00) | mt5_fill | key=2026-10-01 03:00:00 BULLISH, ticket=1001, fill_price=3995.0, fill_time=2026-10-01 04:22:00, fill_candle=2026-10-01 04:15:00, lot=0.2, entry=3995.0 |
| 5 | 13 (2026-10-01 04:15:00) | layer1_fill | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, fill_time=2026-10-01 04:15:00 |
| 6 | 288 (2026-10-06 04:00:00) | layer1_exit | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, exit=max_hold, label=1, r_multiple=0.984, close_time=2026-10-06 04:00:00, fill_time=2026-10-01 04:15:00 |
| 7 | 288 (2026-10-06 04:00:00) | mt5_close | key=2026-10-01 03:00:00 BULLISH, ticket=1001, exit=max_hold, close_price=4000.0, close_time=2026-10-06 04:15:10, profit=100.0, commission=0.0, swap=0.0, lot=0.2, fill_price=3995.0, fill_candle=2026-10-01 04:15:00, matched=True, candles_held=276 |

<details><summary>Full event log: all 287 events, 280 of them candles</summary>

| # | Event | Fields |
|---|---|---|
| 1 | candle | candle_time=2026-10-01 03:45:00, candle_time_utc=2026-10-01 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=11, layer1_runtime_s=0.0 |
| 2 | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 3 | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 4 | order_sent | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |
| 5 | candle | candle_time=2026-10-01 04:00:00, candle_time_utc=2026-10-01 01:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=12, layer1_runtime_s=0.0 |
| 6 | mt5_fill | key=2026-10-01 03:00:00 BULLISH, ticket=1001, fill_price=3995.0, fill_time=2026-10-01 04:22:00, fill_candle=2026-10-01 04:15:00, lot=0.2, entry=3995.0 |
| 7 | candle | candle_time=2026-10-01 04:15:00, candle_time_utc=2026-10-01 01:15:00, open=4000.0, high=4001.0, low=3994.0, close=3996.0, tickvol=1000, index=13, layer1_runtime_s=0.0 |
| 8 | layer1_fill | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, fill_time=2026-10-01 04:15:00 |
| 9 | candle | candle_time=2026-10-01 04:30:00, candle_time_utc=2026-10-01 01:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=14, layer1_runtime_s=0.0 |
| 10 | candle | candle_time=2026-10-01 04:45:00, candle_time_utc=2026-10-01 01:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=15, layer1_runtime_s=0.0 |
| 11 | candle | candle_time=2026-10-01 05:00:00, candle_time_utc=2026-10-01 02:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=16, layer1_runtime_s=0.0 |
| 12 | candle | candle_time=2026-10-01 05:15:00, candle_time_utc=2026-10-01 02:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=17, layer1_runtime_s=0.0 |
| 13 | candle | candle_time=2026-10-01 05:30:00, candle_time_utc=2026-10-01 02:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=18, layer1_runtime_s=0.0 |
| 14 | candle | candle_time=2026-10-01 05:45:00, candle_time_utc=2026-10-01 02:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=19, layer1_runtime_s=0.0 |
| 15 | candle | candle_time=2026-10-01 06:00:00, candle_time_utc=2026-10-01 03:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=20, layer1_runtime_s=0.0 |
| 16 | candle | candle_time=2026-10-01 06:15:00, candle_time_utc=2026-10-01 03:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=21, layer1_runtime_s=0.0 |
| 17 | candle | candle_time=2026-10-01 06:30:00, candle_time_utc=2026-10-01 03:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=22, layer1_runtime_s=0.0 |
| 18 | candle | candle_time=2026-10-01 06:45:00, candle_time_utc=2026-10-01 03:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=23, layer1_runtime_s=0.0 |
| 19 | candle | candle_time=2026-10-01 07:00:00, candle_time_utc=2026-10-01 04:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=24, layer1_runtime_s=0.0 |
| 20 | candle | candle_time=2026-10-01 07:15:00, candle_time_utc=2026-10-01 04:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=25, layer1_runtime_s=0.0 |
| 21 | candle | candle_time=2026-10-01 07:30:00, candle_time_utc=2026-10-01 04:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=26, layer1_runtime_s=0.0 |
| 22 | candle | candle_time=2026-10-01 07:45:00, candle_time_utc=2026-10-01 04:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=27, layer1_runtime_s=0.0 |
| 23 | candle | candle_time=2026-10-01 08:00:00, candle_time_utc=2026-10-01 05:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=28, layer1_runtime_s=0.0 |
| 24 | candle | candle_time=2026-10-01 08:15:00, candle_time_utc=2026-10-01 05:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=29, layer1_runtime_s=0.0 |
| 25 | candle | candle_time=2026-10-01 08:30:00, candle_time_utc=2026-10-01 05:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=30, layer1_runtime_s=0.0 |
| 26 | candle | candle_time=2026-10-01 08:45:00, candle_time_utc=2026-10-01 05:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=31, layer1_runtime_s=0.0 |
| 27 | candle | candle_time=2026-10-01 09:00:00, candle_time_utc=2026-10-01 06:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=32, layer1_runtime_s=0.0 |
| 28 | candle | candle_time=2026-10-01 09:15:00, candle_time_utc=2026-10-01 06:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=33, layer1_runtime_s=0.0 |
| 29 | candle | candle_time=2026-10-01 09:30:00, candle_time_utc=2026-10-01 06:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=34, layer1_runtime_s=0.0 |
| 30 | candle | candle_time=2026-10-01 09:45:00, candle_time_utc=2026-10-01 06:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=35, layer1_runtime_s=0.0 |
| 31 | candle | candle_time=2026-10-01 10:00:00, candle_time_utc=2026-10-01 07:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=36, layer1_runtime_s=0.0 |
| 32 | candle | candle_time=2026-10-01 10:15:00, candle_time_utc=2026-10-01 07:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=37, layer1_runtime_s=0.0 |
| 33 | candle | candle_time=2026-10-01 10:30:00, candle_time_utc=2026-10-01 07:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=38, layer1_runtime_s=0.0 |
| 34 | candle | candle_time=2026-10-01 10:45:00, candle_time_utc=2026-10-01 07:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=39, layer1_runtime_s=0.0 |
| 35 | candle | candle_time=2026-10-01 11:00:00, candle_time_utc=2026-10-01 08:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=40, layer1_runtime_s=0.0 |
| 36 | candle | candle_time=2026-10-01 11:15:00, candle_time_utc=2026-10-01 08:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=41, layer1_runtime_s=0.0 |
| 37 | candle | candle_time=2026-10-01 11:30:00, candle_time_utc=2026-10-01 08:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=42, layer1_runtime_s=0.0 |
| 38 | candle | candle_time=2026-10-01 11:45:00, candle_time_utc=2026-10-01 08:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=43, layer1_runtime_s=0.0 |
| 39 | candle | candle_time=2026-10-01 12:00:00, candle_time_utc=2026-10-01 09:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=44, layer1_runtime_s=0.0 |
| 40 | candle | candle_time=2026-10-01 12:15:00, candle_time_utc=2026-10-01 09:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=45, layer1_runtime_s=0.0 |
| 41 | candle | candle_time=2026-10-01 12:30:00, candle_time_utc=2026-10-01 09:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=46, layer1_runtime_s=0.0 |
| 42 | candle | candle_time=2026-10-01 12:45:00, candle_time_utc=2026-10-01 09:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=47, layer1_runtime_s=0.0 |
| 43 | candle | candle_time=2026-10-01 13:00:00, candle_time_utc=2026-10-01 10:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=48, layer1_runtime_s=0.0 |
| 44 | candle | candle_time=2026-10-01 13:15:00, candle_time_utc=2026-10-01 10:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=49, layer1_runtime_s=0.0 |
| 45 | candle | candle_time=2026-10-01 13:30:00, candle_time_utc=2026-10-01 10:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=50, layer1_runtime_s=0.0 |
| 46 | candle | candle_time=2026-10-01 13:45:00, candle_time_utc=2026-10-01 10:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=51, layer1_runtime_s=0.0 |
| 47 | candle | candle_time=2026-10-01 14:00:00, candle_time_utc=2026-10-01 11:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=52, layer1_runtime_s=0.0 |
| 48 | candle | candle_time=2026-10-01 14:15:00, candle_time_utc=2026-10-01 11:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=53, layer1_runtime_s=0.0 |
| 49 | candle | candle_time=2026-10-01 14:30:00, candle_time_utc=2026-10-01 11:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=54, layer1_runtime_s=0.0 |
| 50 | candle | candle_time=2026-10-01 14:45:00, candle_time_utc=2026-10-01 11:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=55, layer1_runtime_s=0.0 |
| 51 | candle | candle_time=2026-10-01 15:00:00, candle_time_utc=2026-10-01 12:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=56, layer1_runtime_s=0.0 |
| 52 | candle | candle_time=2026-10-01 15:15:00, candle_time_utc=2026-10-01 12:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=57, layer1_runtime_s=0.0 |
| 53 | candle | candle_time=2026-10-01 15:30:00, candle_time_utc=2026-10-01 12:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=58, layer1_runtime_s=0.0 |
| 54 | candle | candle_time=2026-10-01 15:45:00, candle_time_utc=2026-10-01 12:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=59, layer1_runtime_s=0.0 |
| 55 | candle | candle_time=2026-10-01 16:00:00, candle_time_utc=2026-10-01 13:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=60, layer1_runtime_s=0.0 |
| 56 | candle | candle_time=2026-10-01 16:15:00, candle_time_utc=2026-10-01 13:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=61, layer1_runtime_s=0.0 |
| 57 | candle | candle_time=2026-10-01 16:30:00, candle_time_utc=2026-10-01 13:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=62, layer1_runtime_s=0.0 |
| 58 | candle | candle_time=2026-10-01 16:45:00, candle_time_utc=2026-10-01 13:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=63, layer1_runtime_s=0.0 |
| 59 | candle | candle_time=2026-10-01 17:00:00, candle_time_utc=2026-10-01 14:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=64, layer1_runtime_s=0.0 |
| 60 | candle | candle_time=2026-10-01 17:15:00, candle_time_utc=2026-10-01 14:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=65, layer1_runtime_s=0.0 |
| 61 | candle | candle_time=2026-10-01 17:30:00, candle_time_utc=2026-10-01 14:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=66, layer1_runtime_s=0.0 |
| 62 | candle | candle_time=2026-10-01 17:45:00, candle_time_utc=2026-10-01 14:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=67, layer1_runtime_s=0.0 |
| 63 | candle | candle_time=2026-10-01 18:00:00, candle_time_utc=2026-10-01 15:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=68, layer1_runtime_s=0.0 |
| 64 | candle | candle_time=2026-10-01 18:15:00, candle_time_utc=2026-10-01 15:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=69, layer1_runtime_s=0.0 |
| 65 | candle | candle_time=2026-10-01 18:30:00, candle_time_utc=2026-10-01 15:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=70, layer1_runtime_s=0.0 |
| 66 | candle | candle_time=2026-10-01 18:45:00, candle_time_utc=2026-10-01 15:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=71, layer1_runtime_s=0.0 |
| 67 | candle | candle_time=2026-10-01 19:00:00, candle_time_utc=2026-10-01 16:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=72, layer1_runtime_s=0.0 |
| 68 | candle | candle_time=2026-10-01 19:15:00, candle_time_utc=2026-10-01 16:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=73, layer1_runtime_s=0.0 |
| 69 | candle | candle_time=2026-10-01 19:30:00, candle_time_utc=2026-10-01 16:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=74, layer1_runtime_s=0.0 |
| 70 | candle | candle_time=2026-10-01 19:45:00, candle_time_utc=2026-10-01 16:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=75, layer1_runtime_s=0.0 |
| 71 | candle | candle_time=2026-10-01 20:00:00, candle_time_utc=2026-10-01 17:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=76, layer1_runtime_s=0.0 |
| 72 | candle | candle_time=2026-10-01 20:15:00, candle_time_utc=2026-10-01 17:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=77, layer1_runtime_s=0.0 |
| 73 | candle | candle_time=2026-10-01 20:30:00, candle_time_utc=2026-10-01 17:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=78, layer1_runtime_s=0.0 |
| 74 | candle | candle_time=2026-10-01 20:45:00, candle_time_utc=2026-10-01 17:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=79, layer1_runtime_s=0.0 |
| 75 | candle | candle_time=2026-10-01 21:00:00, candle_time_utc=2026-10-01 18:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=80, layer1_runtime_s=0.0 |
| 76 | candle | candle_time=2026-10-01 21:15:00, candle_time_utc=2026-10-01 18:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=81, layer1_runtime_s=0.0 |
| 77 | candle | candle_time=2026-10-01 21:30:00, candle_time_utc=2026-10-01 18:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=82, layer1_runtime_s=0.0 |
| 78 | candle | candle_time=2026-10-01 21:45:00, candle_time_utc=2026-10-01 18:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=83, layer1_runtime_s=0.0 |
| 79 | candle | candle_time=2026-10-01 22:00:00, candle_time_utc=2026-10-01 19:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=84, layer1_runtime_s=0.0 |
| 80 | candle | candle_time=2026-10-01 22:15:00, candle_time_utc=2026-10-01 19:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=85, layer1_runtime_s=0.0 |
| 81 | candle | candle_time=2026-10-01 22:30:00, candle_time_utc=2026-10-01 19:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=86, layer1_runtime_s=0.0 |
| 82 | candle | candle_time=2026-10-01 22:45:00, candle_time_utc=2026-10-01 19:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=87, layer1_runtime_s=0.0 |
| 83 | candle | candle_time=2026-10-01 23:00:00, candle_time_utc=2026-10-01 20:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=88, layer1_runtime_s=0.0 |
| 84 | candle | candle_time=2026-10-01 23:15:00, candle_time_utc=2026-10-01 20:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=89, layer1_runtime_s=0.0 |
| 85 | candle | candle_time=2026-10-01 23:30:00, candle_time_utc=2026-10-01 20:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=90, layer1_runtime_s=0.0 |
| 86 | candle | candle_time=2026-10-01 23:45:00, candle_time_utc=2026-10-01 20:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=91, layer1_runtime_s=0.0 |
| 87 | candle | candle_time=2026-10-02 01:00:00, candle_time_utc=2026-10-01 22:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=92, layer1_runtime_s=0.0 |
| 88 | candle | candle_time=2026-10-02 01:15:00, candle_time_utc=2026-10-01 22:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=93, layer1_runtime_s=0.0 |
| 89 | candle | candle_time=2026-10-02 01:30:00, candle_time_utc=2026-10-01 22:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=94, layer1_runtime_s=0.0 |
| 90 | candle | candle_time=2026-10-02 01:45:00, candle_time_utc=2026-10-01 22:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=95, layer1_runtime_s=0.0 |
| 91 | candle | candle_time=2026-10-02 02:00:00, candle_time_utc=2026-10-01 23:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=96, layer1_runtime_s=0.0 |
| 92 | candle | candle_time=2026-10-02 02:15:00, candle_time_utc=2026-10-01 23:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=97, layer1_runtime_s=0.0 |
| 93 | candle | candle_time=2026-10-02 02:30:00, candle_time_utc=2026-10-01 23:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=98, layer1_runtime_s=0.0 |
| 94 | candle | candle_time=2026-10-02 02:45:00, candle_time_utc=2026-10-01 23:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=99, layer1_runtime_s=0.0 |
| 95 | candle | candle_time=2026-10-02 03:00:00, candle_time_utc=2026-10-02 00:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=100, layer1_runtime_s=0.0 |
| 96 | candle | candle_time=2026-10-02 03:15:00, candle_time_utc=2026-10-02 00:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=101, layer1_runtime_s=0.0 |
| 97 | candle | candle_time=2026-10-02 03:30:00, candle_time_utc=2026-10-02 00:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=102, layer1_runtime_s=0.0 |
| 98 | candle | candle_time=2026-10-02 03:45:00, candle_time_utc=2026-10-02 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=103, layer1_runtime_s=0.0 |
| 99 | candle | candle_time=2026-10-02 04:00:00, candle_time_utc=2026-10-02 01:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=104, layer1_runtime_s=0.0 |
| 100 | candle | candle_time=2026-10-02 04:15:00, candle_time_utc=2026-10-02 01:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=105, layer1_runtime_s=0.0 |
| 101 | candle | candle_time=2026-10-02 04:30:00, candle_time_utc=2026-10-02 01:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=106, layer1_runtime_s=0.0 |
| 102 | candle | candle_time=2026-10-02 04:45:00, candle_time_utc=2026-10-02 01:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=107, layer1_runtime_s=0.0 |
| 103 | candle | candle_time=2026-10-02 05:00:00, candle_time_utc=2026-10-02 02:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=108, layer1_runtime_s=0.0 |
| 104 | candle | candle_time=2026-10-02 05:15:00, candle_time_utc=2026-10-02 02:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=109, layer1_runtime_s=0.0 |
| 105 | candle | candle_time=2026-10-02 05:30:00, candle_time_utc=2026-10-02 02:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=110, layer1_runtime_s=0.0 |
| 106 | candle | candle_time=2026-10-02 05:45:00, candle_time_utc=2026-10-02 02:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=111, layer1_runtime_s=0.0 |
| 107 | candle | candle_time=2026-10-02 06:00:00, candle_time_utc=2026-10-02 03:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=112, layer1_runtime_s=0.0 |
| 108 | candle | candle_time=2026-10-02 06:15:00, candle_time_utc=2026-10-02 03:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=113, layer1_runtime_s=0.0 |
| 109 | candle | candle_time=2026-10-02 06:30:00, candle_time_utc=2026-10-02 03:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=114, layer1_runtime_s=0.0 |
| 110 | candle | candle_time=2026-10-02 06:45:00, candle_time_utc=2026-10-02 03:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=115, layer1_runtime_s=0.0 |
| 111 | candle | candle_time=2026-10-02 07:00:00, candle_time_utc=2026-10-02 04:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=116, layer1_runtime_s=0.0 |
| 112 | candle | candle_time=2026-10-02 07:15:00, candle_time_utc=2026-10-02 04:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=117, layer1_runtime_s=0.0 |
| 113 | candle | candle_time=2026-10-02 07:30:00, candle_time_utc=2026-10-02 04:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=118, layer1_runtime_s=0.0 |
| 114 | candle | candle_time=2026-10-02 07:45:00, candle_time_utc=2026-10-02 04:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=119, layer1_runtime_s=0.0 |
| 115 | candle | candle_time=2026-10-02 08:00:00, candle_time_utc=2026-10-02 05:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=120, layer1_runtime_s=0.0 |
| 116 | candle | candle_time=2026-10-02 08:15:00, candle_time_utc=2026-10-02 05:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=121, layer1_runtime_s=0.0 |
| 117 | candle | candle_time=2026-10-02 08:30:00, candle_time_utc=2026-10-02 05:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=122, layer1_runtime_s=0.0 |
| 118 | candle | candle_time=2026-10-02 08:45:00, candle_time_utc=2026-10-02 05:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=123, layer1_runtime_s=0.0 |
| 119 | candle | candle_time=2026-10-02 09:00:00, candle_time_utc=2026-10-02 06:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=124, layer1_runtime_s=0.0 |
| 120 | candle | candle_time=2026-10-02 09:15:00, candle_time_utc=2026-10-02 06:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=125, layer1_runtime_s=0.0 |
| 121 | candle | candle_time=2026-10-02 09:30:00, candle_time_utc=2026-10-02 06:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=126, layer1_runtime_s=0.0 |
| 122 | candle | candle_time=2026-10-02 09:45:00, candle_time_utc=2026-10-02 06:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=127, layer1_runtime_s=0.0 |
| 123 | candle | candle_time=2026-10-02 10:00:00, candle_time_utc=2026-10-02 07:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=128, layer1_runtime_s=0.0 |
| 124 | candle | candle_time=2026-10-02 10:15:00, candle_time_utc=2026-10-02 07:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=129, layer1_runtime_s=0.0 |
| 125 | candle | candle_time=2026-10-02 10:30:00, candle_time_utc=2026-10-02 07:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=130, layer1_runtime_s=0.0 |
| 126 | candle | candle_time=2026-10-02 10:45:00, candle_time_utc=2026-10-02 07:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=131, layer1_runtime_s=0.0 |
| 127 | candle | candle_time=2026-10-02 11:00:00, candle_time_utc=2026-10-02 08:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=132, layer1_runtime_s=0.0 |
| 128 | candle | candle_time=2026-10-02 11:15:00, candle_time_utc=2026-10-02 08:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=133, layer1_runtime_s=0.0 |
| 129 | candle | candle_time=2026-10-02 11:30:00, candle_time_utc=2026-10-02 08:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=134, layer1_runtime_s=0.0 |
| 130 | candle | candle_time=2026-10-02 11:45:00, candle_time_utc=2026-10-02 08:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=135, layer1_runtime_s=0.0 |
| 131 | candle | candle_time=2026-10-02 12:00:00, candle_time_utc=2026-10-02 09:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=136, layer1_runtime_s=0.0 |
| 132 | candle | candle_time=2026-10-02 12:15:00, candle_time_utc=2026-10-02 09:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=137, layer1_runtime_s=0.0 |
| 133 | candle | candle_time=2026-10-02 12:30:00, candle_time_utc=2026-10-02 09:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=138, layer1_runtime_s=0.0 |
| 134 | candle | candle_time=2026-10-02 12:45:00, candle_time_utc=2026-10-02 09:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=139, layer1_runtime_s=0.0 |
| 135 | candle | candle_time=2026-10-02 13:00:00, candle_time_utc=2026-10-02 10:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=140, layer1_runtime_s=0.0 |
| 136 | candle | candle_time=2026-10-02 13:15:00, candle_time_utc=2026-10-02 10:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=141, layer1_runtime_s=0.0 |
| 137 | candle | candle_time=2026-10-02 13:30:00, candle_time_utc=2026-10-02 10:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=142, layer1_runtime_s=0.0 |
| 138 | candle | candle_time=2026-10-02 13:45:00, candle_time_utc=2026-10-02 10:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=143, layer1_runtime_s=0.0 |
| 139 | candle | candle_time=2026-10-02 14:00:00, candle_time_utc=2026-10-02 11:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=144, layer1_runtime_s=0.0 |
| 140 | candle | candle_time=2026-10-02 14:15:00, candle_time_utc=2026-10-02 11:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=145, layer1_runtime_s=0.0 |
| 141 | candle | candle_time=2026-10-02 14:30:00, candle_time_utc=2026-10-02 11:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=146, layer1_runtime_s=0.0 |
| 142 | candle | candle_time=2026-10-02 14:45:00, candle_time_utc=2026-10-02 11:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=147, layer1_runtime_s=0.0 |
| 143 | candle | candle_time=2026-10-02 15:00:00, candle_time_utc=2026-10-02 12:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=148, layer1_runtime_s=0.0 |
| 144 | candle | candle_time=2026-10-02 15:15:00, candle_time_utc=2026-10-02 12:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=149, layer1_runtime_s=0.0 |
| 145 | candle | candle_time=2026-10-02 15:30:00, candle_time_utc=2026-10-02 12:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=150, layer1_runtime_s=0.0 |
| 146 | candle | candle_time=2026-10-02 15:45:00, candle_time_utc=2026-10-02 12:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=151, layer1_runtime_s=0.0 |
| 147 | candle | candle_time=2026-10-02 16:00:00, candle_time_utc=2026-10-02 13:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=152, layer1_runtime_s=0.0 |
| 148 | candle | candle_time=2026-10-02 16:15:00, candle_time_utc=2026-10-02 13:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=153, layer1_runtime_s=0.0 |
| 149 | candle | candle_time=2026-10-02 16:30:00, candle_time_utc=2026-10-02 13:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=154, layer1_runtime_s=0.0 |
| 150 | candle | candle_time=2026-10-02 16:45:00, candle_time_utc=2026-10-02 13:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=155, layer1_runtime_s=0.0 |
| 151 | candle | candle_time=2026-10-02 17:00:00, candle_time_utc=2026-10-02 14:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=156, layer1_runtime_s=0.0 |
| 152 | candle | candle_time=2026-10-02 17:15:00, candle_time_utc=2026-10-02 14:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=157, layer1_runtime_s=0.0 |
| 153 | candle | candle_time=2026-10-02 17:30:00, candle_time_utc=2026-10-02 14:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=158, layer1_runtime_s=0.0 |
| 154 | candle | candle_time=2026-10-02 17:45:00, candle_time_utc=2026-10-02 14:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=159, layer1_runtime_s=0.0 |
| 155 | candle | candle_time=2026-10-02 18:00:00, candle_time_utc=2026-10-02 15:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=160, layer1_runtime_s=0.0 |
| 156 | candle | candle_time=2026-10-02 18:15:00, candle_time_utc=2026-10-02 15:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=161, layer1_runtime_s=0.0 |
| 157 | candle | candle_time=2026-10-02 18:30:00, candle_time_utc=2026-10-02 15:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=162, layer1_runtime_s=0.0 |
| 158 | candle | candle_time=2026-10-02 18:45:00, candle_time_utc=2026-10-02 15:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=163, layer1_runtime_s=0.0 |
| 159 | candle | candle_time=2026-10-02 19:00:00, candle_time_utc=2026-10-02 16:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=164, layer1_runtime_s=0.0 |
| 160 | candle | candle_time=2026-10-02 19:15:00, candle_time_utc=2026-10-02 16:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=165, layer1_runtime_s=0.0 |
| 161 | candle | candle_time=2026-10-02 19:30:00, candle_time_utc=2026-10-02 16:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=166, layer1_runtime_s=0.0 |
| 162 | candle | candle_time=2026-10-02 19:45:00, candle_time_utc=2026-10-02 16:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=167, layer1_runtime_s=0.0 |
| 163 | candle | candle_time=2026-10-02 20:00:00, candle_time_utc=2026-10-02 17:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=168, layer1_runtime_s=0.0 |
| 164 | candle | candle_time=2026-10-02 20:15:00, candle_time_utc=2026-10-02 17:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=169, layer1_runtime_s=0.0 |
| 165 | candle | candle_time=2026-10-02 20:30:00, candle_time_utc=2026-10-02 17:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=170, layer1_runtime_s=0.0 |
| 166 | candle | candle_time=2026-10-02 20:45:00, candle_time_utc=2026-10-02 17:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=171, layer1_runtime_s=0.0 |
| 167 | candle | candle_time=2026-10-02 21:00:00, candle_time_utc=2026-10-02 18:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=172, layer1_runtime_s=0.0 |
| 168 | candle | candle_time=2026-10-02 21:15:00, candle_time_utc=2026-10-02 18:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=173, layer1_runtime_s=0.0 |
| 169 | candle | candle_time=2026-10-02 21:30:00, candle_time_utc=2026-10-02 18:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=174, layer1_runtime_s=0.0 |
| 170 | candle | candle_time=2026-10-02 21:45:00, candle_time_utc=2026-10-02 18:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=175, layer1_runtime_s=0.0 |
| 171 | candle | candle_time=2026-10-02 22:00:00, candle_time_utc=2026-10-02 19:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=176, layer1_runtime_s=0.0 |
| 172 | candle | candle_time=2026-10-02 22:15:00, candle_time_utc=2026-10-02 19:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=177, layer1_runtime_s=0.0 |
| 173 | candle | candle_time=2026-10-02 22:30:00, candle_time_utc=2026-10-02 19:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=178, layer1_runtime_s=0.0 |
| 174 | candle | candle_time=2026-10-02 22:45:00, candle_time_utc=2026-10-02 19:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=179, layer1_runtime_s=0.0 |
| 175 | candle | candle_time=2026-10-02 23:00:00, candle_time_utc=2026-10-02 20:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=180, layer1_runtime_s=0.0 |
| 176 | candle | candle_time=2026-10-02 23:15:00, candle_time_utc=2026-10-02 20:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=181, layer1_runtime_s=0.0 |
| 177 | candle | candle_time=2026-10-02 23:30:00, candle_time_utc=2026-10-02 20:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=182, layer1_runtime_s=0.0 |
| 178 | candle | candle_time=2026-10-02 23:45:00, candle_time_utc=2026-10-02 20:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=183, layer1_runtime_s=0.0 |
| 179 | candle | candle_time=2026-10-05 01:00:00, candle_time_utc=2026-10-04 22:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=184, layer1_runtime_s=0.0 |
| 180 | candle | candle_time=2026-10-05 01:15:00, candle_time_utc=2026-10-04 22:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=185, layer1_runtime_s=0.0 |
| 181 | candle | candle_time=2026-10-05 01:30:00, candle_time_utc=2026-10-04 22:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=186, layer1_runtime_s=0.0 |
| 182 | candle | candle_time=2026-10-05 01:45:00, candle_time_utc=2026-10-04 22:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=187, layer1_runtime_s=0.0 |
| 183 | candle | candle_time=2026-10-05 02:00:00, candle_time_utc=2026-10-04 23:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=188, layer1_runtime_s=0.0 |
| 184 | candle | candle_time=2026-10-05 02:15:00, candle_time_utc=2026-10-04 23:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=189, layer1_runtime_s=0.0 |
| 185 | candle | candle_time=2026-10-05 02:30:00, candle_time_utc=2026-10-04 23:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=190, layer1_runtime_s=0.0 |
| 186 | candle | candle_time=2026-10-05 02:45:00, candle_time_utc=2026-10-04 23:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=191, layer1_runtime_s=0.0 |
| 187 | candle | candle_time=2026-10-05 03:00:00, candle_time_utc=2026-10-05 00:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=192, layer1_runtime_s=0.0 |
| 188 | candle | candle_time=2026-10-05 03:15:00, candle_time_utc=2026-10-05 00:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=193, layer1_runtime_s=0.0 |
| 189 | candle | candle_time=2026-10-05 03:30:00, candle_time_utc=2026-10-05 00:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=194, layer1_runtime_s=0.0 |
| 190 | candle | candle_time=2026-10-05 03:45:00, candle_time_utc=2026-10-05 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=195, layer1_runtime_s=0.0 |
| 191 | candle | candle_time=2026-10-05 04:00:00, candle_time_utc=2026-10-05 01:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=196, layer1_runtime_s=0.0 |
| 192 | candle | candle_time=2026-10-05 04:15:00, candle_time_utc=2026-10-05 01:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=197, layer1_runtime_s=0.0 |
| 193 | candle | candle_time=2026-10-05 04:30:00, candle_time_utc=2026-10-05 01:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=198, layer1_runtime_s=0.0 |
| 194 | candle | candle_time=2026-10-05 04:45:00, candle_time_utc=2026-10-05 01:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=199, layer1_runtime_s=0.0 |
| 195 | candle | candle_time=2026-10-05 05:00:00, candle_time_utc=2026-10-05 02:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=200, layer1_runtime_s=0.0 |
| 196 | candle | candle_time=2026-10-05 05:15:00, candle_time_utc=2026-10-05 02:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=201, layer1_runtime_s=0.0 |
| 197 | candle | candle_time=2026-10-05 05:30:00, candle_time_utc=2026-10-05 02:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=202, layer1_runtime_s=0.0 |
| 198 | candle | candle_time=2026-10-05 05:45:00, candle_time_utc=2026-10-05 02:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=203, layer1_runtime_s=0.0 |
| 199 | candle | candle_time=2026-10-05 06:00:00, candle_time_utc=2026-10-05 03:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=204, layer1_runtime_s=0.0 |
| 200 | candle | candle_time=2026-10-05 06:15:00, candle_time_utc=2026-10-05 03:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=205, layer1_runtime_s=0.0 |
| 201 | candle | candle_time=2026-10-05 06:30:00, candle_time_utc=2026-10-05 03:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=206, layer1_runtime_s=0.0 |
| 202 | candle | candle_time=2026-10-05 06:45:00, candle_time_utc=2026-10-05 03:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=207, layer1_runtime_s=0.0 |
| 203 | candle | candle_time=2026-10-05 07:00:00, candle_time_utc=2026-10-05 04:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=208, layer1_runtime_s=0.0 |
| 204 | candle | candle_time=2026-10-05 07:15:00, candle_time_utc=2026-10-05 04:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=209, layer1_runtime_s=0.0 |
| 205 | candle | candle_time=2026-10-05 07:30:00, candle_time_utc=2026-10-05 04:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=210, layer1_runtime_s=0.0 |
| 206 | candle | candle_time=2026-10-05 07:45:00, candle_time_utc=2026-10-05 04:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=211, layer1_runtime_s=0.0 |
| 207 | candle | candle_time=2026-10-05 08:00:00, candle_time_utc=2026-10-05 05:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=212, layer1_runtime_s=0.0 |
| 208 | candle | candle_time=2026-10-05 08:15:00, candle_time_utc=2026-10-05 05:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=213, layer1_runtime_s=0.0 |
| 209 | candle | candle_time=2026-10-05 08:30:00, candle_time_utc=2026-10-05 05:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=214, layer1_runtime_s=0.0 |
| 210 | candle | candle_time=2026-10-05 08:45:00, candle_time_utc=2026-10-05 05:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=215, layer1_runtime_s=0.0 |
| 211 | candle | candle_time=2026-10-05 09:00:00, candle_time_utc=2026-10-05 06:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=216, layer1_runtime_s=0.0 |
| 212 | candle | candle_time=2026-10-05 09:15:00, candle_time_utc=2026-10-05 06:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=217, layer1_runtime_s=0.0 |
| 213 | candle | candle_time=2026-10-05 09:30:00, candle_time_utc=2026-10-05 06:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=218, layer1_runtime_s=0.0 |
| 214 | candle | candle_time=2026-10-05 09:45:00, candle_time_utc=2026-10-05 06:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=219, layer1_runtime_s=0.0 |
| 215 | candle | candle_time=2026-10-05 10:00:00, candle_time_utc=2026-10-05 07:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=220, layer1_runtime_s=0.0 |
| 216 | candle | candle_time=2026-10-05 10:15:00, candle_time_utc=2026-10-05 07:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=221, layer1_runtime_s=0.0 |
| 217 | candle | candle_time=2026-10-05 10:30:00, candle_time_utc=2026-10-05 07:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=222, layer1_runtime_s=0.0 |
| 218 | candle | candle_time=2026-10-05 10:45:00, candle_time_utc=2026-10-05 07:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=223, layer1_runtime_s=0.0 |
| 219 | candle | candle_time=2026-10-05 11:00:00, candle_time_utc=2026-10-05 08:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=224, layer1_runtime_s=0.0 |
| 220 | candle | candle_time=2026-10-05 11:15:00, candle_time_utc=2026-10-05 08:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=225, layer1_runtime_s=0.0 |
| 221 | candle | candle_time=2026-10-05 11:30:00, candle_time_utc=2026-10-05 08:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=226, layer1_runtime_s=0.0 |
| 222 | candle | candle_time=2026-10-05 11:45:00, candle_time_utc=2026-10-05 08:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=227, layer1_runtime_s=0.0 |
| 223 | candle | candle_time=2026-10-05 12:00:00, candle_time_utc=2026-10-05 09:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=228, layer1_runtime_s=0.0 |
| 224 | candle | candle_time=2026-10-05 12:15:00, candle_time_utc=2026-10-05 09:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=229, layer1_runtime_s=0.0 |
| 225 | candle | candle_time=2026-10-05 12:30:00, candle_time_utc=2026-10-05 09:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=230, layer1_runtime_s=0.0 |
| 226 | candle | candle_time=2026-10-05 12:45:00, candle_time_utc=2026-10-05 09:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=231, layer1_runtime_s=0.0 |
| 227 | candle | candle_time=2026-10-05 13:00:00, candle_time_utc=2026-10-05 10:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=232, layer1_runtime_s=0.0 |
| 228 | candle | candle_time=2026-10-05 13:15:00, candle_time_utc=2026-10-05 10:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=233, layer1_runtime_s=0.0 |
| 229 | candle | candle_time=2026-10-05 13:30:00, candle_time_utc=2026-10-05 10:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=234, layer1_runtime_s=0.0 |
| 230 | candle | candle_time=2026-10-05 13:45:00, candle_time_utc=2026-10-05 10:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=235, layer1_runtime_s=0.0 |
| 231 | candle | candle_time=2026-10-05 14:00:00, candle_time_utc=2026-10-05 11:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=236, layer1_runtime_s=0.0 |
| 232 | candle | candle_time=2026-10-05 14:15:00, candle_time_utc=2026-10-05 11:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=237, layer1_runtime_s=0.0 |
| 233 | candle | candle_time=2026-10-05 14:30:00, candle_time_utc=2026-10-05 11:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=238, layer1_runtime_s=0.0 |
| 234 | candle | candle_time=2026-10-05 14:45:00, candle_time_utc=2026-10-05 11:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=239, layer1_runtime_s=0.0 |
| 235 | candle | candle_time=2026-10-05 15:00:00, candle_time_utc=2026-10-05 12:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=240, layer1_runtime_s=0.0 |
| 236 | candle | candle_time=2026-10-05 15:15:00, candle_time_utc=2026-10-05 12:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=241, layer1_runtime_s=0.0 |
| 237 | candle | candle_time=2026-10-05 15:30:00, candle_time_utc=2026-10-05 12:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=242, layer1_runtime_s=0.0 |
| 238 | candle | candle_time=2026-10-05 15:45:00, candle_time_utc=2026-10-05 12:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=243, layer1_runtime_s=0.0 |
| 239 | candle | candle_time=2026-10-05 16:00:00, candle_time_utc=2026-10-05 13:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=244, layer1_runtime_s=0.0 |
| 240 | candle | candle_time=2026-10-05 16:15:00, candle_time_utc=2026-10-05 13:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=245, layer1_runtime_s=0.0 |
| 241 | candle | candle_time=2026-10-05 16:30:00, candle_time_utc=2026-10-05 13:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=246, layer1_runtime_s=0.0 |
| 242 | candle | candle_time=2026-10-05 16:45:00, candle_time_utc=2026-10-05 13:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=247, layer1_runtime_s=0.0 |
| 243 | candle | candle_time=2026-10-05 17:00:00, candle_time_utc=2026-10-05 14:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=248, layer1_runtime_s=0.0 |
| 244 | candle | candle_time=2026-10-05 17:15:00, candle_time_utc=2026-10-05 14:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=249, layer1_runtime_s=0.0 |
| 245 | candle | candle_time=2026-10-05 17:30:00, candle_time_utc=2026-10-05 14:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=250, layer1_runtime_s=0.0 |
| 246 | candle | candle_time=2026-10-05 17:45:00, candle_time_utc=2026-10-05 14:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=251, layer1_runtime_s=0.0 |
| 247 | candle | candle_time=2026-10-05 18:00:00, candle_time_utc=2026-10-05 15:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=252, layer1_runtime_s=0.0 |
| 248 | candle | candle_time=2026-10-05 18:15:00, candle_time_utc=2026-10-05 15:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=253, layer1_runtime_s=0.0 |
| 249 | candle | candle_time=2026-10-05 18:30:00, candle_time_utc=2026-10-05 15:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=254, layer1_runtime_s=0.0 |
| 250 | candle | candle_time=2026-10-05 18:45:00, candle_time_utc=2026-10-05 15:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=255, layer1_runtime_s=0.0 |
| 251 | candle | candle_time=2026-10-05 19:00:00, candle_time_utc=2026-10-05 16:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=256, layer1_runtime_s=0.0 |
| 252 | candle | candle_time=2026-10-05 19:15:00, candle_time_utc=2026-10-05 16:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=257, layer1_runtime_s=0.0 |
| 253 | candle | candle_time=2026-10-05 19:30:00, candle_time_utc=2026-10-05 16:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=258, layer1_runtime_s=0.0 |
| 254 | candle | candle_time=2026-10-05 19:45:00, candle_time_utc=2026-10-05 16:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=259, layer1_runtime_s=0.0 |
| 255 | candle | candle_time=2026-10-05 20:00:00, candle_time_utc=2026-10-05 17:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=260, layer1_runtime_s=0.0 |
| 256 | candle | candle_time=2026-10-05 20:15:00, candle_time_utc=2026-10-05 17:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=261, layer1_runtime_s=0.0 |
| 257 | candle | candle_time=2026-10-05 20:30:00, candle_time_utc=2026-10-05 17:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=262, layer1_runtime_s=0.0 |
| 258 | candle | candle_time=2026-10-05 20:45:00, candle_time_utc=2026-10-05 17:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=263, layer1_runtime_s=0.0 |
| 259 | candle | candle_time=2026-10-05 21:00:00, candle_time_utc=2026-10-05 18:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=264, layer1_runtime_s=0.0 |
| 260 | candle | candle_time=2026-10-05 21:15:00, candle_time_utc=2026-10-05 18:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=265, layer1_runtime_s=0.0 |
| 261 | candle | candle_time=2026-10-05 21:30:00, candle_time_utc=2026-10-05 18:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=266, layer1_runtime_s=0.0 |
| 262 | candle | candle_time=2026-10-05 21:45:00, candle_time_utc=2026-10-05 18:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=267, layer1_runtime_s=0.0 |
| 263 | candle | candle_time=2026-10-05 22:00:00, candle_time_utc=2026-10-05 19:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=268, layer1_runtime_s=0.0 |
| 264 | candle | candle_time=2026-10-05 22:15:00, candle_time_utc=2026-10-05 19:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=269, layer1_runtime_s=0.0 |
| 265 | candle | candle_time=2026-10-05 22:30:00, candle_time_utc=2026-10-05 19:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=270, layer1_runtime_s=0.0 |
| 266 | candle | candle_time=2026-10-05 22:45:00, candle_time_utc=2026-10-05 19:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=271, layer1_runtime_s=0.0 |
| 267 | candle | candle_time=2026-10-05 23:00:00, candle_time_utc=2026-10-05 20:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=272, layer1_runtime_s=0.0 |
| 268 | candle | candle_time=2026-10-05 23:15:00, candle_time_utc=2026-10-05 20:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=273, layer1_runtime_s=0.0 |
| 269 | candle | candle_time=2026-10-05 23:30:00, candle_time_utc=2026-10-05 20:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=274, layer1_runtime_s=0.0 |
| 270 | candle | candle_time=2026-10-05 23:45:00, candle_time_utc=2026-10-05 20:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=275, layer1_runtime_s=0.0 |
| 271 | candle | candle_time=2026-10-06 01:00:00, candle_time_utc=2026-10-05 22:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=276, layer1_runtime_s=0.0 |
| 272 | candle | candle_time=2026-10-06 01:15:00, candle_time_utc=2026-10-05 22:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=277, layer1_runtime_s=0.0 |
| 273 | candle | candle_time=2026-10-06 01:30:00, candle_time_utc=2026-10-05 22:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=278, layer1_runtime_s=0.0 |
| 274 | candle | candle_time=2026-10-06 01:45:00, candle_time_utc=2026-10-05 22:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=279, layer1_runtime_s=0.0 |
| 275 | candle | candle_time=2026-10-06 02:00:00, candle_time_utc=2026-10-05 23:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=280, layer1_runtime_s=0.0 |
| 276 | candle | candle_time=2026-10-06 02:15:00, candle_time_utc=2026-10-05 23:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=281, layer1_runtime_s=0.0 |
| 277 | candle | candle_time=2026-10-06 02:30:00, candle_time_utc=2026-10-05 23:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=282, layer1_runtime_s=0.0 |
| 278 | candle | candle_time=2026-10-06 02:45:00, candle_time_utc=2026-10-05 23:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=283, layer1_runtime_s=0.0 |
| 279 | candle | candle_time=2026-10-06 03:00:00, candle_time_utc=2026-10-06 00:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=284, layer1_runtime_s=0.0 |
| 280 | candle | candle_time=2026-10-06 03:15:00, candle_time_utc=2026-10-06 00:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=285, layer1_runtime_s=0.0 |
| 281 | candle | candle_time=2026-10-06 03:30:00, candle_time_utc=2026-10-06 00:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=286, layer1_runtime_s=0.0 |
| 282 | candle | candle_time=2026-10-06 03:45:00, candle_time_utc=2026-10-06 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=287, layer1_runtime_s=0.0 |
| 283 | candle | candle_time=2026-10-06 04:00:00, candle_time_utc=2026-10-06 01:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=288, layer1_runtime_s=0.0 |
| 284 | layer1_exit | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, exit=max_hold, label=1, r_multiple=0.984, close_time=2026-10-06 04:00:00, fill_time=2026-10-01 04:15:00 |
| 285 | mt5_close | key=2026-10-01 03:00:00 BULLISH, ticket=1001, exit=max_hold, close_price=4000.0, close_time=2026-10-06 04:15:10, profit=100.0, commission=0.0, swap=0.0, lot=0.2, fill_price=3995.0, fill_candle=2026-10-01 04:15:00, matched=True, candles_held=276 |
| 286 | candle | candle_time=2026-10-06 04:15:00, candle_time_utc=2026-10-06 01:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=289, layer1_runtime_s=0.0 |
| 287 | candle | candle_time=2026-10-06 04:30:00, candle_time_utc=2026-10-06 01:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=290, layer1_runtime_s=0.0 |

</details>

### 5. Restart with a position and pending orders on MT5: PASS

Go-live on candle 280 (2026-10-06 02:00:00). On MT5 before the restart: X, a sell limit matched to a Layer 1 order confirmed on candle 270 (before go-live) that Layer 1 fills on candle 281 while MT5 does not (prices never reach 4004), and whose Layer 1 trade hits TP on candle 282; Y, a buy limit matched to a Layer 1 order confirmed on candle 275 (before go-live) that Layer 1 cancels on candle 283; D, a pending order with no Layer 1 match; a sell position with no Layer 1 match filled in candle 11, so 270 candles held at go-live; and a manual order without the magic number.

Expected: mt5_recovered, mt5_recovered, mt5_recovered, mt5_recovered, mt5_unmatched, mt5_unmatched, order_cancelled, layer1_fill, layer1_exit, order_cancelled, layer1_cancel, order_cancelled, mt5_close.

Logged: mt5_recovered, mt5_recovered, mt5_recovered, mt5_recovered, mt5_unmatched, mt5_unmatched, order_cancelled, layer1_fill, layer1_exit, order_cancelled, layer1_cancel, order_cancelled, mt5_close.

| Check | Result |
|---|---|
| 4 recovered (X, Y, D, the position); the manual order ignored | PASS |
| the position: 270 candles held at go-live, no Layer 1 match | PASS |
| D deleted at the restart (no Layer 1 match) | PASS |
| X: layer1_fill logged on candle 281 although confirmed before go-live | PASS |
| X deleted on candle 282 by Layer 1's exit (MT5 never filled it) | PASS |
| Y deleted on candle 283 by the Layer 1 cancel although confirmed before go-live | PASS |
| the position closed by max_hold after candle 286 (276 held), at the ask 4000.08, profit +29.20 | PASS |
| only the manual order is left on the broker | PASS |

Events other than `candle` (each is logged after the candle shown):

| # | After candle | Event | Fields |
|---|---|---|---|
| 1 | restart / go-live | mt5_recovered | key=2026-10-05 17:30:00 BEARISH, kind=pending order, ticket=7001, entry=4004.0, stop_loss=4009.0, take_profit=3994.0, lot=0.2, placed=2026-10-05 22:30:00, matched=True, layer1_status=PENDING |
| 2 | restart / go-live | mt5_recovered | key=2026-10-05 20:00:00 BULLISH, kind=pending order, ticket=7002, entry=3950.0, stop_loss=3940.0, take_profit=3970.0, lot=0.1, placed=2026-10-05 23:45:00, matched=True, layer1_status=PENDING |
| 3 | restart / go-live | mt5_recovered | key=2026-09-28 15:00:00 BULLISH, kind=pending order, ticket=7003, entry=3900.0, stop_loss=3890.0, take_profit=3920.0, lot=0.1, placed=2026-10-05 15:00:00, matched=False, layer1_status=None |
| 4 | restart / go-live | mt5_recovered | key=2026-09-25 10:00:00 BEARISH, kind=open position, ticket=9001, fill_price=4003.0, stop_loss=4100.0, take_profit=3900.0, lot=0.1, fill_time=2026-10-01 03:52:00, fill_candle=2026-10-01 03:45:00, candles_held=270, matched=False |
| 5 | restart / go-live | mt5_unmatched | key=2026-09-25 10:00:00 BEARISH, kind=open position, ticket=9001 |
| 6 | restart / go-live | mt5_unmatched | key=2026-09-28 15:00:00 BULLISH, kind=pending order, ticket=7003 |
| 7 | restart / go-live | order_cancelled | key=2026-09-28 15:00:00 BULLISH, ticket=7003, reason=no Layer 1 match after a restart |
| 8 | 281 (2026-10-06 02:15:00) | layer1_fill | key=2026-10-05 17:30:00 BEARISH, k_time=2026-10-05 17:30:00, direction=BEARISH, confirm_time=2026-10-05 22:30:00, entry=4004.0, stop_loss=4009.0, take_profit=3994.0, fill_time=2026-10-06 02:15:00 |
| 9 | 282 (2026-10-06 02:30:00) | layer1_exit | key=2026-10-05 17:30:00 BEARISH, k_time=2026-10-05 17:30:00, direction=BEARISH, confirm_time=2026-10-05 22:30:00, entry=4004.0, stop_loss=4009.0, take_profit=3994.0, exit=TP, label=1, r_multiple=2.0, close_time=2026-10-06 02:30:00, fill_time=2026-10-06 02:15:00 |
| 10 | 282 (2026-10-06 02:30:00) | order_cancelled | key=2026-10-05 17:30:00 BEARISH, ticket=7001, reason=Layer 1 trade ended (layer1_exit); MT5 never filled it |
| 11 | 283 (2026-10-06 02:45:00) | layer1_cancel | key=2026-10-05 20:00:00 BULLISH, k_time=2026-10-05 20:00:00, direction=BULLISH, confirm_time=2026-10-05 23:45:00, entry=3950.0, stop_loss=3940.0, take_profit=3970.0, status=CANCELLED, candle_time=2026-10-06 02:45:00 |
| 12 | 283 (2026-10-06 02:45:00) | order_cancelled | key=2026-10-05 20:00:00 BULLISH, ticket=7002, reason=Layer 1 order CANCELLED |
| 13 | 286 (2026-10-06 03:30:00) | mt5_close | key=2026-09-25 10:00:00 BEARISH, ticket=9001, exit=max_hold, close_price=4000.08, close_time=2026-10-06 03:45:10, profit=29.2, commission=0.0, swap=0.0, lot=0.1, fill_price=4003.0, fill_candle=2026-10-01 03:45:00, matched=False, candles_held=276 |

<details><summary>Full event log: all 20 events, 7 of them candles</summary>

| # | Event | Fields |
|---|---|---|
| 1 | mt5_recovered | key=2026-10-05 17:30:00 BEARISH, kind=pending order, ticket=7001, entry=4004.0, stop_loss=4009.0, take_profit=3994.0, lot=0.2, placed=2026-10-05 22:30:00, matched=True, layer1_status=PENDING |
| 2 | mt5_recovered | key=2026-10-05 20:00:00 BULLISH, kind=pending order, ticket=7002, entry=3950.0, stop_loss=3940.0, take_profit=3970.0, lot=0.1, placed=2026-10-05 23:45:00, matched=True, layer1_status=PENDING |
| 3 | mt5_recovered | key=2026-09-28 15:00:00 BULLISH, kind=pending order, ticket=7003, entry=3900.0, stop_loss=3890.0, take_profit=3920.0, lot=0.1, placed=2026-10-05 15:00:00, matched=False, layer1_status=None |
| 4 | mt5_recovered | key=2026-09-25 10:00:00 BEARISH, kind=open position, ticket=9001, fill_price=4003.0, stop_loss=4100.0, take_profit=3900.0, lot=0.1, fill_time=2026-10-01 03:52:00, fill_candle=2026-10-01 03:45:00, candles_held=270, matched=False |
| 5 | mt5_unmatched | key=2026-09-25 10:00:00 BEARISH, kind=open position, ticket=9001 |
| 6 | mt5_unmatched | key=2026-09-28 15:00:00 BULLISH, kind=pending order, ticket=7003 |
| 7 | order_cancelled | key=2026-09-28 15:00:00 BULLISH, ticket=7003, reason=no Layer 1 match after a restart |
| 8 | candle | candle_time=2026-10-06 02:15:00, candle_time_utc=2026-10-05 23:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=281, layer1_runtime_s=0.0 |
| 9 | layer1_fill | key=2026-10-05 17:30:00 BEARISH, k_time=2026-10-05 17:30:00, direction=BEARISH, confirm_time=2026-10-05 22:30:00, entry=4004.0, stop_loss=4009.0, take_profit=3994.0, fill_time=2026-10-06 02:15:00 |
| 10 | candle | candle_time=2026-10-06 02:30:00, candle_time_utc=2026-10-05 23:30:00, open=4000.0, high=4001.0, low=3993.0, close=3995.0, tickvol=1000, index=282, layer1_runtime_s=0.0 |
| 11 | layer1_exit | key=2026-10-05 17:30:00 BEARISH, k_time=2026-10-05 17:30:00, direction=BEARISH, confirm_time=2026-10-05 22:30:00, entry=4004.0, stop_loss=4009.0, take_profit=3994.0, exit=TP, label=1, r_multiple=2.0, close_time=2026-10-06 02:30:00, fill_time=2026-10-06 02:15:00 |
| 12 | order_cancelled | key=2026-10-05 17:30:00 BEARISH, ticket=7001, reason=Layer 1 trade ended (layer1_exit); MT5 never filled it |
| 13 | candle | candle_time=2026-10-06 02:45:00, candle_time_utc=2026-10-05 23:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=283, layer1_runtime_s=0.0 |
| 14 | layer1_cancel | key=2026-10-05 20:00:00 BULLISH, k_time=2026-10-05 20:00:00, direction=BULLISH, confirm_time=2026-10-05 23:45:00, entry=3950.0, stop_loss=3940.0, take_profit=3970.0, status=CANCELLED, candle_time=2026-10-06 02:45:00 |
| 15 | order_cancelled | key=2026-10-05 20:00:00 BULLISH, ticket=7002, reason=Layer 1 order CANCELLED |
| 16 | candle | candle_time=2026-10-06 03:00:00, candle_time_utc=2026-10-06 00:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=284, layer1_runtime_s=0.0 |
| 17 | candle | candle_time=2026-10-06 03:15:00, candle_time_utc=2026-10-06 00:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=285, layer1_runtime_s=0.0 |
| 18 | candle | candle_time=2026-10-06 03:30:00, candle_time_utc=2026-10-06 00:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=286, layer1_runtime_s=0.0 |
| 19 | mt5_close | key=2026-09-25 10:00:00 BEARISH, ticket=9001, exit=max_hold, close_price=4000.08, close_time=2026-10-06 03:45:10, profit=29.2, commission=0.0, swap=0.0, lot=0.1, fill_price=4003.0, fill_candle=2026-10-01 03:45:00, matched=False, candles_held=276 |
| 20 | candle | candle_time=2026-10-06 03:45:00, candle_time_utc=2026-10-06 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=287, layer1_runtime_s=0.0 |

</details>

### 6. Yahoo fails twice, then works: PASS

Buy limit confirmed on candle 11; the cross-market download fails on attempts 1 and 2.

Expected: layer1_order, error, error, decision, order_sent.

Logged: layer1_order, error, error, decision, order_sent.

| Check | Result |
|---|---|
| two 60 s waits | PASS |
| errors are attempts 1 and 2 | PASS |
| one order on the broker | PASS |

Events other than `candle` (each is logged after the candle shown):

| # | After candle | Event | Fields |
|---|---|---|---|
| 1 | 11 (2026-10-01 03:45:00) | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 2 | 11 (2026-10-01 03:45:00) | error | where=decision, key=2026-10-01 03:00:00 BULLISH, attempt=1, detail=ConnectionError: Yahoo download failed (simulated) |
| 3 | 11 (2026-10-01 03:45:00) | error | where=decision, key=2026-10-01 03:00:00 BULLISH, attempt=2, detail=ConnectionError: Yahoo download failed (simulated) |
| 4 | 11 (2026-10-01 03:45:00) | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 5 | 11 (2026-10-01 03:45:00) | order_sent | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |

<details><summary>Full event log: all 6 events, 1 of them candles</summary>

| # | Event | Fields |
|---|---|---|
| 1 | candle | candle_time=2026-10-01 03:45:00, candle_time_utc=2026-10-01 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=11, layer1_runtime_s=0.0 |
| 2 | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 3 | error | where=decision, key=2026-10-01 03:00:00 BULLISH, attempt=1, detail=ConnectionError: Yahoo download failed (simulated) |
| 4 | error | where=decision, key=2026-10-01 03:00:00 BULLISH, attempt=2, detail=ConnectionError: Yahoo download failed (simulated) |
| 5 | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 6 | order_sent | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |

</details>

### 7. Yahoo fails 3 times: PASS

Buy limit confirmed on candle 11; the cross-market download fails on all 3 attempts.

Expected: layer1_order, error, error, error, order_skipped.

Logged: layer1_order, error, error, error, order_skipped.

| Check | Result |
|---|---|
| two 60 s waits (none after the third attempt) | PASS |
| order_skipped: decision failed 3 times | PASS |
| nothing sent to the broker | PASS |

Events other than `candle` (each is logged after the candle shown):

| # | After candle | Event | Fields |
|---|---|---|---|
| 1 | 11 (2026-10-01 03:45:00) | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 2 | 11 (2026-10-01 03:45:00) | error | where=decision, key=2026-10-01 03:00:00 BULLISH, attempt=1, detail=ConnectionError: Yahoo download failed (simulated) |
| 3 | 11 (2026-10-01 03:45:00) | error | where=decision, key=2026-10-01 03:00:00 BULLISH, attempt=2, detail=ConnectionError: Yahoo download failed (simulated) |
| 4 | 11 (2026-10-01 03:45:00) | error | where=decision, key=2026-10-01 03:00:00 BULLISH, attempt=3, detail=ConnectionError: Yahoo download failed (simulated) |
| 5 | 11 (2026-10-01 03:45:00) | order_skipped | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, reason=decision failed 3 times |

<details><summary>Full event log: all 6 events, 1 of them candles</summary>

| # | Event | Fields |
|---|---|---|
| 1 | candle | candle_time=2026-10-01 03:45:00, candle_time_utc=2026-10-01 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=11, layer1_runtime_s=0.0 |
| 2 | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 3 | error | where=decision, key=2026-10-01 03:00:00 BULLISH, attempt=1, detail=ConnectionError: Yahoo download failed (simulated) |
| 4 | error | where=decision, key=2026-10-01 03:00:00 BULLISH, attempt=2, detail=ConnectionError: Yahoo download failed (simulated) |
| 5 | error | where=decision, key=2026-10-01 03:00:00 BULLISH, attempt=3, detail=ConnectionError: Yahoo download failed (simulated) |
| 6 | order_skipped | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, reason=decision failed 3 times |

</details>

### 8. Lot sizing: PASS

Balance 10,000 USD, risk 1% = 100 USD, loss per lot = SL distance / 0.01 x 1.00. Unit checks of lot_size(), then two orders confirmed on candle 11: SL $12 and SL $150.

Expected: layer1_order, decision, order_sent, layer1_order, decision, order_skipped.

Logged: layer1_order, decision, order_sent, layer1_order, decision, order_skipped.

| Check | Result |
|---|---|
| SL $5: 100 / 500 = 0.20 | PASS |
| SL $12: 100 / 1,200 = 0.0833 -> 0.08 | PASS |
| SL $150: 100 / 15,000 = 0.0067 -> below 0.01, None | PASS |
| order_sent lot 0.08 (SL $12) | PASS |
| order_skipped: lot below the minimum (SL $150, unrounded 0.006667) | PASS |
| one order on the broker, 0.08 lot | PASS |

Events other than `candle` (each is logged after the candle shown):

| # | After candle | Event | Fields |
|---|---|---|---|
| 1 | 11 (2026-10-01 03:45:00) | layer1_order | key=2026-10-01 02:45:00 BULLISH, k_time=2026-10-01 02:45:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3983.0, take_profit=4019.0 |
| 2 | 11 (2026-10-01 03:45:00) | decision | key=2026-10-01 02:45:00 BULLISH, k_time=2026-10-01 02:45:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3983.0, take_profit=4019.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 3 | 11 (2026-10-01 03:45:00) | order_sent | key=2026-10-01 02:45:00 BULLISH, k_time=2026-10-01 02:45:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3983.0, take_profit=4019.0, ticket=1001, lot=0.08, lot_unrounded=0.083333, balance=10000.0 |
| 4 | 11 (2026-10-01 03:45:00) | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3845.0, take_profit=4295.0 |
| 5 | 11 (2026-10-01 03:45:00) | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3845.0, take_profit=4295.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 6 | 11 (2026-10-01 03:45:00) | order_skipped | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3845.0, take_profit=4295.0, reason=lot below the minimum, balance=10000.0, lot_unrounded=0.006667 |

<details><summary>Full event log: all 7 events, 1 of them candles</summary>

| # | Event | Fields |
|---|---|---|
| 1 | candle | candle_time=2026-10-01 03:45:00, candle_time_utc=2026-10-01 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=11, layer1_runtime_s=0.0 |
| 2 | layer1_order | key=2026-10-01 02:45:00 BULLISH, k_time=2026-10-01 02:45:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3983.0, take_profit=4019.0 |
| 3 | decision | key=2026-10-01 02:45:00 BULLISH, k_time=2026-10-01 02:45:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3983.0, take_profit=4019.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 4 | order_sent | key=2026-10-01 02:45:00 BULLISH, k_time=2026-10-01 02:45:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3983.0, take_profit=4019.0, ticket=1001, lot=0.08, lot_unrounded=0.083333, balance=10000.0 |
| 5 | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3845.0, take_profit=4295.0 |
| 6 | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3845.0, take_profit=4295.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 7 | order_skipped | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3845.0, take_profit=4295.0, reason=lot below the minimum, balance=10000.0, lot_unrounded=0.006667 |

</details>

### 9. Deal history one batch late: PASS

As scenario 1, but every deal shows in MT5's deal history one batch after it happens: after candle 13 the order is already an open position while position_deals() shows no deal yet, and after candle 16 the position is gone while its TP deal shows only after candle 17.

Expected: layer1_order, decision, order_sent, mt5_fill, layer1_fill, layer1_exit, mt5_close.

Logged: layer1_order, decision, order_sent, mt5_fill, layer1_fill, layer1_exit, mt5_close.

| Check | Result |
|---|---|
| mt5_fill after candle 13 from the position: 3995, fill candle 13 | PASS |
| no order_cancelled (not taken as gone without a fill) | PASS |
| mt5_close once the deal shows (after candle 17): TP at 4005, profit +200.00 | PASS |
| nothing left on the broker | PASS |

Events other than `candle` (each is logged after the candle shown):

| # | After candle | Event | Fields |
|---|---|---|---|
| 1 | 11 (2026-10-01 03:45:00) | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 2 | 11 (2026-10-01 03:45:00) | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 3 | 11 (2026-10-01 03:45:00) | order_sent | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |
| 4 | 12 (2026-10-01 04:00:00) | mt5_fill | key=2026-10-01 03:00:00 BULLISH, ticket=1001, fill_price=3995.0, fill_time=2026-10-01 04:22:00, fill_candle=2026-10-01 04:15:00, lot=0.2, entry=3995.0 |
| 5 | 13 (2026-10-01 04:15:00) | layer1_fill | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, fill_time=2026-10-01 04:15:00 |
| 6 | 16 (2026-10-01 05:00:00) | layer1_exit | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, exit=TP, label=1, r_multiple=2.0, close_time=2026-10-01 05:00:00, fill_time=2026-10-01 04:15:00 |
| 7 | 16 (2026-10-01 05:00:00) | mt5_close | key=2026-10-01 03:00:00 BULLISH, ticket=1001, exit=TP, close_price=4005.0, close_time=2026-10-01 05:12:00, profit=200.0, commission=0.0, swap=0.0, lot=0.2, fill_price=3995.0, fill_candle=2026-10-01 04:15:00, matched=True |

<details><summary>Full event log: all 15 events, 8 of them candles</summary>

| # | Event | Fields |
|---|---|---|
| 1 | candle | candle_time=2026-10-01 03:45:00, candle_time_utc=2026-10-01 00:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=11, layer1_runtime_s=0.0 |
| 2 | layer1_order | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0 |
| 3 | decision | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, A=ACCEPT, B=REJECT, C=ACCEPT, p_b=1/4, p_b_decimal=0.25, p_c_seeds=[0.41, 0.4, 0.42, 0.39, 0.43], p_c=0.41, X1=short, X2=high, zone_size_atr=0.5, counts=C, decision=ACCEPT, macro_last_close={'dxy': {'date': '2026-09-30', 'close': 98.1}, 'spx': {'date': '2026-09-30', 'close': 6650.0}, 'tnx': {'date': '2026-09-30', 'close': 4.1}} |
| 4 | order_sent | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, ticket=1001, lot=0.2, lot_unrounded=0.2, balance=10000.0 |
| 5 | candle | candle_time=2026-10-01 04:00:00, candle_time_utc=2026-10-01 01:00:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=12, layer1_runtime_s=0.0 |
| 6 | mt5_fill | key=2026-10-01 03:00:00 BULLISH, ticket=1001, fill_price=3995.0, fill_time=2026-10-01 04:22:00, fill_candle=2026-10-01 04:15:00, lot=0.2, entry=3995.0 |
| 7 | candle | candle_time=2026-10-01 04:15:00, candle_time_utc=2026-10-01 01:15:00, open=4000.0, high=4001.0, low=3994.0, close=3996.0, tickvol=1000, index=13, layer1_runtime_s=0.0 |
| 8 | layer1_fill | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, fill_time=2026-10-01 04:15:00 |
| 9 | candle | candle_time=2026-10-01 04:30:00, candle_time_utc=2026-10-01 01:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=14, layer1_runtime_s=0.0 |
| 10 | candle | candle_time=2026-10-01 04:45:00, candle_time_utc=2026-10-01 01:45:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=15, layer1_runtime_s=0.0 |
| 11 | candle | candle_time=2026-10-01 05:00:00, candle_time_utc=2026-10-01 02:00:00, open=4000.0, high=4006.0, low=3999.0, close=4004.0, tickvol=1000, index=16, layer1_runtime_s=0.0 |
| 12 | layer1_exit | key=2026-10-01 03:00:00 BULLISH, k_time=2026-10-01 03:00:00, direction=BULLISH, confirm_time=2026-10-01 03:45:00, entry=3995.0, stop_loss=3990.0, take_profit=4005.0, exit=TP, label=1, r_multiple=2.0, close_time=2026-10-01 05:00:00, fill_time=2026-10-01 04:15:00 |
| 13 | mt5_close | key=2026-10-01 03:00:00 BULLISH, ticket=1001, exit=TP, close_price=4005.0, close_time=2026-10-01 05:12:00, profit=200.0, commission=0.0, swap=0.0, lot=0.2, fill_price=3995.0, fill_candle=2026-10-01 04:15:00, matched=True |
| 14 | candle | candle_time=2026-10-01 05:15:00, candle_time_utc=2026-10-01 02:15:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=17, layer1_runtime_s=0.0 |
| 15 | candle | candle_time=2026-10-01 05:30:00, candle_time_utc=2026-10-01 02:30:00, open=4000.0, high=4001.0, low=3999.0, close=4000.0, tickvol=1000, index=18, layer1_runtime_s=0.0 |

</details>
