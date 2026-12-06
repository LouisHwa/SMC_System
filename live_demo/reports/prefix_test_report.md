# Live demo: Prefix-Consistency Test

Written by `live_demo/checks/prefix_test.py`. Read-only on the stored interim data. The live loop re-runs Layer 1's `run()` (`layer1/scripts/main.py`) over the whole history after each new candle, so this test checks that a longer history never changes what was decided on a shorter one.

**Result: PASS.** 50 cuts, 100 runs, 6.4 minutes; 0 problems.

## Method

- 50 cuts between 24 Feb and 29 Sep 2026, spread evenly, each moved to a set place inside its H4 slot: after 1, 2, 3, 8 or 15 of the slot's 16 M15 candles, or after all 16. Slot sizes below 16 are the day's first slot (12 candles, from 01:00) or a short day.
- For each cut: H4 rebuilt from the M15 prefix with `rebuild()` (`data/interim/scripts/i4_rebuild_h4.py`), then `run()` up to the cut, and again up to the cut + 1 day.
- **Stable key of an order:** the open time of its order block candle k plus its direction. The run checks that it is unique in every run (Layer 1 never selects a candle twice, rule O5).
- **Checks per cut:** every order of the short run exists in the longer run with the same confirmation time, direction, entry, stop-loss and take-profit; no order confirmed at or before the cut appears only in the longer run; an order that had ended at the cut ends the same way at the same candle in the longer run; an order still pending at the cut either stays pending or ends after the cut; every zone of the short run is in the longer run with the same confirmation candle.

## The two live-edge questions

- **rebuild() on an incomplete final H4 slot:** it builds an H4 candle from whatever M15 candles the slot has so far. `run()` only processes an H4 candle once its close (open + 4 hours) is at or before the M15 candle's close, so an incomplete final slot is built but never used. In 42 of the 50 cuts the final H4 slot was incomplete, and in every one of them exactly one H4 candle (that slot) was built but not used (column 'H4 not used'). The slot is used in a later run, once complete.
- **Orders still pending when the data ends:** `run()` leaves them PENDING (and their zones ACTIVE); it never cancels or expires an order because the data stopped. The 'Pending at the cut' column shows them, and the checks show every one of them either still pending or ending after the cut in the longer run.
- **rebuild() on the whole stored M15 equals the stored H4:** yes, every candle.

## Every cut

| # | Cut (last M15 candle) | Place in its H4 slot | Orders | Pending at the cut | Active zones at the cut | H4 built | H4 used | H4 not used | Result |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-02-24 01:00:00 | 1 of 12 | 385 | 0 | 2 | 5646 | 5645 | 1 | ok |
| 2 | 2026-02-27 04:15:00 | 2 of 16 | 387 | 0 | 0 | 5665 | 5664 | 1 | ok |
| 3 | 2026-03-04 08:30:00 | 3 of 16 | 389 | 0 | 0 | 5684 | 5683 | 1 | ok |
| 4 | 2026-03-09 13:45:00 | 8 of 16 | 389 | 0 | 0 | 5703 | 5702 | 1 | ok |
| 5 | 2026-03-12 15:30:00 | 15 of 16 | 389 | 0 | 0 | 5721 | 5720 | 1 | ok |
| 6 | 2026-03-17 19:45:00 | 16 of 16 | 390 | 1 | 1 | 5740 | 5740 | 0 | ok |
| 7 | 2026-03-20 20:00:00 | 1 of 16 | 392 | 0 | 0 | 5759 | 5758 | 1 | ok |
| 8 | 2026-03-26 01:15:00 | 2 of 12 | 394 | 0 | 2 | 5778 | 5777 | 1 | ok |
| 9 | 2026-03-31 04:30:00 | 3 of 16 | 394 | 0 | 1 | 5797 | 5796 | 1 | ok |
| 10 | 2026-04-06 05:45:00 | 8 of 16 | 395 | 0 | 0 | 5815 | 5814 | 1 | ok |
| 11 | 2026-04-09 11:30:00 | 15 of 16 | 395 | 0 | 1 | 5834 | 5833 | 1 | ok |
| 12 | 2026-04-14 11:45:00 | 16 of 16 | 395 | 0 | 0 | 5852 | 5852 | 0 | ok |
| 13 | 2026-04-17 16:00:00 | 1 of 16 | 395 | 0 | 1 | 5872 | 5871 | 1 | ok |
| 14 | 2026-04-22 20:15:00 | 2 of 16 | 395 | 0 | 0 | 5891 | 5890 | 1 | ok |
| 15 | 2026-04-27 20:30:00 | 3 of 16 | 395 | 0 | 0 | 5909 | 5908 | 1 | ok |
| 16 | 2026-05-01 02:45:00 | 8 of 12 | 397 | 1 | 1 | 5928 | 5927 | 1 | ok |
| 17 | 2026-05-06 07:30:00 | 15 of 16 | 398 | 0 | 1 | 5947 | 5946 | 1 | ok |
| 18 | 2026-05-11 07:45:00 | 16 of 16 | 399 | 1 | 1 | 5965 | 5965 | 0 | ok |
| 19 | 2026-05-14 12:00:00 | 1 of 16 | 399 | 0 | 0 | 5985 | 5984 | 1 | ok |
| 20 | 2026-05-19 12:15:00 | 2 of 16 | 399 | 0 | 0 | 6003 | 6002 | 1 | ok |
| 21 | 2026-05-22 16:30:00 | 3 of 16 | 400 | 0 | 0 | 6022 | 6021 | 1 | ok |
| 22 | 2026-05-27 21:45:00 | 8 of 16 | 403 | 2 | 2 | 6041 | 6040 | 1 | ok |
| 23 | 2026-06-01 23:30:00 | 15 of 16 | 405 | 1 | 1 | 6059 | 6058 | 1 | ok |
| 24 | 2026-06-05 07:45:00 | 16 of 16 | 407 | 0 | 0 | 6079 | 6079 | 0 | ok |
| 25 | 2026-06-10 08:00:00 | 1 of 16 | 409 | 0 | 0 | 6098 | 6097 | 1 | ok |
| 26 | 2026-06-15 12:15:00 | 2 of 16 | 410 | 0 | 1 | 6117 | 6116 | 1 | ok |
| 27 | 2026-06-18 16:30:00 | 3 of 16 | 412 | 1 | 1 | 6136 | 6135 | 1 | ok |
| 28 | 2026-06-23 21:45:00 | 8 of 16 | 415 | 2 | 2 | 6154 | 6153 | 1 | ok |
| 29 | 2026-06-26 23:30:00 | 15 of 16 | 416 | 0 | 0 | 6172 | 6171 | 1 | ok |
| 30 | 2026-07-02 07:45:00 | 16 of 16 | 416 | 0 | 1 | 6192 | 6192 | 0 | ok |
| 31 | 2026-07-07 12:00:00 | 1 of 16 | 418 | 0 | 0 | 6211 | 6210 | 1 | ok |
| 32 | 2026-07-10 16:15:00 | 2 of 16 | 419 | 0 | 0 | 6230 | 6229 | 1 | ok |
| 33 | 2026-07-15 16:30:00 | 3 of 16 | 422 | 0 | 0 | 6248 | 6247 | 1 | ok |
| 34 | 2026-07-20 21:45:00 | 8 of 16 | 424 | 1 | 1 | 6267 | 6266 | 1 | ok |
| 35 | 2026-07-23 23:30:00 | 15 of 16 | 425 | 1 | 1 | 6285 | 6284 | 1 | ok |
| 36 | 2026-07-29 07:45:00 | 16 of 16 | 427 | 1 | 1 | 6305 | 6305 | 0 | ok |
| 37 | 2026-08-03 08:00:00 | 1 of 16 | 428 | 0 | 0 | 6324 | 6323 | 1 | ok |
| 38 | 2026-08-06 08:15:00 | 2 of 16 | 428 | 0 | 2 | 6342 | 6341 | 1 | ok |
| 39 | 2026-08-11 12:30:00 | 3 of 16 | 428 | 0 | 0 | 6361 | 6360 | 1 | ok |
| 40 | 2026-08-14 13:45:00 | 8 of 16 | 428 | 0 | 1 | 6379 | 6378 | 1 | ok |
| 41 | 2026-08-19 19:30:00 | 15 of 16 | 430 | 0 | 0 | 6398 | 6397 | 1 | ok |
| 42 | 2026-08-24 19:45:00 | 16 of 16 | 433 | 3 | 3 | 6416 | 6416 | 0 | ok |
| 43 | 2026-08-28 01:00:00 | 1 of 12 | 434 | 0 | 2 | 6436 | 6435 | 1 | ok |
| 44 | 2026-09-02 04:15:00 | 2 of 16 | 434 | 0 | 2 | 6455 | 6454 | 1 | ok |
| 45 | 2026-09-07 08:30:00 | 3 of 16 | 436 | 0 | 1 | 6474 | 6473 | 1 | ok |
| 46 | 2026-09-10 13:45:00 | 8 of 16 | 436 | 0 | 0 | 6493 | 6492 | 1 | ok |
| 47 | 2026-09-15 15:30:00 | 15 of 16 | 437 | 0 | 0 | 6511 | 6510 | 1 | ok |
| 48 | 2026-09-18 19:45:00 | 16 of 16 | 437 | 0 | 1 | 6530 | 6530 | 0 | ok |
| 49 | 2026-09-24 01:00:00 | 1 of 12 | 440 | 1 | 1 | 6550 | 6549 | 1 | ok |
| 50 | 2026-09-29 01:15:00 | 2 of 12 | 442 | 2 | 2 | 6568 | 6567 | 1 | ok |

## Problems

None.
