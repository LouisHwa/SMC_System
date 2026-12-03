"""
Label every filled order of the calibrated Layer 1 run with the triple-barrier
method (Section 3.4.3, Algorithm 3.6) and write layer2/labelling/labels.csv and
layer2/labelling/labelling_report.md.

Run from the repo root with .venv active, after label_tests.py passes:
    python layer2/labelling/label_orders.py

Read-only on layer1/output/ and the interim M15 file (the same one Layer 1
used). Each order is split by the server date of its confirmation candle, the
decision point. Warm-up orders are labelled but left out of every split's
figures. order_id is the order's row number in layer1/output/orders.csv.
"""

import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd

from layer1.scripts import params
from layer2.labelling.algo3_6_triple_barrier import BOTH, SL, TP, VERTICAL, label_order

M15_FILE = ROOT / "data" / "interim" / "data_interim" / "XAUUSD_M15_20220701_20260930.csv"
L1_OUT = ROOT / "layer1" / "output"
OUT_DIR = ROOT / "layer2" / "labelling"
LABELS, REPORT = OUT_DIR / "labels.csv", OUT_DIR / "labelling_report.md"

WARMUP, TRAIN, VALIDATION, TEST = "warm-up", "train", "validation", "test"
SPLITS = [  # (split, last server date in it)
    (WARMUP, "2022-09-30"), (TRAIN, "2025-07-19"), (VALIDATION, "2026-02-23"), (TEST, "2026-09-30")]
USED = [TRAIN, VALIDATION, TEST]
EXITS = [TP, SL, BOTH, VERTICAL]


def split_of(time):
    for name, last in SPLITS:
        if time[:10] <= last:
            return name
    raise ValueError(f"{time} is after the study window")


def load_orders():
    """Filled orders with order_id, origin type and fill/confirmation candle indices."""
    orders = pd.read_csv(L1_OUT / "orders.csv")
    orders.insert(0, "order_id", range(1, len(orders) + 1))
    filled = orders[orders.status == "FILLED"]
    zones = pd.read_csv(L1_OUT / "zones.csv")[["k_time", "direction", "break_time", "confirm_time"]]
    breaks = pd.read_csv(L1_OUT / "breaks_m15.csv")[["time", "type", "direction"]].rename(
        columns={"time": "break_time", "type": "origin_type", "direction": "break_direction"})
    df = filled.merge(zones, on=["k_time", "direction"], how="left").merge(breaks, on="break_time", how="left")
    assert len(df) == len(filled), "an order matches more than one zone"
    assert df.break_time.notna().all(), "an order has no zone"
    assert df.origin_type.notna().all() and (df.break_direction == df.direction).all(), "a zone's break is missing"
    assert (df.confirm_time == df.placed_time).all(), "placed_time differs from the zone's confirmation candle"
    return orders, df


def table(rows, cols):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(str(v) for v in r) + " |" for r in rows]
    return out if rows else ["None."]


def main():
    m15 = pd.read_csv(M15_FILE, usecols=["time", "open", "high", "low", "close"])
    high, low, close, times = list(m15.high), list(m15.low), list(m15.close), list(m15.time)
    index = {t: i for i, t in enumerate(times)}
    orders, df = load_orders()
    assert df.end_time.isin(index).all(), "a fill candle is not in the M15 file"
    spread = params.SPREAD_POINTS * params.POINT

    rows = []
    for o in df.itertuples(index=False):
        fill = index[o.end_time]
        label, reason, k, ignored, cut = label_order(high, low, close, fill, o.direction, o.entry,
                                                     o.stop_loss, o.take_profit, spread, params.MAX_HOLD)
        rows.append({
            "order_id": o.order_id, "k_time": o.k_time, "direction": o.direction,
            "origin_type": o.origin_type, "confirm_time": o.placed_time, "fill_time": o.end_time,
            "close_time": times[k], "exit_reason": reason, "label": label, "split": split_of(o.placed_time),
            # report only, not written to labels.csv
            "rep_entry": o.entry, "rep_tp": o.take_profit, "rep_fill_high": high[fill], "rep_fill_low": low[fill],
            "rep_ignored": ignored, "rep_cut": cut, "rep_held": k - fill + 1})
    lab = pd.DataFrame(rows)
    cols = [c for c in lab.columns if not c.startswith("rep_")]
    lab[cols].to_csv(LABELS, index=False)

    # ---- per split ----
    per = []
    for name in USED + ["total"]:
        s = lab[lab.split.isin(USED)] if name == "total" else lab[lab.split == name]
        n, wins = len(s), int(s.label.sum())
        ex = Counter(s.exit_reason)
        per.append([f"**{name}**" if name == "total" else name, n, wins, n - wins,
                    *(ex.get(e, 0) for e in EXITS), f"{wins / n:.1%}" if n else "n/a"])
    print(f"Labelled {len(lab)} filled orders ({len(lab[lab.split == WARMUP])} warm-up)")
    for r in per:
        print(f"  {str(r[0]).strip('*'):<10} filled {r[1]:>3}  wins {r[2]:>3}  losses {r[3]:>3}  "
              f"TP {r[4]:>3} SL {r[5]:>3} BOTH {r[6]:>2} VERTICAL {r[7]:>3}  win rate {r[8]}")

    def listing(s):
        return [[r.order_id, r.split, r.k_time, r.direction, r.origin_type, r.confirm_time, r.fill_time,
                 r.close_time, r.exit_reason, r.label] for r in s.itertuples()]
    base = ["Order", "Split", "k", "Direction", "Origin", "Confirmation", "Fill", "Close", "Exit", "Label"]

    warm = lab[lab.split == WARMUP]
    ignored = lab[lab.rep_ignored]
    nxt = lab[lab.split.isin(USED[:-1])]
    nxt = nxt[[split_of(t) != s for t, s in zip(nxt.close_time, nxt.split)]]
    cut = lab[lab.rep_cut]

    used = lab[lab.split.isin(USED)]
    lines = [
        "# Layer 2: Labelling Report", "",
        "Written by `layer2/labelling/label_orders.py`. Triple-barrier labels of the filled orders of the "
        "calibrated Layer 1 run (Section 3.4.3, Algorithm 3.6). Label tests: `label_test_report.md`. "
        "All times are candle open times, server time (New York + 7).", "",
        f"**Result:** {len(lab)} filled orders labelled: {len(warm)} warm-up (left out), "
        f"{len(used)} in the three splits, of which {int(used.label.sum())} wins "
        f"({used.label.mean():.1%}).", "",
        "## Inputs and parameters", "",
        *table([
            ["`layer1/output/orders.csv`", f"{len(orders):,} orders, {len(lab)} filled"],
            ["`layer1/output/zones.csv`", "candle k → its break"],
            ["`layer1/output/breaks_m15.csv`", "break → origin type (BOS or CHoCH)"],
            [f"`{M15_FILE.relative_to(ROOT).as_posix()}`", f"{len(m15):,} M15 candles, {times[0]} to {times[-1]}"],
        ], ["File", "Used for"]), "",
        f"- Layer 1 values of the run: c = {params.c}, g = {params.g}, B = {params.B}, P = {params.P}, E = {params.E}.",
        f"- MAX_HOLD = {params.MAX_HOLD} M15 candle rows from the fill candle, fill included (counted like E).",
        f"- Spread = {params.SPREAD_POINTS} points × {params.POINT} = {spread:.2f} USD. Barriers are moved against "
        "the trade by the spread and rounded to 2 decimals.",
        "- Split by the server date of the confirmation candle: warm-up before 1 Oct 2022, train 1 Oct 2022 to "
        "19 Jul 2025, validation 20 Jul 2025 to 23 Feb 2026, test 24 Feb 2026 to 30 Sep 2026.",
        "- Win rate = wins ÷ filled orders.", "",
        "## Per split", "",
        *table(per, ["Split", "Filled orders", "Wins", "Losses", "TP", "SL", "BOTH", "VERTICAL", "Win rate"]), "",
        "Wins are TP exits plus VERTICAL exits that closed beyond the entry by more than the spread; "
        "losses are SL, BOTH and the other VERTICAL exits.", "",
        "| Split | VERTICAL wins | VERTICAL losses |", "|---|---|---|",
        *[f"| {name} | {int(lab[(lab.split == name) & (lab.exit_reason == VERTICAL)].label.sum())} | "
          f"{int((1 - lab[(lab.split == name) & (lab.exit_reason == VERTICAL)].label).sum())} |" for name in USED],
        "",
        f"## Warm-up orders left out ({len(warm)})", "",
        "Confirmed before 1 Oct 2022. They are in `labels.csv` with split `warm-up` and are not counted above.", "",
        *table(listing(warm), base), "",
        f"## TP on the fill candle ignored ({len(ignored)})", "",
        "The fill candle reached the TP barrier, but the TP may have come before the fill, so it is not counted "
        "(Algorithm 3.6). Each order's final exit is shown.", "",
        *table([[r.order_id, r.split, r.direction, r.fill_time, r.rep_entry, r.rep_tp,
                 r.rep_fill_high if r.direction == "BULLISH" else r.rep_fill_low,
                 r.close_time, r.exit_reason, r.label] for r in ignored.itertuples()],
               ["Order", "Split", "Direction", "Fill", "Entry", "TP", "Fill candle high (long) / low (short)",
                "Close", "Exit", "Label"]), "",
        f"## Trades that close in the next split ({len(nxt)})", "",
        "Confirmed in one split, closed in the next. Reported only; none are dropped.", "",
        *table([[*row[:7], row[7], split_of(row[7]), row[8], row[9]] for row in listing(nxt)],
               base[:8] + ["Close split", "Exit", "Label"]), "",
        f"## Trades cut short by the end of data ({len(cut)})", "",
        f"The data ended before {params.MAX_HOLD} candle rows from the fill, so the vertical barrier is the last "
        "candle of the data.", "",
        *table([row + [r.rep_held] for row, r in zip(listing(cut), cut.itertuples())], base + ["Candles held"]), "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {LABELS.relative_to(ROOT)} and {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
