# Interim (data preparation) report

Written by `data/interim/scripts/run_all.py` (I8). Plan: `data/interim/interim_plan.md`. Findings acted on: `data/raw/raw_verification_findings.md`, with every row in `data/raw/raw_verification_report.md` (rules in `data/raw/raw_data_verification_steps.md`). Nothing in `data/raw/` is changed.

Processes run: I1, I2, I3, I4, I5, I6, I7, then I8 (this report). Every row a process changed or dropped is listed under it.

## From V&V to interim

Each point carried forward from the V&V (section 2 of the findings file), the check that found it, and the interim process that handles it.

| Point | V&V finding | Found by | Interim process | Status |
|---|---|---|---|---|
| 1 | 2 flat candles in M15 and 7 flat candles in TNX | V2 | I3, I5 | **done** |
| 2 | 1 extra bar in H4 after 2026-09-30, with no M15 candles behind it | V3, V5 | I2 | **done** |
| 3 | In M15, 1 candle is missing and 7 fall outside trading hours; 6 H4 candles are built from more or fewer M15 candles than usual, but all 6 still match M15 | V4a, V5 | I3, I4 | **done** |
| 4 | 31 missing DXY rows: US holidays on which ICE traded but Yahoo printed no row | V4a | I6 | **done** |
| 5 | The spread is 0 on 27.5% of M15 and 43.1% of H4 candles: not usable | V7 | I3, I4 | **done** |
| 6 | Tick volume's quarterly median rises about 4x over the window | V7 | later (features) | not in this stage |
| 7 | 29 gold days with no DXY row, 31 with no SPX or TNX row (US holidays) | V8 | I6 | **done** |
| 8 | Cross-market data has no time of day: each value is known only from its market's close | V0, V6, V8 | I1, I6 | **done** |
| 9 | 2,241 M15 candles with no FXTM candle at the same time | V9b | none | no cleaning needed |
| 10 | 447 M15 candles differ from FXTM by more than 0.1% (344 at 01:00) | V9b | I3 | **done** |
| 11 | TNX differs from FRED on 1 date, DXY on 5; the DXY close of 5 Mar 2025 is stale | V9b | I5 | **done** |
| 12 | 21 isolated wicks, 7 only at Tickmill; 1 opening jump given back by 84% | V10 | I3 | **done** |

## Input files

| file | rows |
|---|---|
| `raw/mt5/XAUUSD_M15_20220701_20260930.csv` | 100,526 |
| `raw/mt5/XAUUSD_H4_20220701_20260930.csv` | 6,580 |
| `raw/yahoo/DXY_D1_20220701_20260930.csv` | 1,068 |
| `raw/yahoo/SPX_D1_20220701_20260930.csv` | 1,066 |
| `raw/yahoo/TNX_D1_20220701_20260930.csv` | 1,066 |
| `raw/verification_validation/calendars/tickmill_xauusd_calendar_2022-07_2026-09.csv` | 1,553 |
| `raw/verification_validation/calendars/GSPC_calendar_2022-07_2026-09.csv` | 1,553 |
| `raw/verification_validation/calendars/TNX_calendar_2022-07_2026-09.csv` | 1,553 |
| `raw/verification_validation/calendars/DX-Y.NYB_calendar_2022-07_2026-09.csv` | 1,553 |

## Output files

| file | rows | columns |
|---|---|---|
| `interim/data_interim/XAUUSD_M15_20220701_20260930.csv` | 100,519 | time, open, high, low, close, tickvol, dxy_date, dxy_close, spx_date, spx_close, tnx_date, tnx_close |
| `interim/data_interim/XAUUSD_H4_20220701_20260930.csv` | 6,579 | time, open, high, low, close, tickvol, dxy_date, dxy_close, spx_date, spx_close, tnx_date, tnx_close |
| `interim/data_interim/DXY_D1_20220701_20260930.csv` | 1,067 | Date, available_from, Adj Close, Close, High, Low, Open, Volume |
| `interim/data_interim/SPX_D1_20220701_20260930.csv` | 1,066 | Date, available_from, Adj Close, Close, High, Low, Open, Volume |
| `interim/data_interim/TNX_D1_20220701_20260930.csv` | 1,066 | Date, available_from, Adj Close, Close, High, Low, Open, Volume |

## Summary

| ID | Process | Done | Result |
|---|---|---|---|
| I1 | One clock for every dataset | Each cross-market row gains available_from (the server time its value is known); gold is already on server time | M15, H4: already on server time (New York + 7, V6), unchanged<br>DXY: available_from added to 1,068 rows; 1,062 at the usual 17:00 New York close (00:00 server the next day), 6 at an earlier close<br>SPX: available_from added to 1,066 rows; 1,057 at the usual 16:00 New York close (23:00 server), 9 at an earlier close<br>TNX: available_from added to 1,066 rows; 1,066 at the usual 15:00 New York close (22:00 server), 0 at an earlier close<br>TNX: 9 early-close days keep 22:00 server (late, never early): 2022-11-25, 2023-07-03, 2023-11-24, 2024-07-03, 2024-11-29, 2024-12-24, 2025-07-03, 2025-11-28, 2025-12-24 |
| I2 | Trim to the window | Drop every row outside 2022-07-01 to 2026-09-30 | M15: 100,526 rows, 0 dropped, 100,526 kept<br>H4: 6,580 rows, 1 dropped, 6,579 kept<br>DXY: 1,068 rows, 0 dropped, 1,068 kept<br>SPX: 1,066 rows, 0 dropped, 1,066 kept<br>TNX: 1,066 rows, 0 dropped, 1,066 kept |
| I3 | Clean the gold M15 | Drop the candles outside trading hours and the spread column; leave the missing candle as a gap (D1); keep every other price unchanged (D2, D3) | M15: 100,526 candles, 7 outside trading hours dropped (2 of them flat), 100,519 kept<br>M15: 1 scheduled candle(s) with no data, left as a gap (D1)<br>M15: spread column dropped (point 5)<br>M15: no price changed; the candles that differ from FXTM, the isolated wicks and the opening jump are kept as they are (D2, D3); every one is listed under V9b and V10 in the raw report |
| I4 | Rebuild H4 from the cleaned M15 | Rebuild every H4 candle from the cleaned M15 (V5 rule); H4 has no spread column | H4: 6,579 broker candles, 6,579 rebuilt from the cleaned M15<br>H4: 0 broker candle(s) with no rebuild, 0 rebuilt candle(s) with no broker candle<br>H4: 5 candle(s) differ from the broker's H4 (they held candles I3 dropped), 6,574 equal it<br>H4: spread column dropped (point 5) |
| I5 | Clean the cross-market data | Drop the stale DXY row of 5 Mar 2025 (D4); keep the flat TNX days | DXY: 1,068 rows, 1 stale row(s) dropped (D4), 1,067 kept<br>TNX: 7 flat days kept unchanged (point 1) |
| I6 | Join the cross-market data onto the gold candles | Each gold candle takes each series' latest close known at its time (as-of join) | M15: DXY close attached to 100,427 candles; 92 before its first value is known (empty)<br>M15: SPX close attached to 100,431 candles; 88 before its first value is known (empty)<br>M15: TNX close attached to 100,435 candles; 84 before its first value is known (empty)<br>H4: DXY close attached to 6,573 candles; 6 before its first value is known (empty)<br>H4: SPX close attached to 6,573 candles; 6 before its first value is known (empty)<br>H4: TNX close attached to 6,573 candles; 6 before its first value is known (empty)<br>DXY: 30 gold trading day(s) with no DXY row of their own; the previous close is carried forward<br>SPX: 31 gold trading day(s) with no SPX row of their own; the previous close is carried forward<br>TNX: 31 gold trading day(s) with no TNX row of their own; the previous close is carried forward |
| I7 | Check the interim output | Re-run V1, V2 and V5 on the cleaned files, and check no value is used before it is known | V1 M15: 100,519 rows, 0 repeated, 0 unordered, 0 empty cells<br>V1 M15: DXY columns empty on 92 candles, all before its first value is known (2022-07-02 00:00:00)<br>V1 M15: SPX columns empty on 88 candles, all before its first value is known (2022-07-01 23:00:00)<br>V1 M15: TNX columns empty on 84 candles, all before its first value is known (2022-07-01 22:00:00)<br>V1 H4: 6,579 rows, 0 repeated, 0 unordered, 0 empty cells<br>V1 H4: DXY columns empty on 6 candles, all before its first value is known (2022-07-02 00:00:00)<br>V1 H4: SPX columns empty on 6 candles, all before its first value is known (2022-07-01 23:00:00)<br>V1 H4: TNX columns empty on 6 candles, all before its first value is known (2022-07-01 22:00:00)<br>V1 DXY: 1,067 rows, 0 repeated, 0 unordered, 0 empty cells<br>V1 SPX: 1,066 rows, 0 repeated, 0 unordered, 0 empty cells<br>V1 TNX: 1,066 rows, 0 repeated, 0 unordered, 0 empty cells<br>V2 M15: 100,519 candles, 0 impossible, 0 flat<br>V2 H4: 6,579 candles, 0 impossible, 0 flat<br>V2 DXY: 1,067 candles, 0 impossible, 0 flat<br>V2 SPX: 1,066 candles, 0 impossible, 0 flat<br>V2 TNX: 1,066 candles, 0 impossible, 7 flat<br>V5: 1 slot(s) whose M15 count differs from the calendar, 1 of them the gap left by D1<br>No look-ahead M15 DXY: 100,427 attached values, 0 used before their available_from<br>No look-ahead M15 SPX: 100,431 attached values, 0 used before their available_from<br>No look-ahead M15 TNX: 100,435 attached values, 0 used before their available_from<br>No look-ahead H4 DXY: 6,573 attached values, 0 used before their available_from<br>No look-ahead H4 SPX: 6,573 attached values, 0 used before their available_from<br>No look-ahead H4 TNX: 6,573 attached values, 0 used before their available_from<br>0 problem(s) |

## I1. One clock for every dataset

From the V&V:

- V6: Tickmill server time is New York + 7 on every trading day (74 out-of-step days and 1,023 others all open at 01:00).
- V0: every cross-market date is a plain date with no time of day.
- V8 / point 8: each cross-market value must be used only from the moment it is known: SPX 16:00, TNX 15:00 and DXY 17:00 New York, earlier on early-close days.

Done: Each cross-market row gains available_from (the server time its value is known); gold is already on server time

Result:

- M15, H4: already on server time (New York + 7, V6), unchanged
- DXY: available_from added to 1,068 rows; 1,062 at the usual 17:00 New York close (00:00 server the next day), 6 at an earlier close
- SPX: available_from added to 1,066 rows; 1,057 at the usual 16:00 New York close (23:00 server), 9 at an earlier close
- TNX: available_from added to 1,066 rows; 1,066 at the usual 15:00 New York close (22:00 server), 0 at an earlier close
- TNX: 9 early-close days keep 22:00 server (late, never early): 2022-11-25, 2023-07-03, 2023-11-24, 2024-07-03, 2024-11-29, 2024-12-24, 2025-07-03, 2025-11-28, 2025-12-24

<details><summary>Rows</summary>

- DXY known earlier than usual (early close): 2022-11-25 (EARLY_CLOSE): closes 13:15 New York, available from 2022-11-25 20:15:00 server
- DXY known earlier than usual (early close): 2023-11-24 (EARLY_CLOSE): closes 13:15 New York, available from 2023-11-24 20:15:00 server
- DXY known earlier than usual (early close): 2024-11-29 (EARLY_CLOSE): closes 13:15 New York, available from 2024-11-29 20:15:00 server
- DXY known earlier than usual (early close): 2024-12-24 (EARLY_CLOSE): closes 13:45 New York, available from 2024-12-24 20:45:00 server
- DXY known earlier than usual (early close): 2025-11-28 (EARLY_CLOSE): closes 13:15 New York, available from 2025-11-28 20:15:00 server
- DXY known earlier than usual (early close): 2025-12-24 (EARLY_CLOSE): closes 13:45 New York, available from 2025-12-24 20:45:00 server
- SPX known earlier than usual (early close): 2022-11-25 (EARLY_CLOSE): closes 13:00 New York, available from 2022-11-25 20:00:00 server
- SPX known earlier than usual (early close): 2023-07-03 (EARLY_CLOSE): closes 13:00 New York, available from 2023-07-03 20:00:00 server
- SPX known earlier than usual (early close): 2023-11-24 (EARLY_CLOSE): closes 13:00 New York, available from 2023-11-24 20:00:00 server
- SPX known earlier than usual (early close): 2024-07-03 (EARLY_CLOSE): closes 13:00 New York, available from 2024-07-03 20:00:00 server
- SPX known earlier than usual (early close): 2024-11-29 (EARLY_CLOSE): closes 13:00 New York, available from 2024-11-29 20:00:00 server
- SPX known earlier than usual (early close): 2024-12-24 (EARLY_CLOSE): closes 13:00 New York, available from 2024-12-24 20:00:00 server
- SPX known earlier than usual (early close): 2025-07-03 (EARLY_CLOSE): closes 13:00 New York, available from 2025-07-03 20:00:00 server
- SPX known earlier than usual (early close): 2025-11-28 (EARLY_CLOSE): closes 13:00 New York, available from 2025-11-28 20:00:00 server
- SPX known earlier than usual (early close): 2025-12-24 (EARLY_CLOSE): closes 13:00 New York, available from 2025-12-24 20:00:00 server

</details>

## I2. Trim to the window

From the V&V:

- V3 / point 2: every file covers the window; one row lies after it, the H4 candle at 1 Oct 2026 00:00 (server).
- V5 / point 2: that H4 candle has no M15 candles behind it.

Done: Drop every row outside 2022-07-01 to 2026-09-30

Result:

- M15: 100,526 rows, 0 dropped, 100,526 kept
- H4: 6,580 rows, 1 dropped, 6,579 kept
- DXY: 1,068 rows, 0 dropped, 1,068 kept
- SPX: 1,066 rows, 0 dropped, 1,066 kept
- TNX: 1,066 rows, 0 dropped, 1,066 kept

<details><summary>Rows</summary>

- H4 row dropped (outside the window): 2026-10-01 00:00:00,4158.28,4160.88,4139.22,4145.28,21503,6

</details>

## I3. Clean the gold M15

From the V&V:

- V4a / point 3: in M15, 7 candles fall outside trading hours and 1 is missing (9 Sep 2026 02:00).
- V2 / point 1: the 2 flat M15 candles (24 Dec 2024 21:00 and 21:15) are 2 of those 7.
- V7 / point 5: the spread is 0 on 27.5% of M15 candles, so the column is not usable.
- V9b, V10 / points 10, 12: 447 candles differ from FXTM by more than 0.1%; 21 isolated wicks and 1 opening jump.

Done: Drop the candles outside trading hours and the spread column; leave the missing candle as a gap (D1); keep every other price unchanged (D2, D3)

Result:

- M15: 100,526 candles, 7 outside trading hours dropped (2 of them flat), 100,519 kept
- M15: 1 scheduled candle(s) with no data, left as a gap (D1)
- M15: spread column dropped (point 5)
- M15: no price changed; the candles that differ from FXTM, the isolated wicks and the opening jump are kept as they are (D2, D3); every one is listed under V9b and V10 in the raw report

<details><summary>Rows</summary>

- M15 candle dropped (outside trading hours): 2024-01-15 21:30:00,2054.67,2054.67,2054.48,2054.48,2,18
- M15 candle dropped (outside trading hours): 2024-02-19 21:30:00,2017.8,2017.8,2017.66,2017.66,3,35
- M15 candle dropped (outside trading hours): 2024-12-24 20:45:00,2616.51,2616.51,2616.27,2616.27,5,125
- M15 candle dropped (outside trading hours): 2024-12-24 21:00:00,2616.27,2616.27,2616.27,2616.27,12,164
- M15 candle dropped (outside trading hours): 2024-12-24 21:15:00,2616.27,2616.27,2616.27,2616.27,3,164
- M15 candle dropped (outside trading hours): 2025-12-24 20:45:00,4479.35,4479.35,4478.48,4478.68,5,7
- M15 candle dropped (outside trading hours): 2026-09-07 21:30:00,4406.24,4406.36,4406.24,4406.31,14,8
- M15 gap left (D1): 2026-09-09 02:00

</details>

## I4. Rebuild H4 from the cleaned M15

From the V&V:

- V5 / point 3: 6 H4 slots hold more or fewer M15 candles than the calendar: 5 hold the candles outside trading hours that I3 drops, 1 lacks the missing candle. All 6 equal their rebuild.
- V7 / point 5: the H4 spread is 0 on 43.1% of candles.

Done: Rebuild every H4 candle from the cleaned M15 (V5 rule); H4 has no spread column

Result:

- H4: 6,579 broker candles, 6,579 rebuilt from the cleaned M15
- H4: 0 broker candle(s) with no rebuild, 0 rebuilt candle(s) with no broker candle
- H4: 5 candle(s) differ from the broker's H4 (they held candles I3 dropped), 6,574 equal it
- H4: spread column dropped (point 5)

<details><summary>Rows</summary>

- H4 candle changed by the rebuild: 2024-01-15 20:00:00: close 2054.48 -> 2054.7; tickvol 1472 -> 1470
- H4 candle changed by the rebuild: 2024-02-19 20:00:00: close 2017.66 -> 2017.87; tickvol 813 -> 810
- H4 candle changed by the rebuild: 2024-12-24 20:00:00: close 2616.27 -> 2616.16; tickvol 2653 -> 2633
- H4 candle changed by the rebuild: 2025-12-24 20:00:00: close 4478.68 -> 4479.35; tickvol 6183 -> 6178
- H4 candle changed by the rebuild: 2026-09-07 20:00:00: close 4406.31 -> 4406.24; tickvol 5704 -> 5690

</details>

## I5. Clean the cross-market data

From the V&V:

- V9b / point 11: DXY's close of 5 Mar 2025 is a confirmed stale value; TNX differs from FRED on 1 date and DXY on 4 others, all timing differences.
- V2 / point 1: TNX has 7 flat days, the bond-market holidays when Cboe was open.

Done: Drop the stale DXY row of 5 Mar 2025 (D4); keep the flat TNX days

Result:

- DXY: 1,068 rows, 1 stale row(s) dropped (D4), 1,067 kept
- TNX: 7 flat days kept unchanged (point 1)

<details><summary>Rows</summary>

- DXY row dropped (stale close, repeats the day before): 2025-03-05,2025-03-06 00:00:00,105.73999786376953,105.73999786376953,105.7699966430664,104.26000213623047,105.62000274658203,0
- TNX flat day kept: 2022-10-10,2022-10-10 22:00:00,3.888000011444092,3.888000011444092,3.888000011444092,3.888000011444092,3.888000011444092,0
- TNX flat day kept: 2022-11-11,2022-11-11 22:00:00,3.812999963760376,3.812999963760376,3.812999963760376,3.812999963760376,3.812999963760376,0
- TNX flat day kept: 2023-10-09,2023-10-09 22:00:00,4.796999931335449,4.796999931335449,4.796999931335449,4.796999931335449,4.796999931335449,0
- TNX flat day kept: 2024-10-14,2024-10-14 22:00:00,4.0980000495910645,4.0980000495910645,4.0980000495910645,4.0980000495910645,4.0980000495910645,0
- TNX flat day kept: 2024-11-11,2024-11-11 22:00:00,4.308000087738037,4.308000087738037,4.308000087738037,4.308000087738037,4.308000087738037,0
- TNX flat day kept: 2025-10-13,2025-10-13 22:00:00,4.051000118255615,4.051000118255615,4.051000118255615,4.051000118255615,4.051000118255615,0
- TNX flat day kept: 2025-11-11,2025-11-11 22:00:00,4.119999885559082,4.119999885559082,4.119999885559082,4.119999885559082,4.119999885559082,0

</details>

## I6. Join the cross-market data onto the gold candles

From the V&V:

- V8 / point 8: each cross-market value is known only from its market's close (I1 gave every row its available_from).
- V8 / point 7: 29 gold trading days have no DXY row and 31 no SPX or TNX row, all US holidays, never 2 in a row.
- V4a / point 4: the 31 missing DXY rows are US holidays on which ICE traded (D5: forward-fill).

Done: Each gold candle takes each series' latest close known at its time (as-of join)

Result:

- M15: DXY close attached to 100,427 candles; 92 before its first value is known (empty)
- M15: SPX close attached to 100,431 candles; 88 before its first value is known (empty)
- M15: TNX close attached to 100,435 candles; 84 before its first value is known (empty)
- H4: DXY close attached to 6,573 candles; 6 before its first value is known (empty)
- H4: SPX close attached to 6,573 candles; 6 before its first value is known (empty)
- H4: TNX close attached to 6,573 candles; 6 before its first value is known (empty)
- DXY: 30 gold trading day(s) with no DXY row of their own; the previous close is carried forward
- SPX: 31 gold trading day(s) with no SPX row of their own; the previous close is carried forward
- TNX: 31 gold trading day(s) with no TNX row of their own; the previous close is carried forward

<details><summary>Rows</summary>

- DXY day carried forward: 2022-07-04: keeps the close of 2022-07-01
- DXY day carried forward: 2022-09-05: keeps the close of 2022-09-02
- DXY day carried forward: 2022-11-24: keeps the close of 2022-11-23
- DXY day carried forward: 2023-01-16: keeps the close of 2023-01-13
- DXY day carried forward: 2023-02-20: keeps the close of 2023-02-17
- DXY day carried forward: 2023-05-29: keeps the close of 2023-05-26
- DXY day carried forward: 2023-06-19: keeps the close of 2023-06-16
- DXY day carried forward: 2023-07-04: keeps the close of 2023-07-03
- DXY day carried forward: 2023-09-04: keeps the close of 2023-09-01
- DXY day carried forward: 2023-11-23: keeps the close of 2023-11-22
- DXY day carried forward: 2024-01-15: keeps the close of 2024-01-12
- DXY day carried forward: 2024-02-19: keeps the close of 2024-02-16
- DXY day carried forward: 2024-05-27: keeps the close of 2024-05-24
- DXY day carried forward: 2024-06-19: keeps the close of 2024-06-18
- DXY day carried forward: 2024-07-04: keeps the close of 2024-07-03
- DXY day carried forward: 2024-09-02: keeps the close of 2024-08-30
- DXY day carried forward: 2024-11-28: keeps the close of 2024-11-27
- DXY day carried forward: 2025-01-20: keeps the close of 2025-01-17
- DXY day carried forward: 2025-02-17: keeps the close of 2025-02-14
- DXY day carried forward: 2025-03-05: keeps the close of 2025-03-04
- DXY day carried forward: 2025-06-19: keeps the close of 2025-06-18
- DXY day carried forward: 2025-07-04: keeps the close of 2025-07-03
- DXY day carried forward: 2025-09-01: keeps the close of 2025-08-29
- DXY day carried forward: 2025-11-27: keeps the close of 2025-11-26
- DXY day carried forward: 2026-01-19: keeps the close of 2026-01-16
- DXY day carried forward: 2026-02-16: keeps the close of 2026-02-13
- DXY day carried forward: 2026-05-25: keeps the close of 2026-05-22
- DXY day carried forward: 2026-06-19: keeps the close of 2026-06-18
- DXY day carried forward: 2026-07-03: keeps the close of 2026-07-02
- DXY day carried forward: 2026-09-07: keeps the close of 2026-09-04
- SPX day carried forward: 2022-07-04: keeps the close of 2022-07-01
- SPX day carried forward: 2022-09-05: keeps the close of 2022-09-02
- SPX day carried forward: 2022-11-24: keeps the close of 2022-11-23
- SPX day carried forward: 2023-01-16: keeps the close of 2023-01-13
- SPX day carried forward: 2023-02-20: keeps the close of 2023-02-17
- SPX day carried forward: 2023-05-29: keeps the close of 2023-05-26
- SPX day carried forward: 2023-06-19: keeps the close of 2023-06-16
- SPX day carried forward: 2023-07-04: keeps the close of 2023-07-03
- SPX day carried forward: 2023-09-04: keeps the close of 2023-09-01
- SPX day carried forward: 2023-11-23: keeps the close of 2023-11-22
- SPX day carried forward: 2024-01-15: keeps the close of 2024-01-12
- SPX day carried forward: 2024-02-19: keeps the close of 2024-02-16
- SPX day carried forward: 2024-05-27: keeps the close of 2024-05-24
- SPX day carried forward: 2024-06-19: keeps the close of 2024-06-18
- SPX day carried forward: 2024-07-04: keeps the close of 2024-07-03
- SPX day carried forward: 2024-09-02: keeps the close of 2024-08-30
- SPX day carried forward: 2024-11-28: keeps the close of 2024-11-27
- SPX day carried forward: 2025-01-09: keeps the close of 2025-01-08
- SPX day carried forward: 2025-01-20: keeps the close of 2025-01-17
- SPX day carried forward: 2025-02-17: keeps the close of 2025-02-14
- SPX day carried forward: 2025-05-26: keeps the close of 2025-05-23
- SPX day carried forward: 2025-06-19: keeps the close of 2025-06-18
- SPX day carried forward: 2025-07-04: keeps the close of 2025-07-03
- SPX day carried forward: 2025-09-01: keeps the close of 2025-08-29
- SPX day carried forward: 2025-11-27: keeps the close of 2025-11-26
- SPX day carried forward: 2026-01-19: keeps the close of 2026-01-16
- SPX day carried forward: 2026-02-16: keeps the close of 2026-02-13
- SPX day carried forward: 2026-05-25: keeps the close of 2026-05-22
- SPX day carried forward: 2026-06-19: keeps the close of 2026-06-18
- SPX day carried forward: 2026-07-03: keeps the close of 2026-07-02
- SPX day carried forward: 2026-09-07: keeps the close of 2026-09-04
- TNX day carried forward: 2022-07-04: keeps the close of 2022-07-01
- TNX day carried forward: 2022-09-05: keeps the close of 2022-09-02
- TNX day carried forward: 2022-11-24: keeps the close of 2022-11-23
- TNX day carried forward: 2023-01-16: keeps the close of 2023-01-13
- TNX day carried forward: 2023-02-20: keeps the close of 2023-02-17
- TNX day carried forward: 2023-05-29: keeps the close of 2023-05-26
- TNX day carried forward: 2023-06-19: keeps the close of 2023-06-16
- TNX day carried forward: 2023-07-04: keeps the close of 2023-07-03
- TNX day carried forward: 2023-09-04: keeps the close of 2023-09-01
- TNX day carried forward: 2023-11-23: keeps the close of 2023-11-22
- TNX day carried forward: 2024-01-15: keeps the close of 2024-01-12
- TNX day carried forward: 2024-02-19: keeps the close of 2024-02-16
- TNX day carried forward: 2024-05-27: keeps the close of 2024-05-24
- TNX day carried forward: 2024-06-19: keeps the close of 2024-06-18
- TNX day carried forward: 2024-07-04: keeps the close of 2024-07-03
- TNX day carried forward: 2024-09-02: keeps the close of 2024-08-30
- TNX day carried forward: 2024-11-28: keeps the close of 2024-11-27
- TNX day carried forward: 2025-01-09: keeps the close of 2025-01-08
- TNX day carried forward: 2025-01-20: keeps the close of 2025-01-17
- TNX day carried forward: 2025-02-17: keeps the close of 2025-02-14
- TNX day carried forward: 2025-05-26: keeps the close of 2025-05-23
- TNX day carried forward: 2025-06-19: keeps the close of 2025-06-18
- TNX day carried forward: 2025-07-04: keeps the close of 2025-07-03
- TNX day carried forward: 2025-09-01: keeps the close of 2025-08-29
- TNX day carried forward: 2025-11-27: keeps the close of 2025-11-26
- TNX day carried forward: 2026-01-19: keeps the close of 2026-01-16
- TNX day carried forward: 2026-02-16: keeps the close of 2026-02-13
- TNX day carried forward: 2026-05-25: keeps the close of 2026-05-22
- TNX day carried forward: 2026-06-19: keeps the close of 2026-06-18
- TNX day carried forward: 2026-07-03: keeps the close of 2026-07-02
- TNX day carried forward: 2026-09-07: keeps the close of 2026-09-04

</details>

## I7. Check the interim output

From the V&V:

- Plan, I7: re-run V1, V2 and V5 on the cleaned files, and check that no value is used before it is known.

Done: Re-run V1, V2 and V5 on the cleaned files, and check no value is used before it is known

Result:

- V1 M15: 100,519 rows, 0 repeated, 0 unordered, 0 empty cells
- V1 M15: DXY columns empty on 92 candles, all before its first value is known (2022-07-02 00:00:00)
- V1 M15: SPX columns empty on 88 candles, all before its first value is known (2022-07-01 23:00:00)
- V1 M15: TNX columns empty on 84 candles, all before its first value is known (2022-07-01 22:00:00)
- V1 H4: 6,579 rows, 0 repeated, 0 unordered, 0 empty cells
- V1 H4: DXY columns empty on 6 candles, all before its first value is known (2022-07-02 00:00:00)
- V1 H4: SPX columns empty on 6 candles, all before its first value is known (2022-07-01 23:00:00)
- V1 H4: TNX columns empty on 6 candles, all before its first value is known (2022-07-01 22:00:00)
- V1 DXY: 1,067 rows, 0 repeated, 0 unordered, 0 empty cells
- V1 SPX: 1,066 rows, 0 repeated, 0 unordered, 0 empty cells
- V1 TNX: 1,066 rows, 0 repeated, 0 unordered, 0 empty cells
- V2 M15: 100,519 candles, 0 impossible, 0 flat
- V2 H4: 6,579 candles, 0 impossible, 0 flat
- V2 DXY: 1,067 candles, 0 impossible, 0 flat
- V2 SPX: 1,066 candles, 0 impossible, 0 flat
- V2 TNX: 1,066 candles, 0 impossible, 7 flat
- V5: 1 slot(s) whose M15 count differs from the calendar, 1 of them the gap left by D1
- No look-ahead M15 DXY: 100,427 attached values, 0 used before their available_from
- No look-ahead M15 SPX: 100,431 attached values, 0 used before their available_from
- No look-ahead M15 TNX: 100,435 attached values, 0 used before their available_from
- No look-ahead H4 DXY: 6,573 attached values, 0 used before their available_from
- No look-ahead H4 SPX: 6,573 attached values, 0 used before their available_from
- No look-ahead H4 TNX: 6,573 attached values, 0 used before their available_from
- 0 problem(s)

<details><summary>Rows</summary>

- M15 candles with no DXY value yet: 2022-07-01 01:00 to 2022-07-01 23:45 (92 candles)
- M15 candles with no SPX value yet: 2022-07-01 01:00 to 2022-07-01 22:45 (88 candles)
- M15 candles with no TNX value yet: 2022-07-01 01:00 to 2022-07-01 21:45 (84 candles)
- H4 candles with no DXY value yet: 2022-07-01 00:00 to 2022-07-01 20:00 (6 candles)
- H4 candles with no SPX value yet: 2022-07-01 00:00 to 2022-07-01 20:00 (6 candles)
- H4 candles with no TNX value yet: 2022-07-01 00:00 to 2022-07-01 20:00 (6 candles)
- slot with an unscheduled M15 count: 2026-09-09 00:00: scheduled 12, present 11 (gap left by D1)

</details>
