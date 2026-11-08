"""
Layer 1: run Algorithms 3.1 to 3.5 over the cleaned gold data and write the
breaks, order blocks and orders to layer1/output/.

Run from the repo root with .venv active:
    python layer1/scripts/main.py

M15 candles are processed in time order. Before each one, every H4 candle
closed by then (open time + 4 hours) goes through Algorithm 3.4 first, so an
M15 candle closing at the same moment sees the newest H4 bias. Then, for M15
candle j: Algorithm 3.2 (structure), 3.3 (order blocks), 3.5 update-order
for pending orders, and for each zone that became active at j, 3.4
is-aligned and, if aligned, 3.5 build-order.
The loop is run(), which the rule tests (layer1/ruletest/) also call with their own candles.
Parameters: params.py (Table 3.1). Plan: layer1/layer1_plan.md.
"""

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd

from layer1.scripts import params
from layer1.scripts.algo3_1_atr_swings import Timeframe
from layer1.scripts.algo3_2_structure import on_candle_close
from layer1.scripts.algo3_3_order_blocks import OrderBlocks, on_m15_close
from layer1.scripts.algo3_4_h4_bias import UNDEFINED, is_aligned, on_h4_close
from layer1.scripts.algo3_5_orders import build_order, update_order

DATA = ROOT / "data" / "interim" / "data_interim"
M15_FILE = DATA / "XAUUSD_M15_20220701_20260930.csv"
H4_FILE = DATA / "XAUUSD_H4_20220701_20260930.csv"
OUT = ROOT / "layer1" / "output"


def load(path):
    df = pd.read_csv(path, usecols=["time", "open", "high", "low", "close"])
    return list(df.itertuples(index=False, name=None))


def write(m15, h4, ob, orders):
    """Prices rounded to 2 decimals, the broker's precision."""
    OUT.mkdir(exist_ok=True)
    for tf in (m15, h4):
        pd.DataFrame([{
            "time": tf.time[b["index"]], "type": b["type"], "direction": b["direction"], "level": b["level"],
            "level_time": tf.time[b["level_index"]], "move_start": tf.time[b["move_start"]], "C": round(b["C"], 2),
        } for b in tf.breaks]).to_csv(OUT / f"breaks_{tf.name.lower()}.csv", index=False)
    pd.DataFrame([{
        "k_time": m15.time[z.k], "top": z.top, "bottom": z.bottom, "direction": z.direction,
        "break_time": m15.time[z.break_index], "confirm_time": m15.time[z.confirm], "pattern": z.pattern,
        "gap": round(z.gap, 2), "aligned": z.aligned, "status": z.status,
        "end_time": m15.time[z.end] if z.end is not None else "",
    } for z in ob.zones]).to_csv(OUT / "zones.csv", index=False)
    pd.DataFrame([{
        "k_time": m15.time[o.zone.k], "direction": o.zone.direction, "entry": round(o.entry, 2),
        "stop_loss": round(o.stop_loss, 2), "take_profit": round(o.take_profit, 2), "placed_time": m15.time[o.placed],
        "status": o.status, "end_time": m15.time[o.end] if o.end is not None else "",
    } for o in orders]).to_csv(OUT / "orders.csv", index=False)


def run(m15_rows, h4_rows, p, bias=UNDEFINED):
    """The candle loop. Rows are (time, open, high, low, close); p holds the Table 3.1 values
    (params.py, or a test's own). Returns the two timeframes, the order blocks, the orders and
    the H4 bias each M15 candle saw."""
    m15_close = pd.to_datetime([r[0] for r in m15_rows]) + pd.Timedelta(minutes=15)
    h4_close = pd.to_datetime([r[0] for r in h4_rows]) + pd.Timedelta(hours=4)
    m15, h4 = Timeframe("M15"), Timeframe("H4")
    ob = OrderBlocks(p.g, p.B, p.E)
    orders, bias_seen, h = [], [], 0

    for j, candle in enumerate(m15_rows):
        while h < len(h4_rows) and h4_close[h] <= m15_close[j]:       # H4 first (Section 3.3.5)
            bias = on_h4_close(h4, h4_rows[h], p.c, p.P)
            h += 1
        bias_seen.append(bias)
        brk = on_candle_close(m15, candle, p.c, p.P)                  # Algorithm 3.2
        new_zones = on_m15_close(ob, m15, j, brk)                     # Algorithm 3.3
        for order in orders:
            update_order(order, j, bias)                              # Algorithm 3.5
        for zone in new_zones:
            zone.aligned = is_aligned(bias, zone)                     # Algorithm 3.4
            if zone.aligned:
                orders.append(build_order(zone, p.SL_BUFFER, p.RR_RATIO, p.POINT))
    return m15, h4, ob, orders, bias_seen


def main():
    m15_rows, h4_rows = load(M15_FILE), load(H4_FILE)
    m15, h4, ob, orders, _ = run(m15_rows, h4_rows, params)
    write(m15, h4, ob, orders)
    print(f"Layer 1 on {len(m15_rows):,} M15 and {len(h4.close):,} H4 candles "
          f"(c = {params.c}, P = {params.P}, g = {params.g})")
    for tf in (m15, h4):
        print(f"  {tf.name} breaks: {dict(Counter(b['type'] for b in tf.breaks))}")
    print(f"  zones: {len(ob.zones):,}, aligned {sum(z.aligned for z in ob.zones):,}; "
          f"status {dict(Counter(z.status for z in ob.zones))}")
    print(f"  orders: {len(orders):,}; status {dict(Counter(o.status for o in orders))}")
    print(f"  output -> {OUT.relative_to(ROOT).as_posix()}/")


if __name__ == "__main__":
    main()
