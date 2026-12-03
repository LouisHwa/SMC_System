# Layer 2: Label Test Report

Written by `layer2/labelling/label_tests.py`. Algorithm 3.6 (Section 3.4.3). Every expected output was worked out by hand from the rule text and fixed in the plan before the first run; none was changed to match the code.

**Result: 20 of 20 tests pass.**

## Setup

- Spread = 8 points = 0.08. MAX_HOLD = 5 (kept short; the rule is the same at 276).
- The fill candle is index 0 unless marked **fill**. Candles are written high/low/close.
- Long: entry 100.00, SL 98.00, TP 104.00. TP at high ≥ 104.08, SL at low ≤ 98.08, vertical win if close > 100.08.
- Short: entry 100.00, SL 102.00, TP 96.00. TP at low ≤ 95.92, SL at high ≥ 101.92, vertical win if close < 99.92.
- Output: label, exit reason, close candle index; plus "TP ignored" when a TP on the fill candle was ignored and "cut short" when the data ended before MAX_HOLD.

## All tests

| ID | Case | Order | Candles from the fill | Expected | Actual | Result |
|---|---|---|---|---|---|---|
| LT-01 | Clean TP, long | Long | 101.20/99.90/100.30, 101.00/99.50/100.50, 104.50/100.40/104.20 | 1, TP, 2 | 1, TP, 2 | PASS |
| LT-02 | Clean SL, long | Long | 101.20/99.90/100.30, 101.00/99.50/100.50, 100.20/97.50/97.80 | 0, SL, 2 | 0, SL, 2 | PASS |
| LT-03 | Clean TP, short | Short | 100.10/98.80/99.70, 100.50/99.00/99.50, 99.60/95.50/95.80 | 1, TP, 2 | 1, TP, 2 | PASS |
| LT-04 | Clean SL, short | Short | 100.10/98.80/99.70, 100.50/99.00/99.50, 102.50/99.40/102.20 | 0, SL, 2 | 0, SL, 2 | PASS |
| LT-05 | TP and SL on one candle | Long | 101.20/99.90/100.30, 101.00/99.50/100.50, 104.50/97.50/101.00 | 0, BOTH, 2 | 0, BOTH, 2 | PASS |
| LT-06 | TP on the fill candle is ignored | Long | 104.50/99.90/100.20, 101.00/99.50/100.50, 100.20/97.50/97.80 | 0, SL, 2; TP ignored | 0, SL, 2; TP ignored | PASS |
| LT-07 | SL on the fill candle | Long | 100.80/97.90/98.50 | 0, SL, 0 | 0, SL, 0 | PASS |
| LT-08 | Spread makes TP just miss, long | Long | 101.20/99.90/100.30, 104.07/100.40/103.90, 101.00/99.50/100.50, 101.00/99.50/100.50, 101.00/99.50/100.50 | 1, VERTICAL, 4 | 1, VERTICAL, 4 | PASS |
| LT-09 | Spread makes TP just miss, short | Short | 100.10/98.80/99.70, 99.60/95.93/96.20, 100.50/99.00/99.50, 100.50/99.00/99.50, 100.50/99.00/99.50 | 1, VERTICAL, 4 | 1, VERTICAL, 4 | PASS |
| LT-10 | Spread makes SL just hit, long | Long | 101.20/99.90/100.30, 100.50/98.05/98.60 | 0, SL, 1 | 0, SL, 1 | PASS |
| LT-11 | Spread makes SL just hit, short | Short | 100.10/98.80/99.70, 101.95/99.40/101.50 | 0, SL, 1 | 0, SL, 1 | PASS |
| LT-12 | Vertical barrier win, long | Long | 101.20/99.90/100.30, 101.00/99.50/100.50, 101.00/99.50/100.50, 101.00/99.50/100.50, 100.80/100.00/100.10 | 1, VERTICAL, 4 | 1, VERTICAL, 4 | PASS |
| LT-13 | Vertical barrier loss because of the spread, long | Long | 101.20/99.90/100.30, 101.00/99.50/100.50, 101.00/99.50/100.50, 101.00/99.50/100.50, 100.80/100.00/100.05 | 0, VERTICAL, 4 | 0, VERTICAL, 4 | PASS |
| LT-14 | Vertical barrier win, short | Short | 100.10/98.80/99.70, 100.50/99.00/99.50, 100.50/99.00/99.50, 100.50/99.00/99.50, 100.00/99.20/99.90 | 1, VERTICAL, 4 | 1, VERTICAL, 4 | PASS |
| LT-15 | Vertical barrier loss because of the spread, short | Short | 100.10/98.80/99.70, 100.50/99.00/99.50, 100.50/99.00/99.50, 100.50/99.00/99.50, 100.00/99.20/99.95 | 0, VERTICAL, 4 | 0, VERTICAL, 4 | PASS |
| LT-16 | Vertical barrier after exactly MAX_HOLD candles, fill included | Long | 101.20/99.90/100.30, 101.00/99.50/100.50, 101.00/99.50/100.50, 101.00/99.50/100.50, 100.80/100.00/100.05, 105.00/100.50/104.50 | 0, VERTICAL, 4 | 0, VERTICAL, 4 | PASS |
| LT-17 | End of data before MAX_HOLD | Long | 101.20/99.90/100.30, 101.00/99.50/100.50, 101.00/99.50/100.50 | 1, VERTICAL, 2; cut short | 1, VERTICAL, 2; cut short | PASS |
| LT-18 | Candles before the fill are ignored | Long | 105.00/97.00/100.00, **fill** 101.20/99.90/100.30, 104.50/100.40/104.20 | 1, TP, 2 | 1, TP, 2 | PASS |
| LT-19 | High exactly on the TP barrier, long | Long | 101.20/99.90/100.30, 104.08/100.40/104.00 | 1, TP, 1 | 1, TP, 1 | PASS |
| LT-20 | High exactly on the SL barrier, short | Short | 100.10/98.80/99.70, 101.92/99.40/101.50 | 0, SL, 1 | 0, SL, 1 | PASS |
