# Live demo: Live Check (Tickmill demo)

Written by `live_demo/checks/live_check.py`, run 2026-12-05 17:54 UTC (server 2026-12-05 19:54). Read-only. The login number is never shown; only whether it matches `.env`.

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

Last 5 closed M15 candles at server time 2026-12-05 19:54:42 (the candle still forming is never included):

| Server time | UTC | Open | High | Low | Close | Tick volume |
|---|---|---|---|---|---|---|
| 2026-12-04 22:45:00 | 2026-12-04 20:45:00 | 3784.26 | 3789.79 | 3782.09 | 3786.36 | 4339 |
| 2026-12-04 23:00:00 | 2026-12-04 21:00:00 | 3786.13 | 3786.86 | 3780.63 | 3783.79 | 2405 |
| 2026-12-04 23:15:00 | 2026-12-04 21:15:00 | 3783.79 | 3786.99 | 3783.01 | 3783.79 | 1511 |
| 2026-12-04 23:30:00 | 2026-12-04 21:30:00 | 3783.79 | 3792.37 | 3783.79 | 3789.89 | 2129 |
| 2026-12-04 23:45:00 | 2026-12-04 21:45:00 | 3789.92 | 3796.01 | 3788.66 | 3793.48 | 2457 |

## 2. Known-window fetches (get_closed_candles asks MT5 in server time)

Each window is requested in UTC; `get_closed_candles` converts it to server time (New York + 7) for MT5. The expected server times were converted by hand: summer UTC + 3 hours, winter UTC + 2 hours.

| Window | Requested (UTC) | Expected (server) | Returned (server) | Returned (UTC column) | Check |
|---|---|---|---|---|---|
| US summer (GMT+3): 15 Oct 2026 | 2026-10-15 07:00:00 to 2026-10-15 08:00:00 | 2026-10-15 10:00:00 to 2026-10-15 11:00:00 (5) | 2026-10-15 10:00:00 to 2026-10-15 11:00:00 (5) | 2026-10-15 07:00:00 to 2026-10-15 08:00:00 | match |
| US winter (GMT+2): 10 Nov 2026 | 2026-11-10 08:00:00 to 2026-11-10 09:00:00 | 2026-11-10 10:00:00 to 2026-11-10 11:00:00 (5) | 2026-11-10 10:00:00 to 2026-11-10 11:00:00 (5) | 2026-11-10 08:00:00 to 2026-11-10 09:00:00 | match |

**Result: PASS.**
