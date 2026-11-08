# Layer 1: Rule Test Report

Written by `layer1/ruletest/run_ruletests.py`. Plan: `layer1/layer1_ruletest_plan.md`. Methodology Section 3.3.7, first check: every expected output was worked out by hand from the rule text before the first run. Candle indices: day 1 is 0 to 13, day-2 candle #n is 13 + n.

**Result: 45 of 45 sequences pass.**

## Summary

| Group | Algorithms | Rules | Sequences | Passed |
|---|---|---|---|---|
| Structure | 3.1, 3.2 | S1 to S8 | 19 | 19 |
| Order blocks | 3.3 | O1 to O5 | 18 | 18 |
| Zones and orders | 3.3 to 3.5 | O6, Section 3.3.5 | 8 | 8 |
| **Total** | | | **45** | **45** |

## All sequences

| ID | Rule | Scenario | Result |
|---|---|---|---|
| RT-S1a | S1 | 14 candles with a range of 10, then one with a true range of 24 | PASS |
| RT-S1b | S1 | Day 1 of 3 candles; a close far above SH on the 4th and the 15th candle; candles 5 to 14 inside the range | PASS |
| RT-S3a | S3 | A high above SH, a close below it | PASS |
| RT-S3b | S3 | c = 0.5 (C = 5): closes of 109, 114.99 and 115 against SH 110 | PASS |
| RT-S4a | S4 | Day 1 with different highs and lows | PASS |
| RT-S4b | S4 | A day-1 candle closes above the rest of day 1; the first close beyond the range is on day 2 | PASS |
| RT-S5a | S5, S6 | Bearish trend, close below a fixed SL | PASS |
| RT-S5b | S5, S6 | Bearish trend, close above SH | PASS |
| RT-S5c | S5, S6 | Bullish trend, close above a fixed SH | PASS |
| RT-S5d | S5, S6 | Bullish trend, close below SL | PASS |
| RT-S7a | S7 | The levels after a bearish break | PASS |
| RT-S7b | S7 | A lower low, an equal low, then candles with no lower low (P = 5) | PASS |
| RT-S7c ★ | S7 | A close below the SL while it is still forming | PASS |
| RT-S7d ★ | S7 | A close above SH while the SL is still forming | PASS |
| RT-S8a | S8 | The levels after a bullish break | PASS |
| RT-S8b | S8 | A higher high, an equal high, then candles with no higher high (P = 5) | PASS |
| RT-S8c ★ | S8 | A close above the SH while it is still forming | PASS |
| RT-S8d ★ | S8 | A close below SL while the SH is still forming | PASS |
| RT-S2 | S2 | Every candle of every sequence above: one SH and one SL; a trend after the first break | PASS |
| RT-O1a | O1 | A bullish CHoCH whose move holds a bearish k with low(k+2) - high(k) > 0 | PASS |
| RT-O1b | O1 | The gap is 4 while G = 5 (g = 0.5) | PASS |
| RT-O1c ★ | O1 | Only the pattern B gap qualifies (g = 0.5) | PASS |
| RT-O1d | O1 | Both patterns qualify | PASS |
| RT-O1e | O1 | B = 0.5 and candle k's body is less than half its range | PASS |
| RT-O1f | O1 | Candle k+1 is also opposing | PASS |
| RT-O1g | O1 | Bearish mirror of RT-O1a | PASS |
| RT-O1h | O1 | Boundary of G: a gap of exactly 5 with g = 0.5; a gap of exactly 0 with g = 0 | PASS |
| RT-O1i | O1 | Pattern B gap of 5 = G, but k+2 does not push away from k (two runs) | PASS |
| RT-O2 | O2 | The zones of RT-O1a and RT-O1g | PASS |
| RT-O3a | O3 | A qualifying candle before the move starts, and one inside it | PASS |
| RT-O3b ★ | O3 | The gap completes on the candle after the break | PASS |
| RT-O3c | O3 | The gap would complete two candles after the break (g = 0.5) | PASS |
| RT-O4a | O4 | Price enters the zone on the confirmation candle; in a second run only k+1 enters it | PASS |
| RT-O4b ★ | O4 | A low exactly equal to high(k) | PASS |
| RT-O4c | O4 | Pattern B: k+2, inside the gap, dips into the zone | PASS |
| RT-O5a | O5 | Two qualifying candidates in the same move | PASS |
| RT-O5b | O5 | A candle already chosen lies before the move of the next break | PASS |
| RT-O6a | O6 mitigation | A later candle touches the zone | PASS |
| RT-O6b | O6 alignment | The same zone with H4 bias BULLISH, BEARISH and UNDEFINED | PASS |
| RT-O6c | O6 order | A bullish and a bearish zone, sl-buffer 250 points, rr-ratio 2 | PASS |
| RT-O6d | O6 expiry | An opposite M15 CHoCH before the zone is touched | PASS |
| RT-O6e | O6 order of checks | A touch and an opposite CHoCH on the same candle | PASS |
| RT-O6f | O6 retirement | E = 3 and no touch for 3 candles after the confirmation candle | PASS |
| RT-O6g | O6 trend flip | The H4 trend turns against a pending order (H4 CHoCH closing at 20:00) | PASS |
| RT-3.3.5 | Section 3.3.5 | An H4 and an M15 candle close at 12:00 and the H4 candle sets the bias | PASS |

## Structure (Algorithms 3.1, 3.2)

### RT-S1a (S1): PASS

14 candles with a range of 10, then one with a true range of 24

| Check | Expected | Actual | Result |
|---|---|---|---|
| ATR, candles 0 to 12 | `[None, None, None, None, None, None, None, None, None, None, None, None, None]` | `[None, None, None, None, None, None, None, None, None, None, None, None, None]` | PASS |
| ATR at the 14th candle (index 13) | `10.0` | `10.0` | PASS |
| ATR at day 2 #1: (13 x 10 + 24) / 14 | `11.0` | `11.0` | PASS |

### RT-S1b (S1): PASS

Day 1 of 3 candles; a close far above SH on the 4th and the 15th candle; candles 5 to 14 inside the range

| Check | Expected | Actual | Result |
|---|---|---|---|
| breaks (the 4th candle is index 3, the 15th index 14) | `[(14, 'FIRST', 'BULLISH', 110, 0, 1)]` | `[(14, 'FIRST', 'BULLISH', 110, 0, 1)]` | PASS |

### RT-S3a (S3): PASS

A high above SH, a close below it

| Check | Expected | Actual | Result |
|---|---|---|---|
| breaks | `[]` | `[]` | PASS |

### RT-S3b (S3): PASS

c = 0.5 (C = 5): closes of 109, 114.99 and 115 against SH 110

| Check | Expected | Actual | Result |
|---|---|---|---|
| ATR at index 13 to day 2 #2 | `[10.0, 10.0, 10.0]` | `[10.0, 10.0, 10.0]` | PASS |
| breaks (C = 0.5 x 10 = 5) | `[(16, 'FIRST', 'BULLISH', 110, 0, 1)]` | `[(16, 'FIRST', 'BULLISH', 110, 0, 1)]` | PASS |

### RT-S4a (S4): PASS

Day 1 with different highs and lows

| Check | Expected | Actual | Result |
|---|---|---|---|
| SH after day 1 | `(112, 1, 'FIXED')` | `(112, 1, 'FIXED')` | PASS |
| SL after day 1 | `(98, 2, 'FIXED')` | `(98, 2, 'FIXED')` | PASS |
| trend after day 1 | `NONE` | `NONE` | PASS |

### RT-S4b (S4): PASS

A day-1 candle closes above the rest of day 1; the first close beyond the range is on day 2

| Check | Expected | Actual | Result |
|---|---|---|---|
| breaks (none on day 1; the day-2 break is FIRST) | `[(14, 'FIRST', 'BULLISH', 115, 5, 6)]` | `[(14, 'FIRST', 'BULLISH', 115, 5, 6)]` | PASS |
| order blocks from a First break | `0` | `0` | PASS |

### RT-S5a (S5, S6): PASS

Bearish trend, close below a fixed SL

| Check | Expected | Actual | Result |
|---|---|---|---|
| last break | `(20, 'BOS', 'BEARISH', 95, 14, 17)` | `(20, 'BOS', 'BEARISH', 95, 14, 17)` | PASS |
| trend | `BEARISH` | `BEARISH` | PASS |

### RT-S5b (S5, S6): PASS

Bearish trend, close above SH

| Check | Expected | Actual | Result |
|---|---|---|---|
| last break | `(20, 'CHoCH', 'BULLISH', 110, 1, 14)` | `(20, 'CHoCH', 'BULLISH', 110, 1, 14)` | PASS |
| trend | `BULLISH` | `BULLISH` | PASS |

### RT-S5c (S5, S6): PASS

Bullish trend, close above a fixed SH

| Check | Expected | Actual | Result |
|---|---|---|---|
| last break | `(20, 'BOS', 'BULLISH', 116, 14, 17)` | `(20, 'BOS', 'BULLISH', 116, 14, 17)` | PASS |
| trend | `BULLISH` | `BULLISH` | PASS |

### RT-S5d (S5, S6): PASS

Bullish trend, close below SL

| Check | Expected | Actual | Result |
|---|---|---|---|
| last break | `(20, 'CHoCH', 'BEARISH', 100, 1, 14)` | `(20, 'CHoCH', 'BEARISH', 100, 1, 14)` | PASS |
| trend | `BEARISH` | `BEARISH` | PASS |

### RT-S7a (S7): PASS

The levels after a bearish break

| Check | Expected | Actual | Result |
|---|---|---|---|
| new SH: highest high from #2 to #7 | `(101, 17, 'FIXED')` | `(101, 17, 'FIXED')` | PASS |
| new SL: the break candle's low | `(90, 20, 'FORMING')` | `(90, 20, 'FORMING')` | PASS |

### RT-S7b (S7): PASS

A lower low, an equal low, then candles with no lower low (P = 5)

| Check | Expected | Actual | Result |
|---|---|---|---|
| SL after the lower low (#8) | `(88, 21, 'FORMING')` | `(88, 21, 'FORMING')` | PASS |
| SL after the 4th candle after #8 (#12) | `(88, 21, 'FORMING')` | `(88, 21, 'FORMING')` | PASS |
| SL after the 5th candle after #8 (#13) | `(88, 21, 'FIXED')` | `(88, 21, 'FIXED')` | PASS |
| breaks after the First | `1` | `1` | PASS |

### RT-S7c ★ (S7): PASS

A close below the SL while it is still forming

| Check | Expected | Actual | Result |
|---|---|---|---|
| breaks (First and the BOS at #7 only) | `2` | `2` | PASS |
| SL | `(85, 21, 'FORMING')` | `(85, 21, 'FORMING')` | PASS |

### RT-S7d ★ (S7): PASS

A close above SH while the SL is still forming

| Check | Expected | Actual | Result |
|---|---|---|---|
| SL status before #8 | `FORMING` | `FORMING` | PASS |
| last break | `(21, 'CHoCH', 'BULLISH', 101, 17, 20)` | `(21, 'CHoCH', 'BULLISH', 101, 17, 20)` | PASS |

### RT-S8a (S8): PASS

The levels after a bullish break

| Check | Expected | Actual | Result |
|---|---|---|---|
| new SL: lowest low from #2 to #7 | `(109, 17, 'FIXED')` | `(109, 17, 'FIXED')` | PASS |
| new SH: the break candle's high | `(122, 20, 'FORMING')` | `(122, 20, 'FORMING')` | PASS |

### RT-S8b (S8): PASS

A higher high, an equal high, then candles with no higher high (P = 5)

| Check | Expected | Actual | Result |
|---|---|---|---|
| SH after the higher high (#8) | `(125, 21, 'FORMING')` | `(125, 21, 'FORMING')` | PASS |
| SH after the 4th candle after #8 (#12) | `(125, 21, 'FORMING')` | `(125, 21, 'FORMING')` | PASS |
| SH after the 5th candle after #8 (#13) | `(125, 21, 'FIXED')` | `(125, 21, 'FIXED')` | PASS |
| breaks after the First | `1` | `1` | PASS |

### RT-S8c ★ (S8): PASS

A close above the SH while it is still forming

| Check | Expected | Actual | Result |
|---|---|---|---|
| breaks (First and the BOS at #7 only) | `2` | `2` | PASS |
| SH | `(128, 21, 'FORMING')` | `(128, 21, 'FORMING')` | PASS |

### RT-S8d ★ (S8): PASS

A close below SL while the SH is still forming

| Check | Expected | Actual | Result |
|---|---|---|---|
| SH status before #8 | `FORMING` | `FORMING` | PASS |
| last break | `(21, 'CHoCH', 'BEARISH', 109, 17, 20)` | `(21, 'CHoCH', 'BEARISH', 109, 17, 20)` | PASS |

### RT-S2 (S2): PASS

Every candle of every sequence above: one SH and one SL; a trend after the first break

| Check | Expected | Actual | Result |
|---|---|---|---|
| candles checked (487, every candle of RT-S1a to RT-S8d) | `True` | `True` | PASS |
| violations | `[]` | `[]` | PASS |

## Order blocks (Algorithm 3.3)

### RT-O1a (O1): PASS

A bullish CHoCH whose move holds a bearish k with low(k+2) - high(k) > 0

| Check | Expected | Actual | Result |
|---|---|---|---|
| order blocks | `[(16, 'A', 2.0, 19, 19)]` | `[(16, 'A', 2, 19, 19)]` | PASS |

### RT-O1b (O1): PASS

The gap is 4 while G = 5 (g = 0.5)

| Check | Expected | Actual | Result |
|---|---|---|---|
| order blocks (gap A = 101 - 97 = 4 < G = 5; gap B = 102 - 106.5 < 0) | `[]` | `[]` | PASS |

### RT-O1c ★ (O1): PASS

Only the pattern B gap qualifies (g = 0.5)

| Check | Expected | Actual | Result |
|---|---|---|---|
| order blocks (gap A = 98.5 - 97 = 1.5 < 5; gap B = 104 - 99 = 5) | `[(15, 'B', 5.0, 18, 18)]` | `[(15, 'B', 5, 18, 18)]` | PASS |

### RT-O1d (O1): PASS

Both patterns qualify

| Check | Expected | Actual | Result |
|---|---|---|---|
| order blocks (gap A = 2 and gap B = 102 - 99 = 3 both qualify) | `[(16, 'A', 2.0, 19, 19)]` | `[(16, 'A', 2, 19, 19)]` | PASS |

### RT-O1e (O1): PASS

B = 0.5 and candle k's body is less than half its range

| Check | Expected | Actual | Result |
|---|---|---|---|
| order blocks (k = #3: body 0.5 < 0.5 x range 4) | `[]` | `[]` | PASS |

### RT-O1f (O1): PASS

Candle k+1 is also opposing

| Check | Expected | Actual | Result |
|---|---|---|---|
| order blocks (#3 is followed by an opposing #4; #4 is the last opposing candle, gap A = 102 - 95 = 7) | `[(17, 'A', 7.0, 19, 19)]` | `[(17, 'A', 7, 19, 19)]` | PASS |

### RT-O1g (O1): PASS

Bearish mirror of RT-O1a

| Check | Expected | Actual | Result |
|---|---|---|---|
| order blocks (gap A = low(#3) 116 - high(#5) 114 = 2) | `[(16, 'A', 2.0, 19, 19)]` | `[(16, 'A', 2, 19, 19)]` | PASS |
| direction | `['BEARISH']` | `['BEARISH']` | PASS |

### RT-O1h (O1): PASS

Boundary of G: a gap of exactly 5 with g = 0.5; a gap of exactly 0 with g = 0

| Check | Expected | Actual | Result |
|---|---|---|---|
| g = 0.5, gap A = 102 - 97 = 5 = G | `[(15, 'A', 5.0, 17, 17)]` | `[(15, 'A', 5, 17, 17)]` | PASS |
| g = 0, gap A = 97 - 97 = 0 | `[]` | `[]` | PASS |

Note: A gap of exactly 0 means low(k+2) = high(k), which O4 also counts as a touch, so the second run confirms the outcome but cannot tell the two rules apart. With g = 0, any untouched candidate has a pattern A gap above 0, so the 'above zero' condition never decides on its own.

### RT-O1i (O1): PASS

Pattern B gap of 5 = G, but k+2 does not push away from k (two runs)

| Check | Expected | Actual | Result |
|---|---|---|---|
| k+2 closes 96.5, not above high(k) 97 | `[]` | `[]` | PASS |
| k+2's low 88.5 is below low(k+1) 89 | `[]` | `[]` | PASS |

### RT-O2 (O2): PASS

The zones of RT-O1a and RT-O1g

| Check | Expected | Actual | Result |
|---|---|---|---|
| bullish zone (top, bottom) = (high(k), low(k)) | `[(94, 90)]` | `[(94, 90)]` | PASS |
| bearish zone (top, bottom) = (high(k), low(k)) | `[(120, 116)]` | `[(120, 116)]` | PASS |

### RT-O3a (O3): PASS

A qualifying candle before the move starts, and one inside it

| Check | Expected | Actual | Result |
|---|---|---|---|
| order blocks (#2 would qualify but lies before the move, which starts at the SL candle #3; #5 lies inside it: gap A = 105 - 104 = 1) | `[(18, 'A', 1.0, 20, 20)]` | `[(18, 'A', 1, 20, 20)]` | PASS |

### RT-O3b ★ (O3): PASS

The gap completes on the candle after the break

| Check | Expected | Actual | Result |
|---|---|---|---|
| order blocks (break at #3, gap A = 100 - 97 = 3 completes at #4) | `[(15, 'A', 3.0, 16, 17)]` | `[(15, 'A', 3, 16, 17)]` | PASS |

### RT-O3c (O3): PASS

The gap would complete two candles after the break (g = 0.5)

| Check | Expected | Actual | Result |
|---|---|---|---|
| order blocks (break at #3; gap A = 3 < 5 at #4; gap B = 117 - 112 = 5 would complete at #5, two candles after the break) | `[]` | `[]` | PASS |

### RT-O4a (O4): PASS

Price enters the zone on the confirmation candle; in a second run only k+1 enters it

| Check | Expected | Actual | Result |
|---|---|---|---|
| #6 (the confirmation candle) dips to 93.5, inside the zone (top 94) | `[]` | `[]` | PASS |
| only k+1 (#4) dips to 90.5 | `[(16, 'A', 2.0, 19, 19)]` | `[(16, 'A', 2, 19, 19)]` | PASS |

### RT-O4b ★ (O4): PASS

A low exactly equal to high(k)

| Check | Expected | Actual | Result |
|---|---|---|---|
| #6's low equals high(k) = 94 | `[]` | `[]` | PASS |

### RT-O4c (O4): PASS

Pattern B: k+2, inside the gap, dips into the zone

| Check | Expected | Actual | Result |
|---|---|---|---|
| k+2 dips to 96, inside the zone (top 97), and pushes; checked from k+3 (low 104) | `[(15, 'B', 5.0, 18, 18)]` | `[(15, 'B', 5, 18, 18)]` | PASS |

### RT-O5a (O5): PASS

Two qualifying candidates in the same move

| Check | Expected | Actual | Result |
|---|---|---|---|
| order blocks (#2 and #5 both qualify) | `[(15, 'A', 1.0, 20, 20)]` | `[(15, 'A', 1, 20, 20)]` | PASS |

### RT-O5b (O5): PASS

A candle already chosen lies before the move of the next break

| Check | Expected | Actual | Result |
|---|---|---|---|
| break at #12 (move start: the lowest low from #7 to #12, 108.5 at #7) | `[(25, 'BOS', 'BULLISH', 20)]` | `[(25, 'BOS', 'BULLISH', 20)]` | PASS |
| order blocks (#3 is chosen at #6 only; the move of #12 starts after it) | `[(16, 'A', 2.0, 19, 19)]` | `[(16, 'A', 2, 19, 19)]` | PASS |

## Zones and orders (Algorithms 3.3 to 3.5)

### RT-O6a (O6 mitigation): PASS

A later candle touches the zone

| Check | Expected | Actual | Result |
|---|---|---|---|
| zone (k, status, end) | `[(16, 'MITIGATED', 21)]` | `[(16, 'MITIGATED', 21)]` | PASS |
| order (k, status, fill candle) | `[(16, 'FILLED', 21)]` | `[(16, 'FILLED', 21)]` | PASS |

### RT-O6b (O6 alignment): PASS

The same zone with H4 bias BULLISH, BEARISH and UNDEFINED

| Check | Expected | Actual | Result |
|---|---|---|---|
| H4 bias BULLISH: (aligned, orders) | `(True, 1)` | `(True, 1)` | PASS |
| H4 bias BEARISH: (aligned, orders) | `(False, 0)` | `(False, 0)` | PASS |
| H4 bias UNDEFINED: (aligned, orders) | `(False, 0)` | `(False, 0)` | PASS |

### RT-O6c (O6 order): PASS

A bullish and a bearish zone, sl-buffer 250 points, rr-ratio 2

| Check | Expected | Actual | Result |
|---|---|---|---|
| bullish (entry, stop-loss, take-profit): 94, 90 - 2.50, 94 + 2 x 6.50 | `[(94, 87.5, 107)]` | `[(94, 87.5, 107.0)]` | PASS |
| bearish: 116, 120 + 2.50, 116 - 2 x 6.50 | `[(116, 122.5, 103)]` | `[(116, 122.5, 103.0)]` | PASS |

### RT-O6d (O6 expiry): PASS

An opposite M15 CHoCH before the zone is touched

| Check | Expected | Actual | Result |
|---|---|---|---|
| break at #13 | `[(26, 'CHoCH', 'BEARISH')]` | `[(26, 'CHoCH', 'BEARISH')]` | PASS |
| zone k = #3 (status, end) | `('EXPIRED', 26)` | `('EXPIRED', 26)` | PASS |
| order (k, status, end) | `[(16, 'CANCELLED', 26)]` | `[(16, 'CANCELLED', 26)]` | PASS |

### RT-O6e (O6 order of checks): PASS

A touch and an opposite CHoCH on the same candle

| Check | Expected | Actual | Result |
|---|---|---|---|
| break at #7 | `[(20, 'CHoCH', 'BEARISH')]` | `[(20, 'CHoCH', 'BEARISH')]` | PASS |
| zone k = #3 (status, end) | `('MITIGATED', 20)` | `('MITIGATED', 20)` | PASS |
| order (k, status, end) | `[(16, 'FILLED', 20)]` | `[(16, 'FILLED', 20)]` | PASS |

### RT-O6f (O6 retirement): PASS

E = 3 and no touch for 3 candles after the confirmation candle

| Check | Expected | Actual | Result |
|---|---|---|---|
| zone (k, status, end): #9 is 3 candles after #6 | `[(16, 'RETIRED', 22)]` | `[(16, 'RETIRED', 22)]` | PASS |
| order (k, status, end) | `[(16, 'EXPIRED-UNFILLED', 22)]` | `[(16, 'EXPIRED-UNFILLED', 22)]` | PASS |

### RT-O6g (O6 trend flip): PASS

The H4 trend turns against a pending order (H4 CHoCH closing at 20:00)

| Check | Expected | Actual | Result |
|---|---|---|---|
| zone confirmed at 13:15, aligned with the H4 bias | `[('2024-01-03 13:15:00', True)]` | `[('2024-01-03 13:15:00', True)]` | PASS |
| H4 bias seen at 19:30 and 19:45 | `['BULLISH', 'BEARISH']` | `['BULLISH', 'BEARISH']` | PASS |
| order (status, end) | `[('CANCELLED', '2024-01-03 19:45:00')]` | `[('CANCELLED', '2024-01-03 19:45:00')]` | PASS |

### RT-3.3.5 (Section 3.3.5): PASS

An H4 and an M15 candle close at 12:00 and the H4 candle sets the bias

| Check | Expected | Actual | Result |
|---|---|---|---|
| H4 break | `[('2024-01-03 08:00:00', 'FIRST', 'BULLISH')]` | `[('2024-01-03 08:00:00', 'FIRST', 'BULLISH')]` | PASS |
| H4 bias seen by the M15 candles 11:30 (closes 11:45) and 11:45 (closes 12:00, with the H4 candle) | `['UNDEFINED', 'BULLISH']` | `['UNDEFINED', 'BULLISH']` | PASS |
