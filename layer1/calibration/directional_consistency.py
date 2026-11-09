"""
Third check of Section 3.3.7, directional consistency: no order may point
against the H4 bias at the close of its confirmation candle. Also reports the
zones the alignment check removes. Writes
layer1/calibration/directional_consistency_report.md.

Run from the repo root with .venv active, after layer1/scripts/main.py:
    python layer1/calibration/directional_consistency.py

Read-only on layer1/output/. The bias is rebuilt from breaks_h4.csv alone: the
direction of the latest H4 break whose candle (open + 4 h) has closed by the
close of the M15 candle (open + 15 min). At the same moment H4 counts first
(Section 3.3.5). Before the first H4 break the bias is UNDEFINED. No Layer 1
code is imported, so the check does not reuse the bias of the run.
"""

from bisect import bisect_right
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "layer1" / "output"
REPORT = ROOT / "layer1" / "calibration" / "directional_consistency_report.md"
UNDEFINED = "UNDEFINED"
TIME = "%Y-%m-%d %H:%M:%S"


def build_bias(h4):
    """A lookup from a moment to the H4 bias at that moment."""
    h4 = h4.assign(close_time=pd.to_datetime(h4.time) + pd.Timedelta(hours=4)).sort_values("close_time")
    closes, directions = h4.close_time.tolist(), h4.direction.tolist()

    def bias(moment):
        n = bisect_right(closes, moment)                 # breaks closed at or before this moment
        return directions[n - 1] if n else UNDEFINED
    return bias


def table(head, rows):
    return [f"| {' | '.join(head)} |", "|" + "---|" * len(head)] + [f"| {' | '.join(r)} |" for r in rows]


def main():
    h4 = pd.read_csv(OUT / "breaks_h4.csv", dtype=str)
    zones = pd.read_csv(OUT / "zones.csv", dtype=str)
    orders = pd.read_csv(OUT / "orders.csv", dtype=str)
    bias = build_bias(h4)

    # The bias at the close of each zone's confirmation candle.
    moments = pd.to_datetime(zones.confirm_time) + pd.Timedelta(minutes=15)
    zones = zones.assign(check_time=moments.dt.strftime(TIME), bias=[bias(m) for m in moments])
    zones["is_aligned"] = zones.bias == zones.direction

    # Each order joined to its zone on k_time and direction; anything not joining exactly once is listed.
    counts = zones.groupby(["k_time", "direction"]).size()
    unjoined = [(o.k_time, o.direction) for o in orders.itertuples() if counts.get((o.k_time, o.direction), 0) != 1]
    joined = orders.merge(zones, on=["k_time", "direction"], how="inner", suffixes=("_order", ""))
    against = joined[(joined.bias != joined.direction) & (joined.bias != UNDEFINED)]
    undefined = joined[joined.bias == UNDEFINED]

    # The zones aligned by the rebuilt bias against the zones that received an order.
    with_order = set(zip(orders.k_time, orders.direction))
    zones["has_order"] = [(k, d) in with_order for k, d in zip(zones.k_time, zones.direction)]
    disagree = zones[zones.is_aligned != zones.has_order]
    removed = zones[~zones.is_aligned]
    opposite, before_first = removed[removed.bias != UNDEFINED], removed[removed.bias == UNDEFINED]

    passed = len(against) == 0 and len(undefined) == 0 and len(disagree) == 0 and not unjoined
    lines = ["# Layer 1: Directional Consistency Report", "",
             "Written by `layer1/calibration/directional_consistency.py`. Methodology Section 3.3.7, third check. "
             "The H4 bias is rebuilt from `breaks_h4.csv` alone. Times are server time.", "",
             f"**Result: {'PASS' if passed else 'FAIL'}.** Orders against the bias: {len(against)}. "
             f"Disagreements: {len(disagree)}.", "",
             "## Input files", "",
             *table(["File", "Rows"], [[f"`layer1/output/{name}`", f"{len(df):,}"] for name, df in
                                       (("breaks_h4.csv", h4), ("zones.csv", zones), ("orders.csv", orders))]), "",
             "## Orders", "",
             *table(["Measure", "Count"], [["Orders checked", f"{len(joined):,}"],
                                           ["Orders against the bias", f"{len(against):,}"],
                                           ["Orders with UNDEFINED bias", f"{len(undefined):,}"]]), "",
             "## Zones", "",
             *table(["Measure", "Count"], [["Zones checked", f"{len(zones):,}"],
                                           ["Aligned by the rebuilt bias", f"{int(zones.is_aligned.sum()):,}"],
                                           ["Zones that received an order", f"{int(zones.has_order.sum()):,}"],
                                           ["Disagreements", f"{len(disagree):,}"]]), "",
             "## Zones removed by the alignment check", "",
             *table(["Reason", "Zones", "Share of all zones"],
                    [["Bias opposite to the zone", f"{len(opposite):,}", f"{len(opposite) / len(zones):.1%}"],
                     ["Bias UNDEFINED (before the first H4 break)", f"{len(before_first):,}",
                      f"{len(before_first) / len(zones):.1%}"],
                     ["**Total removed**", f"**{len(removed):,}**", f"**{len(removed) / len(zones):.1%}**"]])]
    if not passed:
        head = ["k_time", "Direction", "Confirmation candle", "Bias at its close", "Has order"]
        for title, df in (("Orders against the bias", against), ("Orders with UNDEFINED bias", undefined),
                          ("Disagreements", disagree)):
            lines += ["", f"## {title}", "",
                      *table(head, [[r.k_time, r.direction, r.confirm_time, r.bias, str(r.k_time in set(orders.k_time))]
                                    for r in df.itertuples()])]
        lines += ["", "## Orders not joining exactly one zone", "", *table(["k_time", "Direction"], [list(u) for u in unjoined])]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"{'PASS' if passed else 'FAIL'}: orders checked {len(joined)}, against the bias {len(against)}, "
          f"UNDEFINED {len(undefined)}, unjoined {len(unjoined)}")
    print(f"zones {len(zones)}, aligned {int(zones.is_aligned.sum())}, with an order {int(zones.has_order.sum())}, "
          f"disagreements {len(disagree)}")
    print(f"removed {len(removed)}: opposite {len(opposite)}, UNDEFINED {len(before_first)}")
    print(f"report -> {REPORT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
