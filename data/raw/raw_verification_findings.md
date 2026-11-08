# Raw Data Checks: Findings

What the results of the raw data checks mean, written once the results were final. For the pull of 2026-10-08 21:40:35 +08; a new pull means reading this again.

- **Rules:** `data/raw/raw_data_verification_steps.md`.
- **Results:** `data/raw/raw_verification_report.md`, every check's status and every row behind every finding.
- **This file:** what the rows cannot say on their own: the explanations and hand-checks behind the findings, the points carried forward to the interim stage, and the limitations to write up.

---

## 1. Notes on the results

- **V2.** The 2 flat M15 candles (24 Dec 2024 21:00 and 21:15) come after the published close that day (see V4a). The 7 flat TNX days are bond-market holidays (Columbus Day and Veterans Day), when the bond market was shut and Yahoo printed one value.
- **V4a.** The 7 candles after the published close carry 2–14 ticks (a normal candle has about 1,750): quotes sent after trading stopped, not trades. The 31 missing DXY rows are all US holidays on which ICE traded the US Dollar Index. ICE's notices state that these days have no settlement auction and that the settlement likely equals the prior day's, which is the most likely reason Yahoo printed no row; no source confirms it. On one other such holiday, 26 May 2025, Yahoo printed a row. TNX follows Cboe's calendar: on the 7 bond-market holidays when Cboe was open the file has a row (the flat days in V2), and on the 3 days Cboe was closed (Good Friday 2023 and 2026, 9 Jan 2025) it has none.
- **V4b.** The 16 DXY rows found without a proper source on 20 Oct 2026 were corrected on 22 Oct and confirmed against their ICE notices. Four of them are early closes, not normal days: 25 Nov 2022, 29 Nov 2024 and 28 Nov 2025 at 1:15 pm, and 24 Dec 2024 at 1:45 pm New York. The broker's clock was read live on 20 Oct 2026: server time = UTC+3 (New York + 7). Four DXY days were then checked by hand on 29 Oct 2026, so no source warning is left: 31 Dec 2024 is not listed in ICE's 2024 holiday calendar (regular hours); ICE's notice for 9 Jan 2025 ends trading early only in index, SOFR and mortgage futures, not the US Dollar Index (regular hours); 3 Jul 2026 is listed as open in ICE's 2026 holiday calendar, and its hours notice now returns 404, so its regular hours were checked on TradingView (ICEUS:DX1!); 2 Jul 2026 is a regular day, not the 1:30 pm CT early close a DTN vendor page gave, because TradingView shows trading until 18:00 New York. No V4b warning is left.
- **V5.** The H4 candle whose slot lacks the 9 Sep 2026 02:00 M15 candle still equals its rebuild, tick volume included, so the gap is in the broker's own history, not in the download.
- **V7.** Spread zeros are heavy from 2022 to mid-2024; the last 0 is on 2 Apr 2026. Tick volume's quarterly median rises about 4× over the window (from 882 in 2023 Q3 to 3,799 in 2026 Q1), but never more than ×2 between quarters (the largest is ×1.88).
- **V8.** Every gold day with no cross-market row is a US holiday, never 2 days in a row.
- **V9b, gold.**
  - FXTM's clock after the move to server time: 1,080 of its 1,097 reopens land at 01:00; the other 17 are FXTM opening late (16 Mondays at 01:15, and 28 Nov 2025 at 11:00).
  - The 2,241 Tickmill candles with no FXTM candle are FXTM's hours: 2,192 at 23:00–23:45 server on 548 days, Jul 2022 to Oct 2024 (FXTM closed an hour earlier then); 16 Monday 01:00 candles (FXTM's week opens at 01:15); the 7 after-close candles from V4a (FXTM has nothing there either, which supports V4a); 25 on shorter FXTM days (around Thanksgiving, Christmas and New Year 2022, and 28 Nov 2025) and 1 single FXTM gap (7 Dec 2023 22:45).
  - Of the 447 candles outside "agrees", 344 are the 01:00 reopen candle: Tickmill's first price after the daily break sits away from FXTM's while the rest of the candle agrees. 18 of the 22 fails are reopen candles; the other 4 are two fast-market moments where Tickmill's low is far below FXTM's: 29 Jan 2026 17:15 (−131.08 USD, the largest gap) and 17:30, and 2 Feb 2026 03:00 (−101.33 USD) and 03:15. The other 103 candles outside "agrees" (those 4 fails and 99 in the warning band) are not at 01:00; 8 of them fall in the rest of the first hour after the reopen (01:15–01:45).
  - The FAIL is kept as a finding: the broker's own prices cannot be fixed by pulling again, so cleaning decides.
- **V9b, cross-market data.** The TNX gap on 9 Apr 2025 (+0.06) is the day of the US tariff pause, when the two sources are taken at different times. Four of DXY's five gaps are afternoon Fed events after FRED's noon rates were taken: 27 Jul 2022, 30 Nov 2022, 13 Dec 2023 and 18 Dec 2024. The fifth is a confirmed stale value: DXY 5 Mar 2025, where Yahoo's close (105.74) repeats 4 March's while FRED gives about 104.50.
- **V10, hand-check (21–22 Oct 2026).** The 4 wicks at no usual time (2022-07-12 04:30, 2023-07-18 14:15, 2023-10-25 18:00, 2026-07-10 17:30 server) and the 2023-10-23 jump were compared with Dukascopy's XAUUSD M15 at the same moment (server time − 3 hours = UTC on those dates). Dukascopy shows the same candles.
- **V10, second-broker comparison (V9b, 23 Oct 2026).** Every V10 gold finding was also compared with FXTM at the same moment.
  - The 4 wicks at no usual time agree within 0.01%: real moves.
  - The 2023-10-23 jump does not: Tickmill opens 10.37 USD below FXTM (0.53%) while the rest of the candle agrees, so it is a bad Tickmill opening price, as V10's "given back" rule suggested.
  - Of all 21 isolated wicks, 14 agree with FXTM (real moves); 7 appear only at Tickmill: all 5 in the first hour after the reopen (2023-05-04 01:00, 2023-11-13 01:30, 2023-11-27 01:00, 2024-11-25 01:00, 2024-12-27 01:00) and 2 at a release time (2022-11-23 15:30 and 2023-01-12 15:30, where Tickmill's low is 7.38 and 3.19 USD below FXTM's).
- **V10, cross-market big days.** The events behind them were confirmed at primary sources (Federal Reserve statements, BLS releases) or in news reports, for example the S&P 500 on 5 Jun 2026: May payrolls of +172K against a forecast of 85K. ForexFactory blocks automated reads, so it was checked by hand.

## 2. Points carried forward to the interim stage

The results summarised as the points carried forward to the interim stage (`data/interim/`). `data/interim/interim_plan.md` shows which interim process handles each point, and which points need no cleaning.

1. There are 2 flat candles in M15 and 7 flat candles in TNX (V2).
2. There is 1 extra bar in H4 after 2026-09-30, with no M15 candles behind it (V3, V5).
3. In M15, 1 candle is missing (9 Sep 2026 02:00) and 7 fall outside trading hours (V4a). Because of this, 6 H4 candles are built from more or fewer M15 candles than usual, but all 6 still match the M15 data (V5).
4. There are 31 missing DXY rows. All of them are US holidays on which ICE traded the US Dollar Index but Yahoo printed no row (V4a).
5. The spread is 0 on 27.5% of M15 candles and 43.1% of H4 candles, so the spread column is not usable (V7).
6. Tick volume is never 0, and its quarterly median never changes by more than ×2 between quarters, but it rises about 4× over the window (V7).
7. There are 29 gold trading days with no DXY row and 31 with no SPX or TNX row. All of them are US holidays, and none are two days in a row (V8).
8. The cross-market data has no time of day: each row is a New York trading date, while the gold data runs on the broker's server time (New York + 7, confirmed by V6). Each cross-market value is therefore known only from its market's close: 16:00 New York for SPX, 15:00 for TNX and 17:00 for DXY, and earlier on early-close days (V0, V6, V8).
9. There are 2,241 M15 candles with no FXTM candle at the same time, mostly because of FXTM's shorter trading hours (V9b).
10. There are 447 M15 candles that differ from FXTM by more than 0.1%: 425 differ by up to 0.5% and 22 by more. Of the 447, 344 are the 01:00 candle after the daily break (V9b).
11. TNX differs from FRED on 1 date and DXY on 5 dates, and the DXY close of 5 Mar 2025 is a confirmed stale value (V9b).
12. There are 21 M15 spikes with the shape of an isolated wick, 7 of which appear only at Tickmill. There is 1 opening jump (2023-10-23 01:00) that was given back by 84% on the next candle (V10).

### Overlapping information

Some rows sit behind more than one point. Each such row is stated once in its own point and listed here under every point it also touches. Points 2, 5, 6, 8 and 11 share no rows with any other point.

| Points | Shared information |
|---|---|
| 1 ↔ 3 | The 2 flat M15 candles are 2 of the 7 bars outside the scheduled hours |
| 3 ↔ 9 | The 7 bars outside the scheduled hours have no FXTM candle |
| 4 ↔ 7 | 29 of the 31 missing DXY rows are the 29 gold days with no DXY row |
| 10 ↔ 12 | The 7 Tickmill-only wicks and the opening jump are among the 447 |

- **Point 1.** *Overlapping information (from point 3):* the 2 flat M15 candles (24 Dec 2024 21:00 and 21:15) are 2 of the 7 bars outside the scheduled hours, in the 24 Dec 2024 20:00 H4 slot.
- **Point 3.**
  - *Overlapping information (from point 1):* 2 of the 7 bars outside the scheduled hours are the flat M15 candles.
  - *Overlapping information (from point 9):* the 7 bars outside the scheduled hours have no FXTM candle, so they are 7 of the 2,241.
- **Point 4.** *Overlapping information (from point 7):* 29 of the 31 missing DXY rows are the 29 gold days with no DXY row. The other 2 are Good Fridays (7 Apr 2023, 3 Apr 2026), when gold was closed.
- **Point 7.** *Overlapping information (from point 4):* the 29 gold days with no DXY row are 29 of the 31 missing DXY rows.
- **Point 9.** *Overlapping information (from point 3):* the 7 bars outside the scheduled hours are among the 2,241.
- **Point 10.** *Overlapping information (from point 12):* the 7 Tickmill-only wicks and the 2023-10-23 jump are all among the 447.
  - The jump and 4 wicks (2023-05-04, 2023-11-27, 2024-11-25 and 2024-12-27, all at 01:00) are among the 344.
  - The other 3 wicks (2023-11-13 01:30, 2022-11-23 15:30 and 2023-01-12 15:30) are among the other 103.
  - The jump, 2023-05-04 01:00 and 2024-11-25 01:00 are among the 22 beyond 0.5%.
- **Point 12.** *Overlapping information (from point 10):* the 7 Tickmill-only wicks and the jump are among the 447 candles that differ from FXTM.

## 3. Limitations to write up

- **Gold's second source is another broker (FXTM), not an official benchmark.** Two brokers can share the same error, and FXTM's shorter hours left 2,241 Tickmill candles uncompared (mostly 23:00–23:45 before Oct 2024).
- **Gold's normal hours (01:02–23:57)** come from Tickmill's current commodities page, which states no time zone and has no archived 2022–2026 version.
- **Some sources are current web pages with no date** (the NYSE and Cboe hours pages, SIFMA, the ICE product page), and two ICE notices now return 404 (2025 Thanksgiving, read from a search-engine copy; 2026 Independence Day, whose regular hours were checked on TradingView instead).
- **The thresholds** (5×, 25%, 50%, 80%, the V9b bands, ×2) were fixed before each check ran but are judgment calls; how sensitive the results are to them was not tested.
- **Tick volume and spread both change in mid-2024**, when the spread starts being recorded and tick volume steps up. This may reflect a change in the broker's history source.
