# Layer 1: Rule Test Plan

CP2, methodology Section 3.3.7, first check. Updated 1 Nov 2026.

- **Goal:** show that the code does exactly what rules S1 to S8 and O1 to O6 say, before c and g are calibrated. Calibration is only meaningful once the code follows the rules.
- **Method:** short candle sequences built by hand, each with its correct output worked out from the rule text **before** the code is run. The code passes only when every sequence gives its expected output.
- **Coverage:** at least one sequence per rule, S1 to S8 and O1 to O6, plus the edge cases named in Section 3.3.7 (marked ★ below), and the H4-before-M15 order of Section 3.3.5.
- **Output:** `layer1/ruletest/ruletest_report.md`, listing every sequence with its rule, expected output, actual output and PASS or FAIL.

## How a sequence is built

Every sequence uses the same simple setup, so each expected output can be worked out by hand:

- **Day 1 (the first trading day, S4):** 14 identical M15 candles, open 105, high 110, low 100, close 105. This sets SH = 110 and SL = 100, and gives 14 true ranges of 10, so ATR = 10 from the last day-1 candle onwards (S1).
- **Day 2 onwards:** the candles of the scenario. Where c or g is above 0 (RT-S3b, RT-O1b, RT-O1h), each candle has a range of exactly 10 **that includes the previous close**, so its true range is 10 and ATR stays at 10: with c = 0.5, C = 5; with g = 0.5, G = 5. (A range of 10 that does not include the previous close can have a larger true range: after a close of 105, a candle from 106 to 116 has a true range of 116 − 105 = 11.) With c = 0 and g = 0, ATR plays no part.
- **The H4 bias is set directly in RT-O6a to RT-O6f.** No order is built while the bias is UNDEFINED, and a real H4 First break needs about 4 days of H4 candles (a day-1 range, then ATR from the 14th candle). So these sequences run the M15 algorithms with a fixed bias (BULLISH or BEARISH) instead of H4 candles. Only RT-O6g and RT-3.3.5 run real H4 candles through `run()`, because they test the H4 timing itself.
- **Order block sequences start with a First break.** A First break never makes an order block (S4), so every RT-O sequence has one earlier break before the BOS or CHoCH being tested.
- **Parameters are set in each sequence** (c, P, g, B, E), not read from `params.py`, so the tests do not change when calibration fixes c and g. Unless a sequence says otherwise: c = 0, P = 5, g = 0, B = 0, E = 276.

**Worked example, RT-S3b (c = 0.5, so a break needs close ≥ 110 + 5 = 115):**

| Candle | Open | High | Low | Close | Expected |
|---|---|---|---|---|---|
| Day 1, ×14 | 105 | 110 | 100 | 105 | SH = 110, SL = 100, no trend |
| Day 2, #1 | 105 | 112 | 102 | 109 | No break: the high passes 110, but the close does not reach 115 |
| Day 2, #2 | 109 | 114.99 | 104.99 | 114.99 | No break: 0.01 short of 115 |
| Day 2, #3 | 106 | 116 | 106 | 115 | **Bullish break, type FIRST**: the close is exactly 115 |

## The sequences

Each sequence's expected output is written down in the code before the first run.

### Structure (Algorithms 3.1 and 3.2)

| ID | Rule | Scenario | Expected |
|---|---|---|---|
| RT-S1a | S1 | 14 candles with a range of 10, then one with a true range of 24 | ATR = 10 at the 14th candle, then (13 × 10 + 24) ÷ 14 = 11 |
| RT-S1b | S1 | A day 1 of only 3 candles, then a close far above SH on the 4th candle, and again on the 15th; candles 5 to 14 stay inside the day-1 range | No break on the 4th (no ATR yet), a FIRST break on the 15th |
| RT-S2 | S2 | Run over every structure sequence below | After every candle there is exactly one SH and one SL; after the first break the trend is always BULLISH or BEARISH |
| RT-S3a | S3 | A candle whose high passes SH but whose close stays below it | No break (a wick is not a break) |
| RT-S3b | S3 | The worked example above (c = 0.5) | No break at 114.99, a break at exactly 115 |
| RT-S4a | S4 | Day 1 with different highs and lows | SH = the highest high and SL = the lowest low of day 1, both FIXED, trend NONE |
| RT-S4b | S4 | A day-1 candle closes above the rest of day 1; the first close beyond the range is on day 2 | No break on day 1; the day-2 break is labelled FIRST, not BOS or CHoCH, and makes no order block |
| RT-S5a | S5, S6 | Bearish trend, close below a fixed SL | Bearish BOS, trend stays bearish; move start = the new SH (O3, S7): the highest high from the candle after the broken SL's candle up to the break candle |
| RT-S5b | S5, S6 | Bearish trend, close above SH | Bullish CHoCH, trend becomes bullish; move start = the new SL (O3, S8): the lowest low from the candle after the broken SH's candle up to the break candle |
| RT-S5c | S5, S6 | Bullish trend, close above a fixed SH | Bullish BOS, trend stays bullish; move start = the new SL (O3, S8) |
| RT-S5d | S5, S6 | Bullish trend, close below SL | Bearish CHoCH, trend becomes bearish; move start = the new SH (O3, S7) |
| RT-S7a | S7 | A bearish break | New SH = the highest high from the candle after the broken SL's candle up to the break candle, FIXED at once; new SL = the break candle's low, FORMING |
| RT-S7b | S7 | After a bearish break: a strictly lower low, then an equal low, then candles with no lower low (P = 5) | The SL moves to the lower low and its count restarts; the equal low does not move it but counts as one of the P candles; the SL is FIXED at the close of the 5th candle after the lower-low candle |
| RT-S7c ★ | S7 | A close below the SL while it is still forming | Not a BOS; the SL only extends to the new low |
| RT-S7d ★ | S7 | A close above SH while the SL is still forming | Bullish CHoCH |
| RT-S8a | S8 | A bullish break | Mirror of RT-S7a |
| RT-S8b | S8 | After a bullish break: a strictly higher high, an equal high, then candles with no higher high | Mirror of RT-S7b: the SH is FIXED at the close of the 5th candle after the higher-high candle (the equal high counts as one of them) |
| RT-S8c ★ | S8 | A close above the SH while it is still forming | Not a BOS; the SH only extends |
| RT-S8d ★ | S8 | A close below SL while the SH is still forming | Bearish CHoCH |

### Order blocks (Algorithm 3.3)

| ID | Rule | Scenario | Expected |
|---|---|---|---|
| RT-O1a | O1 | A bullish BOS whose move holds a bearish candle k with low(k+2) − high(k) > 0 | Order block at k, pattern A |
| RT-O1b | O1 | The same, but the gap is 4 while G = 5 (g = 0.5) | No order block |
| RT-O1c ★ | O1 | Only the pattern B gap, low(k+3) − high(k+1), qualifies | Order block at k, pattern B |
| RT-O1d | O1 | Both patterns qualify | Pattern A |
| RT-O1e | O1 | B = 0.5 and candle k's body is less than half its range | k is skipped |
| RT-O1f | O1 | Candle k+1 is also opposing | k is not the order block (it is not the last opposing candle) |
| RT-O1g | O1 | Bearish mirror of RT-O1a: low(k) − high(k+2) > 0 | Bearish order block at k, pattern A |
| RT-O1h | O1 | Boundary of G. First run: g = 0.5 (G = 5) and a gap of exactly 5. Second run: g = 0 and a gap of exactly 0 | First run: order block (the gap is at least G). Second run: no order block (the gap must be above zero) |
| RT-O1i | O1 | Pattern B gap of exactly G (g = 0.5), but k+2 does not push away from k. First run: k+2 closes at or below high(k). Second run: k+2's low is below low(k+1) | No order block in either run |
| RT-O2 | O2 | Any order block found above | Zone top = high(k), bottom = low(k) |
| RT-O3a | O3 | A qualifying candle before the move starts, and one inside it | Only the one inside the move can be chosen; a candle at or after the break candle never is |
| RT-O3b ★ | O3 | The gap completes on the candle after the break | Order block found; its confirmation candle is that next candle |
| RT-O3c | O3 | The gap would complete two candles after the break | No order block |
| RT-O4a | O4 | Pattern A: price enters the zone between the completion candle (k+2) and the confirmation candle; in a second run, only k+1 enters it | First run: the candidate is removed. Second run: k+1 is exempt, so the order block stands |
| RT-O4b ★ | O4 | A low exactly equal to high(k) | Counts as a touch; the candidate is removed |
| RT-O4c | O4 | Pattern B: k+2, inside the gap, dips into the zone and pushes; the completion candle k+3 stays out | k+2 is exempt (the check starts at k+3), so the order block stands |
| RT-O5a | O5 | Two qualifying candidates in the same move | The earlier one is chosen |
| RT-O5b | O5 | A candle already chosen for one break, then a second bullish break | The second break's move starts after the chosen candle (O3), so it is not chosen again |

### Zones and orders (Algorithms 3.3 to 3.5, rule O6, Section 3.3.5)

| ID | Rule | Scenario | Expected |
|---|---|---|---|
| RT-O6a | O6 mitigation | A later candle touches the zone | The zone becomes MITIGATED and the order FILLED on that candle |
| RT-O6b | O6 alignment | The same zone with H4 bias equal, opposite, and UNDEFINED | An order only when the bias equals the zone's direction |
| RT-O6c | O6 order | A bullish and a bearish zone, sl-buffer 250 points, rr-ratio 2 | Entry at the zone edge; stop-loss 2.50 beyond the other edge; take-profit 2 × the risk from the entry |
| RT-O6d | O6 expiry | An opposite M15 CHoCH before the zone is touched | Zone EXPIRED, order CANCELLED |
| RT-O6e | O6 order of checks | A touch and an opposite CHoCH on the same candle | Zone MITIGATED, order FILLED (the touch is checked first) |
| RT-O6f | O6 retirement | E = 3, and no touch for 3 candles after the confirmation candle | Zone RETIRED, order EXPIRED-UNFILLED |
| RT-O6g | O6 trend flip | The H4 trend turns against a pending order | Order CANCELLED on the M15 candle that closes with that H4 candle |
| RT-3.3.5 | Section 3.3.5 | An H4 candle and an M15 candle close at the same moment, and the H4 candle sets the bias | The M15 candle already sees the new bias |

## Files

| File | What it does |
|---|---|
| `layer1/ruletest/build.py` | Builds a sequence: the day-1 setup, the scenario candles with their server times, and for RT-O6g and RT-3.3.5 the matching H4 candles, with flat filler days so H4 has its day-1 range and ATR before the tested moment |
| `layer1/ruletest/rt_structure.py` | Sequences RT-S1a to RT-S8d |
| `layer1/ruletest/rt_order_blocks.py` | Sequences RT-O1a to RT-O5b (including RT-O1h) |
| `layer1/ruletest/rt_orders.py` | Sequences RT-O6a to RT-O6g and RT-3.3.5 |
| `layer1/ruletest/run_ruletests.py` | Runs every sequence, prints PASS or FAIL, writes `ruletest_report.md`, exits with code 1 if any fails |

**One change to the Layer 1 code:** the candle loop in `main.py` moves into a function, `run(m15, h4, parameters)`, which `main()` calls with the real data and RT-O6g and RT-3.3.5 call with their sequences. The algorithms themselves do not change.

## When a sequence fails

Each failure is checked against the rule text:
- **The code is wrong:** the code is fixed, and every sequence is run again.
- **The expected output is wrong** (a slip in working it out by hand): it is corrected, and the reason is noted in the report.

An expected output is never changed just to match the code.
