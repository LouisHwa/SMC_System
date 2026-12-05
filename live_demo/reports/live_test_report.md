# Live demo: Unit Test Report

Written by `live_demo/checks/live_tests.py`. Every expected output was worked out by hand and fixed in the plan before the code was run. No MT5 connection is used.

**Result: 12 of 12 tests pass.**

Server time = New York + 7 (US daylight-saving dates): GMT+3 from 8 Mar to 1 Nov 2026, GMT+2 otherwise.

| ID | Case | Check | Expected | Actual | Result |
|---|---|---|---|---|---|
| LT-01 | US winter, before the March switch | Fri 2026-03-06 10:00 server | 2026-03-06 08:00 UTC | 2026-03-06 08:00 UTC | PASS |
| LT-02 | The US switch day, Sun 8 Mar 2026 | 08:59 server | 2026-03-08 06:59 UTC | 2026-03-08 06:59 UTC | PASS |
|  |  | 10:00 server | 2026-03-08 07:00 UTC | 2026-03-08 07:00 UTC | PASS |
| LT-03 | US summer | Mon 2026-03-09 10:00 server | 2026-03-09 07:00 UTC | 2026-03-09 07:00 UTC | PASS |
| LT-04 | US switched, Europe not yet (a European rule gives 08:00) | Fri 2026-03-27 10:00 server | 2026-03-27 07:00 UTC | 2026-03-27 07:00 UTC | PASS |
| LT-05 | Europe switched back, US not yet (a European rule gives 08:00) | Wed 2026-10-28 10:00 server | 2026-10-28 07:00 UTC | 2026-10-28 07:00 UTC | PASS |
| LT-06 | The US switch back, Sun 1 Nov 2026 | 07:00 server | 2026-11-01 04:00 UTC | 2026-11-01 04:00 UTC | PASS |
|  |  | 10:00 server | 2026-11-01 08:00 UTC | 2026-11-01 08:00 UTC | PASS |
| LT-07 | US winter again | Mon 2026-11-02 10:00 server | 2026-11-02 08:00 UTC | 2026-11-02 08:00 UTC | PASS |
| LT-08 | UTC back to server time | 2026-03-06 08:00 UTC | 2026-03-06 10:00 server | 2026-03-06 10:00 server | PASS |
|  |  | 2026-03-09 07:00 UTC | 2026-03-09 10:00 server | 2026-03-09 10:00 server | PASS |
|  |  | 2026-11-02 08:00 UTC | 2026-11-02 10:00 server | 2026-11-02 10:00 server | PASS |
| LT-09 | Next M15 close | 10:07:30 UTC | 2026-12-03 10:15:00 | 2026-12-03 10:15:00 | PASS |
|  |  | 10:15:00 UTC | 2026-12-03 10:30:00 | 2026-12-03 10:30:00 | PASS |
|  |  | 23:59:59 UTC | 2026-12-04 00:00:00 | 2026-12-04 00:00:00 | PASS |
| LT-10 | Closed-candle filter at server time 11:05 | candles 10:45 and 11:00 | 10:45 | 10:45 | PASS |
| LT-11/12 | Gap catch-up and no duplicate processing | last processed 10:00; fetch 10:00, 10:15, 10:30, 10:45 | 10:15, 10:30, 10:45 | 10:15, 10:30, 10:45 | PASS |
|  |  | the same fetch again (last processed now 10:45) | nothing | nothing | PASS |
| LT-13 | Drop rule: candles outside scheduled trading hours (test early close: 24 Dec 21:00) | 2026-12-01 00:15:00 server | daily break 00:00-00:45 | daily break 00:00-00:45 | PASS |
|  |  | 2026-12-05 10:00:00 server | weekend | weekend | PASS |
|  |  | 2026-12-24 21:00:00 server | at or after the early close 21:00 | at or after the early close 21:00 | PASS |
|  |  | 2026-12-24 21:30:00 server | at or after the early close 21:00 | at or after the early close 21:00 | PASS |
|  |  | 2026-12-24 20:45:00 server | kept | kept | PASS |
|  |  | 2026-12-03 23:45:00 server | kept | kept | PASS |
