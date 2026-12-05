# Live demo: Live Check (Tickmill demo)

Written by `live_demo/checks/live_check.py`, run 2026-12-03 15:02 UTC (server 2026-12-03 17:02). Read-only. The login number is never shown; only whether it matches `.env`.

## 1. Connection, account and symbol

| Item | Value |
|---|---|
| Login matches .env | yes |
| Server | Tickmill-Demo |
| Balance | 10,000.00 USD |
| Leverage | 1:1000 |
| Gold symbols on the server | XAUEUR, XAUUSD, XAUUSD.24-7 |
| Symbol used | XAUUSD |
| Digits | 2 |
| Point | 0.01 |
| Tick size | 0.01 |
| Tick value | 1.0 |
| Min lot | 0.01 |
| Lot step | 0.01 |
| Stops level (points) | 0 |

Last 5 closed M15 candles at server time 2026-12-03 17:02:06 (the candle still forming is never included):

| Server time | UTC | Open | High | Low | Close | Tick volume |
|---|---|---|---|---|---|---|
| 2026-12-03 15:45:00 | 2026-12-03 13:45:00 | 3761.49 | 3763.12 | 3749.08 | 3749.8 | 4885 |
| 2026-12-03 16:00:00 | 2026-12-03 14:00:00 | 3749.8 | 3753.9 | 3735.63 | 3741.63 | 5030 |
| 2026-12-03 16:15:00 | 2026-12-03 14:15:00 | 3741.63 | 3751.89 | 3738.47 | 3751.06 | 4512 |
| 2026-12-03 16:30:00 | 2026-12-03 14:30:00 | 3751.06 | 3769.83 | 3747.55 | 3757.82 | 5407 |
| 2026-12-03 16:45:00 | 2026-12-03 14:45:00 | 3757.82 | 3766.87 | 3752.93 | 3762.31 | 5189 |

## 2. Known-window fetches (get_closed_candles asks MT5 in server time)

Each window is requested in UTC; `get_closed_candles` converts it to server time (New York + 7) for MT5. The expected server times were converted by hand: summer UTC + 3 hours, winter UTC + 2 hours.

| Window | Requested (UTC) | Expected (server) | Returned (server) | Returned (UTC column) | Check |
|---|---|---|---|---|---|
| US summer (GMT+3): 15 Oct 2026 | 2026-10-15 07:00:00 to 2026-10-15 08:00:00 | 2026-10-15 10:00:00 to 2026-10-15 11:00:00 (5) | 2026-10-15 10:00:00 to 2026-10-15 11:00:00 (5) | 2026-10-15 07:00:00 to 2026-10-15 08:00:00 | match |
| US winter (GMT+2): 10 Nov 2026 | 2026-11-10 08:00:00 to 2026-11-10 09:00:00 | 2026-11-10 10:00:00 to 2026-11-10 11:00:00 (5) | 2026-11-10 10:00:00 to 2026-11-10 11:00:00 (5) | 2026-11-10 08:00:00 to 2026-11-10 09:00:00 | match |

**Result: PASS.**
