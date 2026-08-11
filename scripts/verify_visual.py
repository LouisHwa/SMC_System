"""
Build the interactive verification charts and an event log.

    python scripts/verify_visual.py            all zones
    python scripts/verify_visual.py --gated    H4 agreeing zones only

Writes three files in the project root:
    chart_m15.html   M15 with swings, breaks, zones, H4 bias shading
    chart_h4.html    H4 with its own swings and breaks
    (chart_m15_gated.html when --gated is passed)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.mt5_client import load_cached
from layer1.candles import from_dataframe
from layer1.params import PARAMS
from layer1.structure import h4_bias_series, run_structure
from backtest.runner import build_zones
from labeling.triple_barrier import label_signal
from viz.charts import build_chart, save

SYMBOL = "XAUUSD"
GATED = "--gated" in sys.argv
ROOT = Path(__file__).resolve().parents[1]

m15, m15_times = from_dataframe(load_cached(SYMBOL, "M15"))
h4, h4_times = from_dataframe(load_cached(SYMBOL, "H4"))

zones, breaks, sh, sl = build_zones(m15, PARAMS)
bias, h4_breaks = h4_bias_series(h4, h4_times, m15_times, PARAMS)

if GATED:
    zones = [z for z in zones if bias[z.created] == z.bias]

outcomes = {z.origin: label_signal(z, m15, z.ended, PARAMS)
            for z in zones if z.status == "MITIGATED"}

# ---- M15 chart, shaded by the H4 bias that gates it
fig = build_chart(m15, m15_times, breaks, sh, sl, zones, outcomes,
                  bias_series=bias,
                  title=f"{SYMBOL} M15 Layer 1"
                        f"{' (H4 gated)' if GATED else ''}"
                        "  |  background tint = H4 bias")
save(fig, str(ROOT / ("chart_m15_gated.html" if GATED else "chart_m15.html")))

# ---- H4 chart, so the bias itself can be checked
h4_sh, h4_sl = run_structure(h4, PARAMS)[1:]
fig_h4 = build_chart(h4, h4_times, h4_breaks, h4_sh, h4_sl,
                     title=f"{SYMBOL} H4 structure  |  this is what sets the bias")
save(fig_h4, str(ROOT / "chart_h4.html"))

# ---------------------------------------------------------------- event log
print("\n" + "=" * 104)
print("ZONE LOG  — paste timestamps into TradingView to cross check")
print("=" * 104)
print(f"{'#':>3} {'origin time':<17} {'bias':<8} {'brk':<6} {'box lo':>9} "
      f"{'box hi':>9} {'size':>6} {'H4 bias':<9} {'entry time':<17} "
      f"{'status':<10} {'result':<5}")
print("-" * 104)
for n, z in enumerate(sorted(zones, key=lambda x: x.origin), 1):
    res = ("WIN" if outcomes[z.origin][0] == 1 else "LOSS") if z.status == "MITIGATED" else ""
    etime = f"{m15_times[z.ended]:%Y-%m-%d %H:%M}" if z.ended is not None else "-"
    agree = "match" if bias[z.created] == z.bias else "CONFLICT"
    print(f"{n:>3} {m15_times[z.origin]:%Y-%m-%d %H:%M} {z.bias:<8} "
          f"{z.break_type:<6} {z.bottom:>9.2f} {z.top:>9.2f} {z.size:>6.2f} "
          f"{agree:<9} {etime:<17} {z.status:<10} {res:<5}")

print("\n" + "=" * 104)
print("H4 STRUCTURE BREAKS  (these drive the gate)")
print("=" * 104)
print(f"{'time':<17} {'type':<6} {'direction':<9} {'level':>9} {'broke swing from':<17}")
print("-" * 104)
for (bi, btype, bdir, level, si) in h4_breaks:
    print(f"{h4_times[bi]:%Y-%m-%d %H:%M} {btype:<6} {bdir:<9} {level:>9.2f} "
          f"{h4_times[si]:%Y-%m-%d %H:%M}")

print(f"\nM15: {len(sh)} swing highs, {len(sl)} swing lows, {len(breaks)} breaks, "
      f"{len(zones)} zones")
print(f"H4 : {len(h4_sh)} swing highs, {len(h4_sl)} swing lows, {len(h4_breaks)} breaks")