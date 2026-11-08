# Second sources for V9b

One row per file. Appended by `data/raw/scripts/pull_second_source.py` (FRED) and `data/raw/scripts/pull_second_broker.py` (FXTM). Pulled at is Malaysia time (GMT+8).

FXTM is a second broker. Its XAUUSD M15 candles come from an FXTM MT5 demo account and are the second source for Tickmill's gold. FXTM's server clock follows European daylight saving, so each FXTM time is moved to Tickmill server time (New York + 7); the file keeps both (`time` and `fxtm_time`).

FRED is the Federal Reserve Bank of St. Louis's free data site. Series whose code starts with **DEX** are FRED's **daily exchange rates**: the noon New York buying rates from the Federal Reserve's H.10 release ("DEX" + the currency pair, e.g. DEXUSEU = US dollars per euro). The six DEX series are the six currencies inside the US Dollar Index (DXY). Yahoo's DXY has no FRED series of its own, so V9b rebuilds the index from these six rates with ICE's published formula and compares it with Yahoo's DXY.

| file | what it is | used for in V9b | url | pulled at | rows | first date | last date | rows without a value |
|---|---|---|---|---|---|---|---|---|
| `fred/DGS10.csv` | 10-year US Treasury constant-maturity yield, percent | Compared with Yahoo ^TNX | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10&cosd=2022-07-01&coed=2026-09-30 | 2026-10-20 22:34:07 +08 | 1,109 | 2022-07-01 | 2026-09-30 | 47 |
| `fred/SP500.csv` | S&P 500 index, daily close | Compared with Yahoo ^GSPC | https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500&cosd=2022-07-01&coed=2026-09-30 | 2026-10-20 22:34:07 +08 | 1,109 | 2022-07-01 | 2026-09-30 | 43 |
| `fred/DEXUSEU.csv` | US dollars per euro (EURUSD), noon New York | Rebuilds DXY (weight 57.6%) | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXUSEU&cosd=2022-07-01&coed=2026-09-30 | 2026-10-20 22:34:07 +08 | 1,109 | 2022-07-01 | 2026-09-30 | 46 |
| `fred/DEXJPUS.csv` | Japanese yen per US dollar (USDJPY), noon New York | Rebuilds DXY (weight 13.6%) | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXJPUS&cosd=2022-07-01&coed=2026-09-30 | 2026-10-20 22:34:07 +08 | 1,109 | 2022-07-01 | 2026-09-30 | 46 |
| `fred/DEXUSUK.csv` | US dollars per British pound (GBPUSD), noon New York | Rebuilds DXY (weight 11.9%) | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXUSUK&cosd=2022-07-01&coed=2026-09-30 | 2026-10-20 22:34:07 +08 | 1,109 | 2022-07-01 | 2026-09-30 | 46 |
| `fred/DEXCAUS.csv` | Canadian dollars per US dollar (USDCAD), noon New York | Rebuilds DXY (weight 9.1%) | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXCAUS&cosd=2022-07-01&coed=2026-09-30 | 2026-10-20 22:34:07 +08 | 1,109 | 2022-07-01 | 2026-09-30 | 46 |
| `fred/DEXSDUS.csv` | Swedish kronor per US dollar (USDSEK), noon New York | Rebuilds DXY (weight 4.2%) | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXSDUS&cosd=2022-07-01&coed=2026-09-30 | 2026-10-20 22:34:07 +08 | 1,109 | 2022-07-01 | 2026-09-30 | 46 |
| `fred/DEXSZUS.csv` | Swiss francs per US dollar (USDCHF), noon New York | Rebuilds DXY (weight 3.6%) | https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXSZUS&cosd=2022-07-01&coed=2026-09-30 | 2026-10-20 22:34:07 +08 | 1,109 | 2022-07-01 | 2026-09-30 | 46 |
| `FXTM_XAUUSD/XAUUSD_M15_20220701_20260930.csv` | FXTM XAUUSD M15 candles, moved from FXTM time (Europe/Athens) to Tickmill server time (New York + 7) | Compared with Tickmill XAUUSD M15 | MT5 copy_rates_range, ForexTimeFXTM-Demo01 (FXTM), XAUUSD M15 | 2026-10-23 19:16:27 +08 | 98,302 | 2022-07-01 01:00:00 | 2026-09-30 23:45:00 | 0 |
