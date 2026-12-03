"""
Table 2 tests (Chapter 5): C against A and C against B, at one spread.

Win rate: two-proportion z-test with the pooled proportion, two-sided p,
significant when p < ALPHA. Sharpe, maximum drawdown and profit factor: paired
bootstrap. Each round draws the test orders with replacement once; A, B and C
all use that same draw, each keeping only the orders it accepted, in time
order, re-simulated from START_BALANCE. Difference = C - baseline. The
percentile interval at 1 - ALPHA (1.25th to 98.75th percentiles); significant
when it does not include 0. A round where a measure is undefined for either
side is left out of that measure only, and counted.
"""

import math

import numpy as np

from backtest.simulate import simulate


def z_test(wins_1, n_1, wins_2, n_2):
    """(z, two-sided p) for proportion 1 against proportion 2; None when undefined."""
    if n_1 == 0 or n_2 == 0:
        return None
    pooled = (wins_1 + wins_2) / (n_1 + n_2)
    if pooled in (0, 1):
        return None
    se = math.sqrt(pooled * (1 - pooled) * (1 / n_1 + 1 / n_2))
    z = (wins_1 / n_1 - wins_2 / n_2) / se
    return z, math.erfc(abs(z) / math.sqrt(2))


def bootstrap(orders, accepted, measure, rounds, seed, record=None):
    """orders: every test order as a trade dict (fill_time, close_time, r_multiple, label, order_id).
    accepted: {config: set of accepted order ids}. measure(rows, equity) -> {name: value or None}.
    Returns {config: [measure dict per round]}. record, if a list, gets (round, config, order ids kept)."""
    rng = np.random.default_rng(seed)
    n = len(orders)
    out = {c: [] for c in accepted}
    for r in range(rounds):
        draw = rng.integers(0, n, size=n)
        sample = sorted((orders[i] for i in draw), key=lambda o: o["fill_time"])     # stable: time order
        for c, ids in accepted.items():
            kept = [o for o in sample if o["order_id"] in ids]
            if record is not None:
                record.append((r, c, [o["order_id"] for o in kept]))
            rows, equity = simulate(kept)
            out[c].append(measure(rows, equity))
    return out


def compare(results, config, baseline, name, alpha):
    """Differences config - baseline of one measure over the rounds where both are defined."""
    diffs = [a[name] - b[name] for a, b in zip(results[config], results[baseline])
             if a[name] is not None and b[name] is not None]
    left_out = len(results[config]) - len(diffs)
    if not diffs:
        return {"interval": None, "left_out": left_out, "rounds": len(results[config]), "significant": None}
    low, high = np.percentile(diffs, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return {"interval": (float(low), float(high)), "left_out": left_out, "rounds": len(results[config]),
            "significant": not (low <= 0 <= high)}
