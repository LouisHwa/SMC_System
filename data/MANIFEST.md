# Data manifest

One row per file under `data/`. Appended by `data/raw/scripts/pull_raw_data.py`.

| file                                         | source                     | symbol / ticker | timeframe | requested range                                                                  | first timestamp     | last timestamp      | rows    | pulled at               | notes                                                                                                                                                                                                 |
| -------------------------------------------- | -------------------------- | --------------- | --------- | -------------------------------------------------------------------------------- | ------------------- | ------------------- | ------- | ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `raw/mt5/XAUUSD_M15_20220701_20260930.csv` | Tickmill MT5 demo          | XAUUSD          | M15       | 2022-07-01 00:00 to 2026-10-01 00:00 (read by MT5 as broker time, end inclusive) | 2022-07-01 01:00:00 | 2026-09-30 23:45:00 | 100,526 | 2026-10-08 21:40:35 +08 | timestamps are broker server time (naive). GMT+2 winter, GMT+3 summer (US DST)                                                                                                                        |
| `raw/mt5/XAUUSD_H4_20220701_20260930.csv`  | Tickmill MT5 demo          | XAUUSD          | H4        | 2022-07-01 00:00 to 2026-10-01 00:00 (read by MT5 as broker time, end inclusive) | 2022-07-01 00:00:00 | 2026-10-01 00:00:00 | 6,580   | 2026-10-08 21:40:35 +08 | timestamps are broker server time (naive). GMT+2 winter, GMT+3 summer (US DST)                                                                                                                        |
| `raw/mt5/XAUUSD_symbol_info.json`          | Tickmill MT5 demo          | XAUUSD          | n/a       | live symbol properties at pull time                                              | n/a                 | n/a                 | 13      | 2026-10-08 21:40:35 +08 | digits=2, point=0.01, contract=100.0, spread=24 pts                                                                                                                                                   |
| `raw/yahoo/DXY_D1_20220701_20260930.csv`   | Yahoo Finance via yfinance | DX-Y.NYB        | D1        | 2022-07-01 to 2026-10-01 (end exclusive, so 2026-09-30 is included)              | 2022-07-01 00:00:00 | 2026-09-30 00:00:00 | 1,068   | 2026-10-08 21:40:35 +08 | auto_adjust=False; columns: Date, Adj Close, Close, High, Low, Open, Volume; dates as returned by Yahoo, not converted to broker time; Volume is all zero (expected for DXY), kept anyway             |
| `raw/yahoo/SPX_D1_20220701_20260930.csv`   | Yahoo Finance via yfinance | ^GSPC           | D1        | 2022-07-01 to 2026-10-01 (end exclusive, so 2026-09-30 is included)              | 2022-07-01 00:00:00 | 2026-09-30 00:00:00 | 1,066   | 2026-10-08 21:40:35 +08 | auto_adjust=False; columns: Date, Adj Close, Close, High, Low, Open, Volume; dates as returned by Yahoo, not converted to broker time                                                                 |
| `raw/yahoo/TNX_D1_20220701_20260930.csv`   | Yahoo Finance via yfinance | ^TNX            | D1        | 2022-07-01 to 2026-10-01 (end exclusive, so 2026-09-30 is included)              | 2022-07-01 00:00:00 | 2026-09-30 00:00:00 | 1,066   | 2026-10-08 21:40:35 +08 | auto_adjust=False; columns: Date, Adj Close, Close, High, Low, Open, Volume; dates as returned by Yahoo, not converted to broker time; TNX scale: percent (median close 4.20, so 4.25% reads as 4.25) |

## Notes

**Why the last timestamps differ**

- MT5 bar times are open times. The M15 bar at 23:45 covers 23:45 to 23:59,
  so an M15 file ending at 2026-09-30 23:45 includes the full last day.
- MT5 reads the requested dates as broker server time and includes a bar that
  opens exactly on the end date. H4 therefore has one extra bar at
  2026-10-01 00:00. M15 has no bar at that time because XAUUSD has a daily
  break from 00:00 to 01:00 broker time.
- Yahoo's end date is exclusive, so its last row is 2026-09-30.
- The extra H4 bar is outside the study window and is removed when the
  interim stage trims all series to 2026-09-30.

**Why the first timestamps differ**

- M15 starts at 01:00 because of the daily 00:00 to 01:00 break.
- H4 starts at 00:00 because that bar covers 00:00 to 04:00, and trading
  resumes inside it.
- Yahoo dates show 00:00:00 as a placeholder for the whole New York trading
  day. It is not midnight broker time.

**Other**

- DXY has 2 more rows than SPX and TNX because DXY trades on some days when
  US stock markets are closed.
- rows for symbol_info.json is the number of fields in the file (13).
- spread_at_pull_points is a single snapshot taken at pull time. The per-bar spread column in the M15 file is not used: V7 found it is 0 (not recorded) on 27.5% of M15 candles, mostly before mid-2024. The backtest uses a fixed spread cost, tested at 8, 16 and 24 points
