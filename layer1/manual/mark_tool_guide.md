# Mark Tool: How to Use

`mark_tool.html` is for marking the M15 breaks and order blocks of a window by eye (methodology Section 3.3.1).

## Start

1. Open `mark_tool.html` in a browser (it needs internet to load the chart library).
2. Click the first file box and pick the window, e.g. `first_manual_M15_calibration.csv`.
3. To carry on from an exported file, use **Load marks**. It replaces the marks on screen.

## Keys

Click a candle first, then press:

| Key | Mark |
|---|---|
| U | Bullish break (the candle that closes above SH) |
| N | Bearish break (the candle that closes below SL) |
| B | Bullish order block (candle k), then click its bullish break |
| S | Bearish order block (candle k), then click its bearish break |
| X | Clear the candle (an order block linked to a cleared break is cleared too) |
| Esc | Cancel an order block still waiting for its break |
| L / Z | Draw a trend line (2 clicks) / undo the last line. Lines are not saved |

A dashed line joins each order block to its break.

## Rules while marking

- **Day 1 has no breaks.** The first day of the window only sets SH and SL (S4). A dashed purple line marks where day 2 starts.
- **Mark every break**, the First one included. The type (First, BOS, CHoCH) is not marked; it follows from the order of the breaks.
- **An order block comes before its break, has the same direction, and each break has at most one.** The First break has none.
- **Do not look at the code's output** (`layer1/output/`) while marking.
- The **Min gap (points)** box highlights gaps (pattern A, k to k+2) on the chart as an aid. Leave it at **0**, so every gap is shown and the judgement of which gap is large enough stays with the marker.

## Save

Click **Export marks**. The file downloads as `<window name>_marks.csv`, e.g. `first_manual_M15_calibration_marks.csv`. Move it into `layer1/manual/`. The browser also keeps the marks between visits, but the exported file is the one that counts.

```
time,type,direction,break_time
2023-05-31 05:15:00,OB,BULLISH,2023-05-31 08:45:00
2023-05-31 08:45:00,BREAK,BULLISH,
```

(An example of the layout, not real marks.) `break_time` is filled on order block rows only.
