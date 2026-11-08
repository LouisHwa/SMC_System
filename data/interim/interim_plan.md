# Interim Stage: Plan

CP2, CRISP-DM **Data Preparation**. Updated 29 Oct 2026.

- **Input:** the raw files in `data/raw/` (pull of 2026-10-08 21:40:35 +08), never changed.
- **Points to act on:** `data/raw/raw_verification_findings.md`, section 2 "Points carried forward to the interim stage" (points 1–12), with every row behind them in `data/raw/raw_verification_report.md`.
- **Code:** one script per process in `data/interim/scripts/`, plus a master that runs them in order.
- **Output:** cleaned files in `data/interim/data_interim/`, and `data/interim/interim_report.md`, which lists every row each process changed or dropped.

## Ground rules

- **Raw stays raw.** Every process takes the previous process's tables and returns new ones; `run_all.py` writes the cleaned files to `data/interim/data_interim/` once, at the end. Nothing in `data/raw/` is written.
- **Every change is listed.** The report names each row a process drops, changes or adds, with the reason (the raw report's full-detail rule applies here too).
- **No look-ahead.** A value is attached to a gold candle only from the moment it was known.
- **Same input, same output.** The report carries no run time, so the same inputs always give the same report.
- **Decide before running.** Each process's choices are written down here first, then coded.

## The processes

| ID | Process | Description | Points |
|---|---|---|---|
| I1 | One clock for every dataset | Put every dataset on Tickmill server time (New York + 7). Gold is already on it; each cross-market row gains an `available_from` time, the moment its value is known | 8 |
| I2 | Trim to the window | Drop rows outside 1 Jul 2022 to 30 Sep 2026: the H4 candle at 1 Oct 2026 00:00 | 2 |
| I3 | Clean the gold M15 | Drop the 7 candles outside trading hours (including the 2 flat ones) and the spread column; leave the 9 Sep 2026 02:00 gap; keep the candles that differ from FXTM, the wicks and the opening jump unchanged | 1 (M15), 3, 5, 10, 12 |
| I4 | Rebuild H4 from the cleaned M15 | Rebuild every H4 candle from the cleaned M15, so H4 always agrees with M15; this settles the 5 H4 candles that held the removed candles, and H4 loses its spread column | 3 (H4), 5 (H4) |
| I5 | Clean the cross-market data | Drop the stale DXY row of 5 Mar 2025; keep the 7 flat TNX days | 1 (TNX), 11 |
| I6 | Join the cross-market data onto the gold candles | Each gold candle takes the latest cross-market close whose `available_from` is at or before the candle's open time (an "as-of" join), so a close that arrives while a candle is running is used from the next candle: never early, at most one candle late. The previous close is carried forward across days with no row (the 31 missing DXY rows, US holidays, the dropped 5 Mar 2025 row) | 4, 7, 8 |
| I7 | Check the interim output | Re-run the checks that must still hold on the cleaned files (V1, V2, V5) and a no-look-ahead check | n/a |
| I8 | Write the interim report | Inputs, every process's changes row by row, and the I7 results | n/a |

---

### I1. One clock for every dataset (point 8)
The master clock is **Tickmill server time (New York + 7)**: the gold candles are already on it, and V6 confirmed it on every trading day.
- **Gold M15 and H4:** already on server time, so nothing changes.
- **Cross-market data (DXY, SPX, TNX):** each row is a New York date with no time. Give each row an `available_from` time on the server clock, using each day's closing time from its calendar:
  - SPX: 23:00 server on its date (16:00 New York); 20:00 on its 9 early-close days.
  - TNX: 22:00 server on its date (15:00 New York, checked by hand, as its calendar has no closing time).
  - DXY: 00:00 server the next day (17:00 New York); earlier on its 6 early-close days.

### I2. Trim to the window (point 2)
- Drop the H4 candle at 1 Oct 2026 00:00, the only row outside the window (V3), which also has no M15 candles behind it (V5).

### I3. Clean the gold M15 (points 1, 3, 5, 10, 12)
- Drop the 7 bars outside the scheduled hours (point 3, V4a). They include the 2 flat M15 candles (point 1, V2).
- Drop the spread column (point 5, V7); the backtest uses a fixed cost tested at several levels (for example 8, 16 and 24 points).
- Keep all 21 isolated wicks and the 2023-10-23 opening jump unchanged (point 12): 14 wicks are confirmed real by FXTM; the other 7 and the jump are among the candles kept under D2 and D3.
- **Decision D1 (point 3), settled: leave the gap.** The missing candle at 9 Sep 2026 02:00 (V4a, V5) is not filled, as the broker's own history lacks it too and filling it would invent a price; the gap is noted in the interim report.
- **Decision D2 (points 10, 12), settled: keep unchanged.** The 01:00 reopen candle, where Tickmill's first price often differs from FXTM's (V9b: 344 candles outside "agrees", 18 beyond 0.5%, including the 2023-10-23 opening jump and 4 of the 7 Tickmill-only wicks). The system trades on Tickmill, so it is tested on the prices it will see live; FXTM only explains the differences.
- **Decision D3 (points 10, 12), settled: keep unchanged.** The 103 other gold candles outside "agrees" with FXTM (V9b, V10): the 4 fails (29 Jan 2026 17:15 and 17:30, 2 Feb 2026 03:00 and 03:15) and 99 in the warning band, among them 3 isolated wicks (2022-11-23 15:30, 2023-01-12 15:30, 2023-11-13 01:30). Kept for the same reason as D2.

### I4. Rebuild H4 from the cleaned M15 (points 3, 5)
- Rebuild each H4 candle from the cleaned M15 in its slot, with the V5 rule (open = first open, high = highest high, low = lowest low, close = last close, tick volume = sum).
- The rebuilt H4 has no spread column, as the cleaned M15 has none (point 5).

### I5. Clean the cross-market data (points 1, 11)
- Keep the 7 flat TNX days (point 1, V2).
- **Decision D4 (point 11), settled: drop the row.** The DXY close of 5 Mar 2025 repeats 4 March's (V9b), so the row is removed and, as in D5, the previous close is carried forward by the I6 join until the next real close is known.

### I6. Join the cross-market data onto the gold candles (points 4, 7, 8)
- Each gold candle (M15 and H4) takes, for each cross-market series, the latest close whose `available_from` (I1) is at or before the candle's **open time**, so no value is used before its market has closed (point 8). A candle is labelled by its open time (the H4 candle "20:00" runs 20:00 to 24:00), so a close that arrives while a candle is running is used from the next candle: never early, at most one candle late. Example, 4 Mar 2025: SPX's close is known from 23:00, so the M15 candle 22:45 keeps 3 March's close and the 23:00 candle takes 4 March's.
- Only the close of each series is attached: two columns per series, `<series>_date` (the New York date of the row used) and `<series>_close`. The open, high and low stay in the cross-market files.
- Candles on 1 Jul 2022 before a series' first close is known (inside the warm-up quarter) have nothing to take, so their two cells stay empty. The candles are kept, as their gold prices are needed to establish the first market structure in Layer 1.
- A day with no new row simply keeps the previous value (forward-fill): the US holidays when gold trades (point 7) and the dropped 5 Mar 2025 DXY row (D4).
- **Decision D5 (point 4), settled: forward-fill, no mark.** The 31 missing DXY rows, US holidays on which ICE traded but Yahoo printed no row (V4a), are treated as no new value: each gold candle keeps the previous DXY close, as ICE's notices say the settlement on these days likely equals the prior day's.

### I7. Check the interim output
Re-run on the cleaned files:
- no repeated or unordered times, no empty cells (V1);
- valid candles (V2);
- every H4 slot holds the number of M15 candles the calendar schedules (V5; H4 equals M15 by construction, as I4 rebuilds it);
- **no look-ahead:** every attached value's `available_from` is at or before its candle's time.

Expected on the cleaned files: V5 still shows the 9 Sep 2026 00:00 slot one M15 candle short (the gap left by D1), and V2 still counts the 7 flat TNX days (kept).

### I8. Write the interim report
- Inputs, every process's changes row by row, and the I7 results.

## Points that need no cleaning

| Point | Why no cleaning |
|---|---|
| 6 | Tick volume is used relative to its recent level, which is a feature: it belongs to feature building (`data/processed/`), not cleaning. |
| 9 | The candles with no FXTM candle could not be compared; this is a limitation, not an error. |
| 11 (the TNX and DXY gaps) | Timing differences between the two sources; the values themselves are correct. Only the stale DXY close is cleaned (D4). |

## Decisions (all settled)

| ID | Process | Points | Decision |
|---|---|---|---|
| D1 | I3 | 3 | The missing 9 Sep 2026 02:00 candle. **Settled: leave the gap** |
| D2 | I3 | 10, 12 | The 01:00 reopen candle (344 candles). **Settled: keep unchanged** |
| D3 | I3 | 10, 12 | The 103 other gold candles outside "agrees" with FXTM. **Settled: keep unchanged** |
| D4 | I5 | 11 | The stale DXY close of 5 Mar 2025. **Settled: drop the row** |
| D5 | I6 | 4 | The 31 missing DXY rows. **Settled: forward-fill, no mark** |
