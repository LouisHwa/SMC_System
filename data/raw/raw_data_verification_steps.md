# Raw Data Checks: Verification and Validation

Reference for the raw data phase of CP2 (CRISP-DM Data Understanding, "verify data quality"). The rules of every check. Updated 24 Oct 2026.

- **Data checked:** everything in `data/raw/`, as pulled at 2026-10-08 21:40:35 +08.
- **Code:** one file per check in `data/raw/verification_validation/scripts/`, shared code in `data/raw/verification_validation/common.py`, master `data/raw/verification_validation/run_all.py`.
- **Report:** `data/raw/raw_verification_report.md`, written by `run_all.py`. It holds every result: each check's status and every row behind every finding.
- **Findings:** `data/raw/raw_verification_findings.md`, written by hand once the results were final: the notes and hand-checks behind the results, the points carried forward to the interim stage, and the limitations.
- **Other inputs:**
  - trading calendars and their source reviews in `data/raw/verification_validation/calendars/`;
  - second-source files in `data/raw/verification_validation/second_source/`: FRED for the cross-market data (`data/raw/scripts/pull_second_source.py`) and FXTM for gold (`data/raw/scripts/pull_second_broker.py`). `SOURCES.md` says what each file is.

**How to run** (from the repo root, with `.venv` active):

```
python data/raw/verification_validation/run_all.py                    # every check, writes the report
python data/raw/verification_validation/scripts/v2_candle_validity.py # one check, console only
```

---

## Purpose

The raw files are exactly what the broker's MT5 terminal and Yahoo Finance returned, and everything later in the project (cleaning, the SMC features, the model and the backtest) is built on them. A problem in them, such as a missing hour, a wrong clock, a value from the wrong day or a bad price, would not stop any later step from running; it would quietly change the features and the backtest results, and nobody would see why. This step checks the raw data before anything is built on it: whether it is complete and internally consistent (verification) and whether it matches the real world (validation). It changes nothing. Each finding comes with the exact rows behind it, so the cleaning stage can decide what to do with each one, and the dissertation can show that the data was checked before it was used.

## 1. Ground rules

- **Verification** checks the data against itself: is it complete and not broken?
- **Validation** checks the data against something outside it: does it match the real world?
- **Read only.** No check changes a raw file.
- **Fixed rules.** Every rule, and every number in it, is written down before the check runs.
- **Three results:** PASS (nothing wrong), WARN (usable, but cleaning must handle it), FAIL (wrong values: fix by pulling again, or, when the source's own prices are wrong, carry them to cleaning as a finding). A check's result is the worst of its findings.
- **Same input, same output.** Running again on the same files gives the same report.
- **Every check always runs.** A FAIL or a crash in one check does not stop the others.

## 2. Words to know

| Word | Meaning |
|---|---|
| Candle (bar) | One time slot's open, high, low and close price. M15 = 15 minutes, H4 = 4 hours, D1 = one day |
| Range / body | Range = high − low. Body = the distance between open and close |
| Server time | Tickmill's clock: New York time + 7 hours (GMT+2 in US winter, GMT+3 in US summer) |
| Daily break | Gold does not trade from 00:00 to 01:00 server time, so a normal day has 92 M15 candles (01:00–23:45) |
| Tick volume | How many times the price changed inside a candle |
| Spread | The gap between the buy and sell price. 1 point = 0.01 USD |
| Cross-market data | The three daily series DXY, S&P 500 (SPX) and TNX, downloaded from Yahoo Finance |
| Trading calendar | One row per day per market: open, closed or closed early, its hours, and the official source |
| Forward-fill | Repeat the last known value until a new one arrives |
| Window | 1 Jul 2022 to 30 Sep 2026 (1 Jul to 30 Sep 2022 is warm-up) |

## 3. Files checked

| File | Source | Rows |
|---|---|---|
| `raw/mt5/XAUUSD_M15_20220701_20260930.csv` | Tickmill MT5 demo | 100,526 |
| `raw/mt5/XAUUSD_H4_20220701_20260930.csv` | Tickmill MT5 demo | 6,580 |
| `raw/mt5/XAUUSD_symbol_info.json` | Tickmill MT5 demo | 13 fields |
| `raw/yahoo/DXY_D1_20220701_20260930.csv` | Yahoo Finance (DX-Y.NYB) | 1,068 |
| `raw/yahoo/SPX_D1_20220701_20260930.csv` | Yahoo Finance (^GSPC) | 1,066 |
| `raw/yahoo/TNX_D1_20220701_20260930.csv` | Yahoo Finance (^TNX) | 1,066 |

`run_all.py` runs V4b before V4a, because V4a uses the calendars that V4b checks.

Each check below has three parts: its **rules**, what gives a **PASS, WARN or FAIL**, and **why** the check is needed and why its numbers were chosen.

| Result | Meaning | What happens next |
|---|---|---|
| **PASS** | Nothing wrong was found. | Nothing to do. |
| **WARN** | Something unusual was found, but the data is still usable. | Cleaning must handle each listed row (keep, fix or drop). |
| **FAIL** | Wrong values were found. | Pull the data again; if the source's own values are wrong, carry them to cleaning as a finding. |

A check's result is the worst of its findings: one FAIL makes the whole check FAIL.

---

## Part A: Verification

### V0. Clock of each file
**Rules.** Every gold timestamp can be read. Every M15 time is on the 15-minute grid and every H4 time on the 4-hour grid. Every cross-market date is a plain date with no time of day.

**Result.**
- **PASS:** every timestamp is readable and on its grid, and every cross-market date is a plain date.
- **WARN:** not used.
- **FAIL:** any gold timestamp cannot be read or is off its grid, or any cross-market date carries a time of day.

**Why.** Every later check reads the times, so they must be readable and mean what they appear to mean. An M15 time such as 10:07 would show that the file is not what it claims to be. A cross-market date with a time attached could mean it was stored in another time zone and has moved to the wrong day. The grids are not chosen numbers: they follow from the timeframes (15 minutes, 4 hours).

### V1. Integrity
**Rules.** No two rows share a timestamp. Every timestamp is later than the one before. No empty cells.

**Result.**
- **PASS:** no repeats, every row later than the one before, no empty cells.
- **WARN:** an empty cell in a column the model does not use (spread, Adj Close, Volume).
- **FAIL:** a repeated timestamp, a timestamp out of order, or an empty time, price or tick-volume cell.

**Why.** A repeated or out-of-order row breaks every calculation that walks through time: moving averages, swing points and the joining of files. An empty cell in a column the model uses would silently turn into a gap or a zero. An empty cell in a column the model never uses cannot hurt it, so it is only a warning.

### V2. Candle validity
**Rules.** Each candle on its own: low ≤ open ≤ high, low ≤ close ≤ high, every price above 0. Flat candles (high = low) are counted.

**Result.**
- **PASS:** every candle keeps all three rules and none is flat.
- **WARN:** one or more flat candles.
- **FAIL:** any candle breaks a rule, or a price is empty or not a number (so it cannot be checked).

**Why.** By definition the high and low are the extremes of the candle, so an open or close outside them, or a price of 0 or below, can only be a broken record. A flat candle is possible, since the price may not move at all in a quiet moment, but it is unusual enough to be counted and looked at. V2 looks inside one candle only; gaps between candles are V10's job.

### V3. Coverage
**Rules.** First date on or before 1 Jul 2022; last date on or after 30 Sep 2026. Every row after 30 Sep 2026 is listed.

**Result.**
- **PASS:** every file covers the whole window and has nothing after it.
- **WARN:** a file has rows after 30 Sep 2026.
- **FAIL:** a file starts after 1 Jul 2022 or ends before 30 Sep 2026.

**Why.** A file that starts late or ends early would leave part of the study period without data, and the backtest would cover a shorter period than claimed. Rows after the window are harmless if they are cut, so they are only a warning. The two dates are the study window set in the proposal, not a choice made here.

### V4a. Missing candles
**Rules.** Each file is compared with its trading calendar.
- **Gold:** every scheduled candle is present; no candle falls outside the scheduled hours or on a closed day.
- **Cross-market data:** every expected row is present; no row falls on a closed day.

**Result.**
- **PASS:** every scheduled candle and expected row is there, and none is outside the hours or on a closed day.
- **WARN:** a scheduled gold candle is missing; a gold candle falls outside the scheduled hours; or an expected cross-market row is missing.
- **FAIL:** a gold candle or cross-market row falls on a day the calendar says is closed.

**Why.** Missing candles shift every indicator that counts candles, and the model would never know data was absent. A missing candle can be real, a gap in the broker's own history, so it is a warning for cleaning to decide. Data on a closed day cannot be real trading: it means the clock is wrong or the data belongs to another day, so it fails. Comparing with an official calendar, instead of just looking for gaps in time, tells a real holiday apart from data that is missing.

### V5. M15 and H4 agree
**Rules.**
- Each H4 candle is rebuilt from the M15 candles in its 4-hour slot (open = first open, high = highest high, low = lowest low, close = last close, tick volume = sum) and must equal the real H4 candle.
- Every H4 candle has M15 candles behind it, and every slot with M15 candles has an H4 candle.
- The number of M15 candles per slot matches the calendar: 12 in the 00:00 slot because of the daily break, 16 in the others, fewer on early-close days.

**Result.**
- **PASS:** every H4 candle equals its rebuild, every H4 candle and M15 slot has its partner, and every slot has the number of M15 candles the calendar expects.
- **WARN:** an H4 candle after the window has no M15 behind it, or a slot's M15 count differs from the calendar.
- **FAIL:** an H4 candle differs from its rebuild, an H4 candle inside the window has no M15 behind it, or M15 candles have no H4 candle.

**Why.** The strategy reads market structure on H4 and enters on M15, so the two files must describe the same market. If they disagree, one of them is wrong and the two timeframes would contradict each other. The rebuild rule is the standard definition of a candle. The counts 12 and 16 are not chosen: 4 hours is 16 candles of 15 minutes, and the 00:00 slot loses the 4 candles of the daily break.

### V7. Columns you cannot trust
**Rules (gold M15 and H4).**
- **Spread:** a real spread is never 0, so a 0 means it was not recorded.
- **Tick volume:** a candle only exists if the price changed, so a 0 is impossible.
- **Tick volume level:** the quarterly median of tick volume does not change by more than ×2 from one quarter to the next.

**Result.**
- **PASS:** no spread is 0, no tick volume is 0, and the quarterly median never changes by more than ×2.
- **WARN:** any spread is 0, or the quarterly median changes by more than ×2 between two quarters.
- **FAIL:** any tick volume is 0.

**Why.** Spread and tick volume look like ordinary numbers, but they can be filled in wrongly without anything else looking off. The spread would set the trading cost in the backtest, so unrecorded zeros would make trading look free. Tick volume is used by the model, and a 0 contradicts the candle's own existence. A sudden change in its level could mean the broker changed the source of its history, so the same number would mean something different before and after.
- **Why the quarterly median:** the median ignores the few news candles with huge volume, and a quarter (about 6,000 M15 candles) is long enough to smooth out ordinary busy and quiet weeks.
- **Why ×2:** market activity does rise and fall over a year, but a doubling or halving of the typical candle from one quarter to the next is much larger than that, and points to a change in how the volume is counted. A lower limit would flag normal changes in activity; a higher one would miss a change of source. It is a judgment call, listed as a limitation.

### V8. Dates line up between files
**Rules.** A cross-market date and a gold server date with the same date are the same trading day.
- Every gold trading day with no cross-market row is listed.
- Every cross-market date with no gold candles is listed.

Moving each value to the moment it is known on the gold clock is done in cleaning, not here.

**Result.**
- **PASS:** every gold trading day has a cross-market row, and every cross-market date has gold candles.
- **WARN:** any gold day with no cross-market row, or any cross-market date with no gold candles.
- **FAIL:** not used.

**Why.** The cross-market values are joined onto the gold candles by date, so the dates must mean the same trading day in both. A server day runs from 17:00 New York on the day before, so the same date is the same session. Days that do not line up are expected (US holidays when gold still trades), so they are listed for cleaning to fill, not failed.

---

## Part B: Validation

### V4b. Official calendars
**What a calendar is.** One row per day per market, written from official notices before V4a uses it: Tickmill for gold; NYSE, Cboe, SIFMA and ICE for the cross-market data.

**How the sources were checked.** Each cited notice was read once, and its wording for each date recorded in `notice_review_xauusd.csv` or `notice_review_yahoo.csv`. The user also opened the gold notice pages and confirmed them by hand.

**Rules.**
1. One row per day of the window, with the correct weekday.
2. The clock is right: gold's offset is New York + 7, and the cross-market calendars use New York's offset.
3. Each row is consistent: weekends only on Saturday and Sunday; a closed day has no hours; gold's first and last candle and its candle count follow from the opening and closing time.
4. Every cited source is reviewed, covers the date it is cited for, and agrees with the calendar; every holiday has a source.

**Result.**
- **PASS:** every rule holds.
- **WARN:** a cited source was not reviewed; a row cites a source that does not cover its date; or a holiday has no source or no reviewed entry.
- **FAIL:** a calendar row breaks rules 1–3, or a reviewed source contradicts the calendar.

**Why.** V4a judges the data against the calendars, so a wrong calendar would make V4a blame correct data or excuse missing data. Writing the calendars from official notices, and recording what each notice says, makes the reference itself checkable. A source that contradicts the calendar means the calendar is wrong, so it fails. A source that could not be reviewed only leaves the row unconfirmed, so it is a warning. New York + 7 is not chosen: it is the broker's clock, confirmed by V6 and by a live reading of the terminal.

### V6. The broker's clock
**Rules.** Gold reopens after its daily break at 18:00 New York time every day. If server time is New York + 7, every day's first candle is at 01:00. A server on European daylight saving would show 00:00 on the days when US and European clocks are out of step. The first candle must be at 01:00 on every one of those days.

**Result.**
- **PASS:** every trading day's first candle is at 01:00.
- **WARN:** on a day when the US and European clocks agree, the first candle is not at 01:00.
- **FAIL:** on a day when they are out of step, the first candle is not at 01:00.

**Why.** Every time in the project, and every join between gold and the cross-market data, rests on knowing the broker's clock. Many brokers use European daylight saving, which differs from New York + 7 by one hour for a few weeks each year. Those out-of-step days are the only days that can tell the two clocks apart, so a wrong first candle there means the clock is wrong (FAIL). On other days a late first candle could be a late feed or a holiday, so it is a warning. 01:00 is not chosen: 18:00 New York + 7 hours.

### V9. Values make sense
**Rules.**
- Every open, high, low and close sits inside broad bounds that only a unit or scale error could break: gold 1,000–10,000 USD, DXY 70–130, S&P 500 1,000–15,000, TNX 0–10 (percent).
- Every gold price has at most 2 decimals.
- The broker's symbol settings match `layer1/scripts/params.py` (2 decimals, point 0.01).

**Result.**
- **PASS:** every value is inside its bounds, every gold price has at most 2 decimals, and the symbol settings match.
- **WARN:** not used.
- **FAIL:** any value outside its bounds, any gold price with more than 2 decimals, or a symbol setting that differs from `params.py`.

**Why.** A file can pass every other check and still be wrong in every row, for example TNX stored as 42.5 instead of 4.25 (some data vendors quote yield indices ×10), or gold stored in cents. Such errors change every feature built on the value.
- **Why these bounds:** each is set well outside the series' real range in recent decades, so normal markets never touch them, but close enough that a ×10 or ÷10 error falls outside.
  - Gold has stayed above 1,000 USD since 2009, and 10,000 is far above any price reached.
  - DXY has stayed between about 70 and 130 since the 1990s.
  - The S&P 500 has stayed above 1,000 since 2010, and 15,000 is far above any level reached.
  - The 10-year yield has not been above 10% since the 1980s and is not negative in the US.
- **Why 2 decimals:** XAUUSD is quoted to 0.01 USD on Tickmill, so a third decimal means the price is not what the broker quoted.
- **Why `params.py`:** the strategy's point size must be the broker's, or every stop and target in points would be the wrong size.

### V9b. Second source check
**Second sources.** Each downloaded once; the check never fetches.
- **Gold:** FXTM, a second broker. XAUUSD M15 candles from an FXTM MT5 demo account. FXTM's clock follows European daylight saving, so every FXTM time is first moved to Tickmill server time (New York + 7).
- **Cross-market data:** FRED, the Federal Reserve Bank of St. Louis. FRED has no dollar index, so DXY is rebuilt from FRED's six daily exchange rates with ICE's published formula.

**Rules (gold).**
- Every Tickmill M15 candle is matched with the FXTM candle at the same server time. A Tickmill candle with no FXTM candle cannot be checked, so it is listed.
- Open, high, low and close are each compared, and the largest of the four gaps decides. **Agrees:** within 0.1%. **Warning:** up to 0.5%. **Fail:** beyond that.
- Volume is not compared: the two brokers count it differently. H4 is not compared on its own, because V5 shows every H4 candle equals the one rebuilt from M15.

**Rules (cross-market data).**
- Every shared date is compared: the S&P 500 with FRED SP500, TNX with the 10-year Treasury yield (DGS10), and DXY with the rebuilt index.
- **Agrees:** within 0.02% (SPX), 0.05 points (TNX) or 0.75% (DXY). **Warning:** up to 1%, 0.25 points or 2%. **Fail:** beyond that.
- **Stale value:** a close that repeats the previous day's close while the second source moved beyond the "agrees" band, meaning the source copied the old number.

**Result.**
- **PASS:** every gold candle has an FXTM candle and agrees, every cross-market value agrees, and no close is stale.
- **WARN:** a gold candle has no FXTM candle; any gold candle or cross-market value falls in its warning band; or a close is a confirmed stale value.
- **FAIL:** any gold candle or cross-market value is beyond its warning band.

**Why.** Every check before this one compares the data with itself or with calendars. Only a second, independent source can show that the prices themselves are right. Two sources never match exactly, because they differ in timing or in their own feed, so each band allows the normal difference between the two sources and no more. The warning band covers differences that can still be explained; beyond it, one source has the wrong number.
- **Gold, 0.1% and 0.5%:** two brokers' prices differ by their spreads and feeds, normally by cents and rarely by more than a dollar or two; 0.1% is 2 USD at 2,000 and 5 USD at 5,000. A gap of 0.5% (10–25 USD) is more than feed differences can explain.
- **SPX, 0.02% and 1%:** FRED publishes the same official closing value, so only rounding should differ. A 1% gap means a different number entirely.
- **TNX, 0.05 and 0.25 points:** Cboe's TNX and the Treasury's DGS10 are taken at different times of the afternoon, when yields can move a few hundredths of a point. A gap of 0.25 points is more than the yield usually moves in a whole day.
- **DXY, 0.75% and 2%:** FRED's exchange rates are taken at noon New York and DXY closes at 17:00, so up to five hours of currency movement separate them; 0.75% allows a busy afternoon. 2% is more than DXY moves in almost any single day.
- **Stale value:** a repeated close is normal on a quiet day, so a repeat only counts as stale when the second source shows the market moved.

All bands are judgment calls fixed before the comparison ran, and are listed as a limitation.

### V10. Spikes and opening jumps
**Rules.**
- A **spike** is an M15 candle whose range is more than 5 times the average range of the 92 candles before it (one trading day).
- A spike is an **isolated wick**, a possible bad price, when its body is under 25% of its range and its high or low extends beyond both neighbouring candles by more than 50% of its range.
- Each spike is labelled by New York time: at a usual US release time (08:30, 10:00, 14:00), in the first hour after the reopen, or neither. This uses the time of day only, not a news calendar.
- An **opening jump** (open minus the previous close) larger than 5 times the same average is listed, and is a possible bad price when the next candle gives back at least 80% of it.
- A candle identical to the one before is listed, since a stalled feed would show many.
- For the cross-market data, a **big day** is a daily change larger than 5 times the average size of the daily change over the past 20 days. It is a possible bad value when the next day gives back at least 80% of it.

**Result.**
- **PASS:** no isolated wick, no opening jump given back, and no cross-market big day given back.
- **WARN:** any isolated wick, any opening jump given back by 80% or more, or any cross-market big day given back by 80% or more.
- **FAIL:** not used. A spike can be a real move, so V10 only points to candles to look at; V9b decides whether a price is wrong.
- Spikes, opening jumps that are not given back, and repeated candles are listed without changing the result.

**Why.** A single bad price can create a false swing high or low, which the SMC features would then treat as real structure. Big moves are normal around news, so V10 does not fail them; it narrows 100,000 candles down to a short list whose shape looks like a bad price, so they can be checked against a second source.
- **Why 5×:** a candle five times the size of a typical candle is rare but still happens at major news. A lower multiple (for example 3×) would flag thousands of ordinary busy candles; a higher one (for example 10×) could miss a bad price.
- **Why 92 candles:** one full trading day (01:00–23:45 server), so every candle is compared with the Asian, London and New York sessions together, not only with the quiet or the busy hours around it.
- **Why under 25% body and over 50% beyond both neighbours:** together they describe a long, thin wick that sticks out on its own, the usual shape of a bad tick. A real news move usually has a large body, or neighbours that move with it.
- **Why 80% given back:** a real jump usually holds, while a bad price is corrected almost fully on the next candle. 80% leaves room for normal noise in the correction.
- **Why 08:30, 10:00 and 14:00 New York:** the main US releases come out at these times (payrolls, CPI and retail sales at 08:30; ISM and consumer confidence at 10:00; Fed decisions at 14:00), so a spike there has an obvious possible cause.
- **Why 20 days for the cross-market data:** about one trading month, enough days for a stable average, but short enough to follow calm and busy periods.
- **Why repeated candles:** a feed that stops updating repeats the same candle, so many repeats would show a stalled feed.

The thresholds are judgment calls fixed before the check ran, and are listed as a limitation.
