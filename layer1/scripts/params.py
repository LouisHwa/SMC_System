"""
Table 3.1: every tunable value of Layer 1 in one place.

c and g are fixed by calibration (Section 3.3.1, layer1/calibration/
calibration_report.md). c and P are the same on M15 and H4.
"""

POINT = 0.01         # XAUUSD on Tickmill: 2 decimals, so 1 point = 0.01 USD

ATR_PERIOD = 14      # Wilder smoothing period
c = 0.2              # break cushion multiplier, C = c x ATR(14) (M15 and H4)
P = 5                # candles needed to fix a forming level (M15 and H4)
g = 0.4              # minimum gap multiplier, G = g x ATR(14) at candle k
B = 0.1              # minimum body share of the order block candle (10%: removes doji-like candles)
E = 276              # zone and order lifetime after activation, M15 candles
SL_BUFFER = 250      # stop-loss distance beyond the zone, points
RR_RATIO = 2.0       # take-profit as a multiple of risk
