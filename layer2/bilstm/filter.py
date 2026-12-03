"""
The Bi-LSTM filter decision (Section 3.4.4).

P(win) of an order is the 64-bit average of the runs' probabilities. It is
compared against THRESHOLD as the nearest 64-bit decimal to 1/3
(0.3333333333333333): ACCEPT when P is at or above it. The same value is used
for every count, so the counts match the decisions exactly. No run is ever
picked or dropped.
"""

import numpy as np

from layer1.scripts.params import THRESHOLD

THRESHOLD_FLOAT = float(THRESHOLD)
ACCEPT, REJECT = "ACCEPT", "REJECT"


def average(probs):
    """probs: runs x orders. The 64-bit average per order."""
    return np.mean(np.asarray(probs, dtype=np.float64), axis=0)


def decide(p, threshold=THRESHOLD_FLOAT):
    return ACCEPT if p >= threshold else REJECT
