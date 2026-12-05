# Live demo: Data Check (MT5 against the stored data)

Written by `live_demo/checks/data_check.py`, run 2026-12-03 15:02 UTC. Read-only. Every MT5 M15 candle of September 2026 (server time), fetched with `get_closed_candles`, against the stored interim M15 (`data/interim/data_interim/XAUUSD_M15_20220701_20260930.csv`, the data the warm-up replays), candle by candle: timestamp, open, high, low and close.

**Result: PASS.** The only difference is the Mon 2026-09-07 21:30:00 candle, which MT5 has and the stored data does not because the interim stage dropped it on purpose (step I3, outside trading hours); nothing else differs.

| Measure | Count |
|---|---|
| Stored candles (September 2026) | 2013 |
| MT5 candles | 2014 |
| Compared (same timestamp) | 2013 |
| Matches (open, high, low and close equal) | 2013 |
| Mismatches | 0 |
| Missing from MT5 (stored only) | 0 |
| Missing from the stored data (MT5 only) | 1 |

## Candles MT5 has and the stored data does not

Each one is looked up in `data/interim/interim_report.md`.

| Server time | Day | Open | High | Low | Close | Tick volume | Explanation |
|---|---|---|---|---|---|---|---|
| 2026-09-07 21:30:00 | Mon | 4406.24 | 4406.36 | 4406.24 | 4406.31 | 14 | dropped on purpose by I3: `M15 candle dropped (outside trading hours): 2026-09-07 21:30:00,4406.24,4406.36,4406.24,4406.31,14,8` |

The Tickmill calendar used by the interim stage (`data/raw/verification_validation/calendars/tickmill_xauusd_calendar_2022-07_2026-09.csv`) has Mon 7 Sep 2026 (US Labour Day) as an early-close day with its last scheduled candle at 21:15 server time.

## Candles with a different open, high, low or close

None.

## Candles the stored data has and MT5 does not

None.

The broker's own missing candle (Wed 9 Sep 2026 02:00, interim decision D1) is missing on both sides, so it does not appear here.
