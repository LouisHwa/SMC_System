"""
Calibrate c and g (methodology Section 3.3.1) against the hand marks of the
first marking window, and write layer1/calibration/calibration_report.md.

Run from the repo root with .venv active, once the window is marked:
    python layer1/calibration/calibrate.py

Layer 1 runs on the window on its own (its first day sets SH and SL), M15
only: the H4 bias decides which zones get an order, not which breaks or order
blocks exist. c is swept first (g = 0) against the marked breaks, then g with
c fixed against the marked order blocks; each value is 0 to 1.0 in steps of
0.1, and the best F1 wins (on a tie, the smaller value).
A break matches when the break candle, direction and type are the same; an
order block when candle k and its break candle are the same. The type of a
marked break follows from the order of the marks (S5, S6): the first is
FIRST, then BOS if it has the direction of the one before, CHoCH if not.
The chosen values are written into params.py by hand after review.
Plan: layer1/layer1_calibration_plan.md.
"""

import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd

from layer1.scripts import params
from layer1.scripts.main import load, run

MANUAL = ROOT / "layer1" / "manual"
WINDOW = MANUAL / "first_manual_M15_calibration.csv"
MARKS = MANUAL / "first_manual_M15_calibration_marks.csv"
REPORT = ROOT / "layer1" / "calibration" / "calibration_report.md"
VALUES = [round(0.1 * i, 1) for i in range(11)]


def load_marks(path, first_day):
    """(breaks, order blocks) as sets of (time, direction, type) and (k time, direction, break time),
    and the problems that make the marks unusable."""
    df = pd.read_csv(path, dtype=str, keep_default_na=False).sort_values("time")
    breaks, problems = {}, []
    for time, direction in df[df.type == "BREAK"][["time", "direction"]].itertuples(index=False):
        if time.startswith(first_day):
            problems.append(f"break {time}: on the first day, which only sets SH and SL (S4)")
        prev = list(breaks.values())[-1] if breaks else None
        breaks[time] = (direction, "FIRST" if prev is None else "BOS" if direction == prev[0] else "CHoCH")
    obs, linked = set(), set()
    for time, direction, break_time in df[df.type == "OB"][["time", "direction", "break_time"]].itertuples(index=False):
        brk = breaks.get(break_time)
        if brk is None or brk[0] != direction or break_time <= time:
            problems.append(f"OB {time}: break_time {break_time or '(empty)'} is not a later {direction} break")
        elif brk[1] == "FIRST":
            problems.append(f"OB {time}: linked to the First break, which has no order block")
        elif break_time in linked:
            problems.append(f"OB {time}: break {break_time} already has an order block")
        linked.add(break_time)
        obs.add((time, direction, break_time))
    return {(t, d, ty) for t, (d, ty) in breaks.items()}, obs, problems


def detect(rows, c, g):
    """Layer 1 on the window with these c and g: the M15 breaks and order blocks, keyed like the marks."""
    p = SimpleNamespace(**{k: getattr(params, k) for k in ("P", "B", "E", "SL_BUFFER", "RR_RATIO", "POINT")}, c=c, g=g)
    m15, _, ob, _, _ = run(rows, [], p)
    breaks = {(m15.time[b["index"]], b["direction"], b["type"]) for b in m15.breaks}
    obs = {(m15.time[z.k], z.direction, m15.time[z.break_index]) for z in ob.zones}
    return breaks, obs


def score(value, found, marked):
    matched = len(found & marked)
    precision = matched / len(found) if found else 0.0
    recall = matched / len(marked) if marked else 0.0
    f1 = 2 * precision * recall / (precision + recall) if matched else 0.0
    return {"value": value, "found": len(found), "marked": len(marked), "matched": matched,
            "precision": precision, "recall": recall, "f1": f1}


def best(table):
    """Highest F1; the table runs from the smallest value, so a tie keeps the smaller one."""
    return max(table, key=lambda r: r["f1"])          # max returns the first of equal maxima


def table_lines(name, table, chosen):
    lines = [f"| {name} | Found | Marked | Matched | Precision | Recall | F1 |", "|---|---|---|---|---|---|---|"]
    for r in table:
        mark = " (chosen)" if r["value"] == chosen else ""
        lines.append(f"| {r['value']}{mark} | {r['found']} | {r['marked']} | {r['matched']} | "
                     f"{r['precision']:.3f} | {r['recall']:.3f} | {r['f1']:.3f} |")
    return lines


def unmatched_lines(title, found, marked, cols):
    head = "| Side | " + " | ".join(cols) + " |"
    lines = [f"### {title}", "", head, "|---|" + "---|" * len(cols)]
    rows = [("found, not marked", key) for key in found - marked] + [("marked, not found", key) for key in marked - found]
    for side, key in sorted(rows, key=lambda r: r[1][0]):
        lines.append(f"| {side} | " + " | ".join(key) + " |")
    if not rows:
        lines.append("| none | " + " | ".join([""] * len(cols)) + " |")
    return lines


def main():
    if not MARKS.exists():
        print(f"no marks yet: {MARKS.relative_to(ROOT).as_posix()} (export it from mark_tool.html)")
        sys.exit(1)
    rows = load(WINDOW)
    marked_breaks, marked_obs, problems = load_marks(MARKS, rows[0][0][:10])
    if problems:
        print("the marks need fixing first:\n  " + "\n  ".join(problems))
        sys.exit(1)

    c_table = [score(c, detect(rows, c, 0.0)[0], marked_breaks) for c in VALUES]
    c = best(c_table)["value"]
    runs = {g: detect(rows, c, g) for g in VALUES}
    g_table = [score(g, runs[g][1], marked_obs) for g in VALUES]
    g = best(g_table)["value"]
    found_breaks, found_obs = runs[g]

    print(f"window {rows[0][0]} to {rows[-1][0]} ({len(rows):,} M15 candles); "
          f"marks: {len(marked_breaks)} breaks, {len(marked_obs)} order blocks")
    print(f"chosen c = {c} (F1 {best(c_table)['f1']:.3f}), g = {g} (F1 {best(g_table)['f1']:.3f})")

    lines = ["# Layer 1: Calibration Report", "",
             "Written by `layer1/calibration/calibrate.py`. Plan: `layer1/layer1_calibration_plan.md`. "
             "Methodology Section 3.3.1.", "",
             f"- **Window:** `{WINDOW.relative_to(ROOT).as_posix()}`, {rows[0][0]} to {rows[-1][0]} "
             f"({len(rows):,} M15 candles), run on its own, M15 only.",
             f"- **Marks:** `{MARKS.relative_to(ROOT).as_posix()}`, {len(marked_breaks)} breaks and "
             f"{len(marked_obs)} order blocks.",
             f"- **Other values:** P = {params.P}, B = {params.B}, E = {params.E} (params.py).", "",
             f"**Chosen: c = {c}, g = {g}.**", "",
             "## c (g = 0), against the marked breaks", "", *table_lines("c", c_table, c), "",
             f"## g (c = {c}), against the marked order blocks", "", *table_lines("g", g_table, g), "",
             f"## Unmatched at c = {c}, g = {g}", "",
             *unmatched_lines("Breaks", found_breaks, marked_breaks, ["Break candle", "Direction", "Type"]), "",
             *unmatched_lines("Order blocks", found_obs, marked_obs, ["Candle k", "Direction", "Break candle"])]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"report -> {REPORT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
