# Live demo: Loop Simulation

Written by `live_demo/checks/loop_sim.py`: the real `main()` and Layer 1 with a scripted fake MT5 gateway (no MT5 contact). Loop 1: disconnected; loop 2: a batch of 3 closed candles, one in the daily break; loop 3: the same batch again; loop 4: Ctrl+C.

**Result: PASS.** Expected events: startup, warm_up_done, go_live, mt5_disconnect, mt5_reconnect, candle_dropped, candle, candle, shutdown. Candle events: 2026-10-01 01:00:00, 2026-10-01 01:15:00 (each once).

| # | Time (UTC) | Event | Fields |
|---|---|---|---|
| 1 | 2026-12-03T15:08:11.431Z | startup | login_matches_env=True, server=SIMULATED, balance=10000.0, currency=USD, leverage=1000, c=0.2, g=0.4, B=0.1, P=5, E=276 |
| 2 | 2026-12-03T15:08:23.032Z | warm_up_done | candles=100519, stored=100519, from_mt5=0, mt5_dropped=0, first=2022-07-01 01:00:00, last=2026-09-30 23:45:00, join_increasing=True, join_duplicates=0, orders_replayed=442, runtime_s=11.6 |
| 3 | 2026-12-03T15:08:23.036Z | go_live | go_live_candle=2026-09-30 23:45:00, go_live_candle_utc=2026-09-30 20:45:00, active_zones_ignored=0, pending_orders_ignored=0 |
| 4 | 2026-12-03T15:08:23.045Z | mt5_disconnect | reason=terminal reports no connection to the trade server |
| 5 | 2026-12-03T15:08:23.046Z | mt5_reconnect | attempts=1 |
| 6 | 2026-12-03T15:08:23.046Z | candle_dropped | candle_time=2026-10-01 00:15:00, candle_time_utc=2026-09-30 21:15:00, reason=daily break 00:00-00:45 |
| 7 | 2026-12-03T15:08:29.876Z | candle | candle_time=2026-10-01 01:00:00, candle_time_utc=2026-09-30 22:00:00, open=4159.0, high=4162.4, low=4157.1, close=4161.2, tickvol=1500, index=100519, layer1_runtime_s=6.8 |
| 8 | 2026-12-03T15:08:29.879Z | candle | candle_time=2026-10-01 01:15:00, candle_time_utc=2026-09-30 22:15:00, open=4161.2, high=4163.1, low=4159.8, close=4162.0, tickvol=1400, index=100520, layer1_runtime_s=6.8 |
| 9 | 2026-12-03T15:08:29.897Z | shutdown |  |
