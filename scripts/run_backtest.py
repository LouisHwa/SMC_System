"""
Full Layer 1 test on cached MT5 data, with REAL H4 bias.

Run from the smc_system root:
    python scripts/run_backtest.py
"""
import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.mt5_client import load_cached
from layer1.candles import from_dataframe
from layer1.params import PARAMS
from layer1.structure import h4_bias_series
from backtest.runner import build_zones, evaluate

SYMBOL = "XAUUSD"

m15_df = load_cached(SYMBOL, "M15")
h4_df = load_cached(SYMBOL, "H4")
m15, m15_times = from_dataframe(m15_df)
h4, h4_times = from_dataframe(h4_df)

print("=" * 64)
print(f"{SYMBOL}  M15 bars {len(m15)}  H4 bars {len(h4)}")
print(f"{m15_times[0]}  ->  {m15_times[-1]}")
print("=" * 64)

zones, breaks, sh, sl = build_zones(m15, PARAMS)
print(f"\nM15 swings: {len(sh)} highs, {len(sl)} lows")
print(f"M15 breaks: {len(breaks)}  {dict(Counter((b[1], b[2]) for b in breaks))}")

evaluate(zones, m15, PARAMS, "UNGATED  (M15 structure only)")

bias, h4_breaks = h4_bias_series(h4, h4_times, m15_times, PARAMS)
print(f"\nH4 breaks: {len(h4_breaks)}  {dict(Counter((b[1], b[2]) for b in h4_breaks))}")
gated = [z for z in zones if bias[z.created] == z.bias]
evaluate(gated, m15, PARAMS, "GATED    (real H4 bias must agree)")

print("\n" + "=" * 64)
print("DISPLACEMENT RATIO SWEEP (ungated)")
print("=" * 64)
for k in (1.5, 2.0, 2.5, 3.0, 4.0):
    p = dict(PARAMS)
    p["min_displacement_ratio"] = k
    zs, _, _, _ = build_zones(m15, p)
    res = [(z, *__import__("labeling.triple_barrier", fromlist=["x"])
            .label_signal(z, m15, z.ended, p))
           for z in zs if z.status == "MITIGATED"]
    if res:
        w = sum(r[1] for r in res)
        wr = w / len(res)
        exp_r = wr * p["rr_ratio"] - (1 - wr)
        print(f"  ratio {k:>4}: zones {len(zs):3d}  filled {len(res):3d}"
              f"  win {wr:5.1%}  exp {exp_r:+.2f} R  total {exp_r*len(res):+6.1f} R")