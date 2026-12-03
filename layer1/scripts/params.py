"""
Table 3.1: every tunable value of Layer 1 in one place.

c and g are fixed by calibration (Section 3.3.1, layer1/calibration/
calibration_report.md). c and P are the same on M15 and H4.
"""

from fractions import Fraction

POINT = 0.01         # XAUUSD on Tickmill: 2 decimals, so 1 point = 0.01 USD

ATR_PERIOD = 14      # Wilder smoothing period
c = 0.2              # break cushion multiplier, C = c x ATR(14) (M15 and H4)
P = 5                # candles needed to fix a forming level (M15 and H4)
g = 0.4              # minimum gap multiplier, G = g x ATR(14) at candle k
B = 0.1              # minimum body share of the order block candle (10%: removes doji-like candles)
E = 276              # zone and order lifetime after activation, M15 candles
SL_BUFFER = 250      # stop-loss distance beyond the zone, points
RR_RATIO = 2.0       # take-profit as a multiple of risk

# Layer 2 labelling (Section 3.4.3, Algorithm 3.6). Not read by any Layer 1 code.
MAX_HOLD = 276       # vertical barrier: M15 candle rows from the fill candle, counted like E
SPREAD_POINTS = 8    # median recorded spread, points (report Section 4.1.2 item 5)

# Layer 2 Baseline B (Section 3.5.2). Not read by any Layer 1 code.
VOL_MA = 20                  # candles in each tick volume average of X2
THRESHOLD = Fraction(1, 3)   # accept when P(win) >= 1/3, the break-even win rate for rr-ratio = 2 (exact)
NB_ALPHA = 1                 # Laplace smoothing of the Naive Bayes counts

# Layer 2 Bi-LSTM features (Section 3.4.3). Not read by any Layer 1 code.
SEQ_DAYS = 20                # daily steps in each cross-market sequence (21 trading days)

# Layer 2 Bi-LSTM training (Section 3.4.4, Algorithm 3.7, Table 3.2). Not read by any Layer 1 code.
HIDDEN = 16                  # LSTM hidden units per direction
NUM_LAYERS = 1               # LSTM layers
DROPOUT = 0.3                # dropout on the 36 joined values before the dense layer
LR = 0.001                   # Adam learning rate
BATCH = 32                   # train orders per batch
MAX_EPOCHS = 100             # upper limit on epochs
PATIENCE = 10                # epochs without a strictly lower validation loss before stopping
SEEDS = [1, 2, 3, 4, 5]      # one training run per seed; P(win) is the average of the runs

# Chapter 5 back-test (Sections 3.5.1 to 3.5.6, Table 3.3). Not read by any Layer 1 code.
START_BALANCE = 10000        # USD at the start of the test period, every configuration
RISK_PCT = 0.01              # risk per trade: 1% of the balance at the fill time
SPREADS = [8, 16, 24]        # spreads tested, points (SPREAD_POINTS and 2x, 3x)
BOOT_ROUNDS = 10000          # paired bootstrap rounds
BOOT_SEED = 1                # bootstrap seed, fixed before any result
ALPHA = 0.025                # significance level per test (two comparisons: C vs A, C vs B)
TEST_START = "2026-02-24"    # first day of the test split
TEST_END = "2026-09-30"      # last day of the test split (219 days, both included: 0.6 years)
