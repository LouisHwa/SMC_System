"""
Explain the order block choice behind a comparison with the hand marks, and
write the report: layer1/calibration/ob_selection_report.md for the first
window (calibration), validation_first_ob_selection_report.md and
validation_second_ob_selection_report.md for the two iterations of marks on
the second window.

Run from the repo root with .venv active:
    python layer1/calibration/ob_selection_report.py
    python layer1/calibration/ob_selection_report.py validation_first
    python layer1/calibration/ob_selection_report.py validation_second

Layer 1 runs on the window at the chosen c and g, as in calibrate.py.
For each break with an order block on either side (the code's or the hand
marks), every opposing candle of the move, and the marked k, is checked
against O1 to O5 in the order select-ob uses: inside the move, opposing, not
used before, a gap (pattern A, then B, where k+2 must also push away from k)
of at least G = g x ATR(k), untouched from the candle that completes the gap
(k+2 for A, k+3 for B) to the confirmation candle. The earliest candle that passes is the
order block. The report's choice is checked against the code's zones, so the
two cannot differ.
"""

import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd

from layer1.calibration.calibrate import MANUAL, MARKS, WINDOW, load
from layer1.scripts import params
from layer1.scripts.algo3_1_atr_swings import BULLISH
from layer1.scripts.algo3_3_order_blocks import is_opposing, is_push
from layer1.scripts.main import run

C, G_MULT = 0.2, 0.4                                     # chosen by calibrate.py (calibration_report.md)
REPORTS = ROOT / "layer1" / "calibration"
RUNS = {                                                 # window, marks, report, title, command, report explained
    "calibration": (WINDOW, MARKS, REPORTS / "ob_selection_report.md", "Order Block Selection Report",
                    "layer1/calibration/ob_selection_report.py", "calibration_report.md"),
    "validation_first": (MANUAL / "second_manual_M15_validation.csv",
                         MANUAL / "second_manual_M15_validation_first_marks.csv",
                         REPORTS / "validation_first_ob_selection_report.md",
                         "Validation Order Block Selection Report, First Iteration",
                         "layer1/calibration/ob_selection_report.py validation_first", "validation_first_report.md"),
    "validation_second": (MANUAL / "second_manual_M15_validation.csv",
                          MANUAL / "second_manual_M15_validation_second_marks.csv",
                          REPORTS / "validation_second_ob_selection_report.md",
                          "Validation Order Block Selection Report, Second Iteration",
                          "layer1/calibration/ob_selection_report.py validation_second", "validation_second_report.md"),
}


def short(t):
    return t[5:16]                                       # "2023-05-30 10:15:00" -> "05-30 10:15"


def gap_check(tf, k, d, pattern, last, G):
    """O1 for one pattern: (text, passed, gap, completion candle z)."""
    first, z, middles = (k, k + 2, (k + 1,)) if pattern == "A" else (k + 1, k + 3, (k + 1, k + 2))
    if z > last:
        return "not closed by confirmation", False, None, z
    if any(is_opposing(tf, m, d) for m in middles):
        return f"{'k+1' if pattern == 'A' else 'k+1 or k+2'} also opposing", False, None, z
    gap = tf.low[z] - tf.high[first] if d == BULLISH else tf.low[first] - tf.high[z]
    if pattern == "B" and not is_push(tf, k, d):
        return f"{gap:.2f}, but k+2 does not push ✗", False, None, z
    ok = gap > 0 and gap >= G
    return f"{gap:.2f} {'≥' if ok else '<'} {G:.2f} {'✓' if ok else '✗'}", ok, gap, z


def first_touch(tf, k, d, start, last):
    """O4: the first candle from start (the completion candle) to last that touches candle k, or None."""
    for n in range(start, last + 1):
        if (d == BULLISH and tf.low[n] <= tf.high[k]) or (d != BULLISH and tf.high[n] >= tf.low[k]):
            return n
    return None


def check(tf, k, brk, last, used):
    """One candle against O3, O1, O5, O4 in select-ob's order: (row cells, result, passed)."""
    d = brk["direction"]
    atr = tf.atr[k]
    G = G_MULT * atr if atr is not None else None
    cells = [short(tf.time[k]), f"{tf.open[k]:.2f} / {tf.high[k]:.2f} / {tf.low[k]:.2f} / {tf.close[k]:.2f}"]
    if k < brk["move_start"]:
        return cells + ["", "", "", "", "", ""], "before the move start (O3)", False
    if not is_opposing(tf, k, d):
        return cells + ["no", "", "", "", "", ""], "not an opposing candle (O1)", False
    a_text, a_ok, a_gap, a_z = gap_check(tf, k, d, "A", last, G)
    b_text, b_ok, b_gap, b_z = gap_check(tf, k, d, "B", last, G)
    best = max([g for g in (a_gap, b_gap) if g is not None and g > 0], default=None)
    g_max = f"{best / atr:.2f}" if best is not None else "none"
    touch = None
    if a_ok or b_ok:                                     # checked from the completion candle of the pattern used
        touch = first_touch(tf, k, d, a_z if a_ok else b_z, last)
        touch_text = "yes" if touch is None else f"touched at {short(tf.time[touch])}"
    else:
        touch_text = ""
    rng = tf.high[k] - tf.low[k]
    share = abs(tf.close[k] - tf.open[k]) / rng if rng else 0.0
    cells += ["yes", f"{share:.0%}", a_text, b_text, g_max, touch_text]
    if k in used:
        return cells, "already chosen for an earlier break (O5)", False
    if abs(tf.close[k] - tf.open[k]) < params.B * rng:
        return cells, f"body below B = {params.B:.0%} (O1)", False
    if not (a_ok or b_ok):
        return cells, "no qualifying gap (O1)", False
    if touch is not None:
        return cells, "touched before confirmation (O4)", False
    return cells, f"passes: pattern {'A' if a_ok else 'B'}", True


def section(tf, brk, marked, zone, used):
    """The candidate table of one code break. marked: [(k index, marked break time)]."""
    b, d = brk["index"], brk["direction"]
    # The confirmation candle, or with no order block the last try: one candle after the break.
    last = zone.confirm if zone is not None else min(b + 1, len(tf.close) - 1)
    level, start = brk["level_index"], brk["move_start"]
    word = "lowest low" if d == BULLISH else "highest high"
    price = tf.low[start] if d == BULLISH else tf.high[start]
    side = "SH" if d == BULLISH else "SL"
    lines = [f"### {short(tf.time[b])} {d.lower()} {brk['type']}", "",
             f"- **Broken level:** {side} {brk['level']:.2f}, set by {short(tf.time[level])}.",
             f"- **Move start (O3):** the {word} from {short(tf.time[level + 1])} to the break candle: "
             f"{price:.2f} at {short(tf.time[start])}. The move is {b - start} candles before the break.",
             f"- **Gap search ends at:** {short(tf.time[last])} "
             f"({'the break candle' if last == b else 'the candle after the break'}).",
             f"- **Code's order block:** {short(tf.time[zone.k]) + ' (pattern ' + zone.pattern + ')' if zone else 'none'}.",
             f"- **Your order block:** " + (", ".join(f"{short(tf.time[k])} (your break {short(t)})" for k, t in marked)
                                            if marked else "none") + ".", "",
             "| Candle | O / H / L / C | Opposing | Body | Gap A | Gap B | Passes up to g | Untouched | Result |",
             "|---|---|---|---|---|---|---|---|---|"]
    chosen = None
    rows = sorted({k for k in range(start, b) if is_opposing(tf, k, d)} | {k for k, _ in marked})
    for k in rows:
        cells, result, ok = check(tf, k, brk, last, used)
        if ok and chosen is None and k >= start:
            chosen, result = k, f"**chosen** ({result[8:]})"
        elif ok:
            result = "passes, but a candle before it was chosen"
        tags = (" ★" if zone is not None and k == zone.k else "") + (" ◆" if k in {m for m, _ in marked} else "")
        lines.append(f"| {cells[0]}{tags} | " + " | ".join(cells[1:]) + f" | {result} |")
    if (chosen is None) != (zone is None) or (zone is not None and chosen != zone.k):
        raise SystemExit(f"report and code disagree at break {tf.time[b]}")
    return lines


def main(name="calibration"):
    window, marks_file, report, title, command, explained = RUNS[name]
    rows = load(window)
    p = SimpleNamespace(**{k: getattr(params, k) for k in ("P", "B", "E", "SL_BUFFER", "RR_RATIO", "POINT")},
                        c=C, g=G_MULT)
    tf, _, ob, _, _ = run(rows, [], p)
    idx = {t: i for i, t in enumerate(tf.time)}
    breaks = {b["index"]: b for b in tf.breaks}
    zone_of = {z.break_index: z for z in ob.zones}
    marks = pd.read_csv(marks_file, dtype=str, keep_default_na=False)

    # Each marked order block goes to the code break with its break candle, or else to the code break of the
    # same direction whose move holds its k.
    marked_at, notes, summary = {}, [], []
    for t, d, bt in marks[marks.type == "OB"][["time", "direction", "break_time"]].itertuples(index=False):
        k, b = idx[t], idx.get(bt)
        if b in breaks and breaks[b]["direction"] == d:
            target = b
        else:
            target = next((i for i, x in breaks.items() if x["direction"] == d and x["type"] != "FIRST"
                           and x["move_start"] <= k < i), None)
            notes.append(f"Your break {short(bt)} ({d.lower()}) is not a code break. "
                         + (f"Your k {short(t)} lies in the move of the code break {short(tf.time[target])}, "
                            "shown below." if target is not None else
                            f"No code break of that direction has {short(t)} in its move."))
        if target is not None:
            marked_at.setdefault(target, []).append((k, bt))
        else:
            summary.append((k, f"{short(bt)} {d.lower()} (yours only)", short(t), "none", "no code break"))

    lines_sections = []
    for b in sorted(set(zone_of) | set(marked_at)):
        brk, zone, marked = breaks[b], zone_of.get(b), marked_at.get(b, [])
        used = {z.k for z in ob.zones if z.break_index < b}
        lines_sections += section(tf, brk, marked, zone, used) + [""]
        mine = ", ".join(short(tf.time[k]) for k, _ in marked) or "none"
        code = short(tf.time[zone.k]) if zone else "none"
        same = zone is not None and any(k == zone.k and idx.get(t) == b for k, t in marked)
        result = ("✓ match" if same else "code only" if not marked else "yours only" if not zone else
                  "same k, your break differs" if any(k == zone.k for k, _ in marked) else "different k")
        summary.append((b, f"{short(tf.time[b])} {brk['direction'].lower()} {brk['type']}", mine, code, result))

    lines = [f"# Layer 1: {title}", "",
             f"Written by `{command}`. It explains the order blocks behind "
             f"`{explained}`.", "",
             f"- **Window:** `{window.relative_to(ROOT).as_posix()}`, run on its own, M15 only.",
             f"- **Values:** c = {C}, g = {G_MULT} (chosen by calibration), B = {params.B}, P = {params.P}.",
             f"- **Marks:** `{marks_file.relative_to(ROOT).as_posix()}`.", "",
             "## How a candle is checked", "",
             "Each break's move runs from its move start to the candle before the break (O3). The candles are "
             "checked from the earliest, and the first that passes every step is the order block (O5):", "",
             "1. **Opposing (O1):** a bearish candle for a bullish break, a bullish candle for a bearish break.",
             "2. **Not used (O5):** a candle already chosen for an earlier break is skipped.",
             "3. **Body (O1):** the body, |close − open|, is at least B × (high − low) of candle k. The Body column "
             "gives the body as a share of the range.",
             "4. **Gap (O1):** pattern A from k to k+2, then pattern B from k+1 to k+3. The candles in between "
             "must not be opposing, and the gap must be above 0 and at least G = g × ATR(k). For a bullish break "
             "gap A = low(k+2) − high(k); for a bearish one, low(k) − high(k+2). Pattern B also needs k+2 to push "
             "away from k: for a bullish break it closes above high(k) and its low is not below low(k+1); for a "
             "bearish one it closes below low(k) and its high is not above high(k+1). The gap must complete by "
             "the break candle, or one candle after it if none completes by then.",
             "5. **Untouched (O4):** no candle from the one that completes the gap (k+2 for A, k+3 for B) to the "
             "confirmation candle reaches candle k (a low at or below its high for a bullish break, a high at or "
             "above its low for a bearish one). The candles inside the gap are exempt. This is checked only "
             "when a gap qualifies.", "",
             "**Passes up to g** is the largest gap of the two patterns divided by ATR(k): the candle meets the "
             "gap rule for any g up to that value. Only opposing candles are listed, plus your k. "
             "★ = the code's order block, ◆ = yours. Times are server time (MM-DD HH:MM).", "",
             "## Summary", "",
             "| Break (code) | Your k | Code's k | Result |", "|---|---|---|---|"]
    lines += [f"| {r[1]} | {r[2]} | {r[3]} | {r[4]} |" for r in sorted(summary)]
    if notes:
        lines += ["", "Marked breaks the code does not have:", ""] + [f"- {n}" for n in notes]
    lines += ["", "## Each break", ""] + lines_sections
    report.write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(summary)} breaks explained -> {report.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "calibration")
