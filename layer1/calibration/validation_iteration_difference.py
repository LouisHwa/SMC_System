"""
Compare the first and second iteration of hand marks on the second window, and
write layer1/calibration/validation_iteration_difference_report.md: the scores,
every mark that changed and the rule behind it, the cause of each order block
mismatch of the first iteration, and the break differences that remain.

Run from the repo root with .venv active:
    python layer1/calibration/validation_iteration_difference.py

Each mark is checked with the O1 to O5 checks of ob_selection_report.py and
the levels of a replay at c = params.c, so a cause comes from the rule, not
from whether the code agrees. The tables list every row.
Plan: layer1/layer1_calibration_plan.md.
"""

import copy
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from layer1.calibration.calibrate import detect, load, load_marks
from layer1.calibration.ob_selection_report import check, short
from layer1.calibration.validate import ALT_G, ITERATIONS, REPORTS, VALIDATION_WINDOW, break_rows, ob_rows, score
from layer1.scripts import params
from layer1.scripts.algo3_1_atr_swings import BULLISH, FORMING, Timeframe
from layer1.scripts.algo3_2_structure import on_candle_close
from layer1.scripts.main import run

REPORT = REPORTS / "validation_iteration_difference_report.md"
MARKED_ERROR = "Marking error, corrected"
GAP = "Marked gap below G"
UNMARKED = "Valid order block not marked"
BREAK = "Break on a different candle"
NEXT = {MARKED_ERROR: "Corrected", GAP: "Remains", UNMARKED: "Remains", BREAK: "Remains"}


def replay(rows):
    """M15 at the chosen c, with the SH, SL and ATR each candle saw before it closed."""
    tf, state = Timeframe("M15"), {}
    for row in rows:
        state[row[0]] = (copy.copy(tf.SH), copy.copy(tf.SL), tf.atr[-1] if tf.atr else None)
        on_candle_close(tf, row, params.c, params.P)
    return tf, state


def past_level(row, direction, state):
    """(level, its status, how far the close is past it, the same in ATR). Negative = the close did not pass."""
    sh, sl, atr = state[row[0]]
    level = sh if direction == BULLISH else sl
    past = row[4] - level.value if direction == BULLISH else level.value - row[4]
    return level.value, level.status, past, past / atr


def break_line(row, direction, state, tf):
    """One changed break mark against S3, S7 and S8."""
    level, status, past, in_atr = past_level(row, direction, state)
    name = "SH" if direction == BULLISH else "SL"
    if past < 0:
        rule = f"The close does not pass {name}: not a break (S3)"
    elif status == FORMING:
        earlier = max(tf.time[b["index"]] for b in tf.breaks if tf.time[b["index"]] < row[0])
        rule = (f"Not a rule error: the old {name} is first closed past by C at {short(earlier)}; "
                "this mark waits for a clearer close")
    else:
        rule = f"The first close past {name} by at least C (S3)"
    return (f"{short(row[0])} {direction.lower()} | {row[4]:.2f} | {name} {level:.2f} | {in_atr:+.2f} × ATR | {rule}")


def ob_check(k_time, direction, break_time, tf, ob, index):
    """A marked k against O1 to O5 on the code break that holds it: (result, largest gap in ATR, code break)."""
    breaks = {b["index"]: b for b in tf.breaks}
    k, b = index[k_time], index.get(break_time)
    if not (b in breaks and breaks[b]["direction"] == direction):
        b = next((i for i, x in breaks.items() if x["direction"] == direction and x["type"] != "FIRST"
                  and x["move_start"] <= k < i), None)
    if b is None:
        return "no code break holds this candle", None, None
    zone = next((z for z in ob.zones if z.break_index == b), None)
    last = zone.confirm if zone is not None else min(b + 1, len(tf.close) - 1)
    used = {z.k for z in ob.zones if z.break_index < b}
    cells, result, passed = check(tf, k, breaks[b], last, used)
    if passed:
        result = ("passes O1 to O5" if zone is not None and zone.k == k else
                  f"passes O1 to O4, but {short(tf.time[zone.k])} also passes and is earlier (O5)")
    gap = float(cells[6]) if cells[6] not in ("", "none") else None
    return result, gap, b


def cause(row, first_obs, second_obs, second_times, tf, ob, index):
    """The cause of one mismatch row of the first iteration, and its evidence."""
    mk, mb, ck, cb, d, _ = row
    if mk:
        result, gap, b = ob_check(mk, d, mb, tf, ob, index)
        if (mk, d, mb) not in second_obs:
            if ck == mk:
                return MARKED_ERROR, f"k is right; the marked break {short(mb)} is a wick (S3), see the break table"
            return MARKED_ERROR, f"marked k: {result}"
        if gap is None or gap < params.g:
            lower = round(gap - 0.01, 2)                 # the printed gap is rounded, so test just below it
            k_set = {k for k, _, _ in detect(load(VALIDATION_WINDOW), params.c, lower)[1]}
            return GAP, (f"largest gap {gap:.2f} × ATR, below g = {params.g}; "
                         f"{'code chooses this k' if mk in k_set else 'code does not choose this k'} at g = {lower}")
        return BREAK, f"same k; marked break {short(mb)}, code break {short(cb)}"
    if cb in second_times:
        result, gap, _ = ob_check(ck, d, cb, tf, ob, index)
        return UNMARKED, f"code k: {result}, gap {gap:.2f} × ATR"
    return BREAK, f"code break {short(cb)} is not marked in either iteration"


def score_row(name, a, b):
    return (f"| {name} | {a['found']} | {a['marked']} | {a['matched']} | {a['f1']:.3f} | "
            f"{b['found']} | {b['marked']} | {b['matched']} | {b['f1']:.3f} | {b['f1'] - a['f1']:+.3f} |")


def main():
    rows = load(VALIDATION_WINDOW)
    first_day = rows[0][0][:10]
    index = {r[0]: i for i, r in enumerate(rows)}
    by_time = {r[0]: r for r in rows}
    first_breaks, first_obs, _ = load_marks(ITERATIONS["first"][0], first_day)
    second_breaks, second_obs, _ = load_marks(ITERATIONS["second"][0], first_day)
    found_breaks, found_obs = detect(rows, params.c, params.g)
    _, alt_obs = detect(rows, params.c, ALT_G)
    tf, state = replay(rows)
    p = SimpleNamespace(**{k: getattr(params, k) for k in ("P", "B", "E", "SL_BUFFER", "RR_RATIO", "POINT")},
                        c=params.c, g=params.g)
    tf_run, _, ob, _, _ = run(rows, [], p)
    second_times = {t for t, _, _ in second_breaks}

    first_rows, _ = ob_rows(first_obs, found_obs, first_breaks, found_breaks)
    mismatches = [r for r in first_rows if r[5] != "Match"]
    causes = [cause(r, first_obs, second_obs, second_times, tf_run, ob, index) for r in mismatches]
    counts = {name: sum(c[0] == name for c in causes) for name in (MARKED_ERROR, UNMARKED, GAP, BREAK)}
    if sum(counts.values()) != len(mismatches):
        raise SystemExit("every mismatch must have one cause")

    lines = ["# Layer 1: Validation Marks, First and Second Iteration", "",
             "Written by `layer1/calibration/validation_iteration_difference.py`. Scores: "
             "`validation_first_report.md`, `validation_second_report.md`.", "",
             f"- **Window:** the second window, at c = {params.c}, g = {params.g}, B = {params.B}, P = {params.P}. "
             "The code and its values are the same in both iterations; only the marks differ.",
             "- **First iteration:** marked without the code's output, so it is the blind result.",
             "- **Second iteration:** the first marks re-checked against rules S1 to S8 and O1 to O5, after the first "
             "score and after the code's marks for this window were available. It is not blind.", "",
             "## Scores", "",
             "| Measure | First: found | Marked | Matched | F1 | Second: found | Marked | Matched | F1 | F1 change |",
             "|---|---|---|---|---|---|---|---|---|---|",
             score_row("Breaks (any g)", score(params.c, found_breaks, first_breaks),
                       score(params.c, found_breaks, second_breaks)),
             score_row(f"Order blocks, g = {params.g}", score(params.g, found_obs, first_obs),
                       score(params.g, found_obs, second_obs)),
             score_row(f"Order blocks, g = {ALT_G} (comparison only)", score(ALT_G, alt_obs, first_obs),
                       score(ALT_G, alt_obs, second_obs)), "",
             "## Order block marks that changed", "",
             "| Break | First: k | Second: k | The first mark against the rules | The second mark against the rules |",
             "|---|---|---|---|---|"]
    changed = sorted(first_obs - second_obs, key=lambda x: x[2])
    added = set(second_obs - first_obs)
    for k, d, b in changed:
        new = next((n for n in sorted(added) if n[1] == d and (n[2] == b or n[0] == k)), None)
        old_result = ob_check(k, d, b, tf_run, ob, index)[0]
        if new is not None:
            added.discard(new)
            new_result = ob_check(new[0], d, new[2], tf_run, ob, index)[0]
        else:
            new_result = "mark removed; no candle of this move passes O1 to O5"
        brk = short(b) if new is None or new[2] == b else f"{short(b)} → {short(new[2])}"
        old_text = old_result if new is None or new[0] != k else f"k unchanged; {short(b)} is not a break (see below)"
        lines.append(f"| {brk} {d.lower()} | {short(k)} | {short(new[0]) if new else 'removed'} | {old_text} | {new_result} |")
    if added:
        raise SystemExit(f"new order block marks not paired: {sorted(added)}")

    lines += ["", "## Break marks that changed", "",
              "| Iteration | Candle | Close | Level before the candle | Close past the level | Against S3, S7, S8 |",
              "|---|---|---|---|---|---|"]
    for name, marks in (("First (removed)", first_breaks - second_breaks), ("Second (added)", second_breaks - first_breaks)):
        for t, d, _ in sorted(marks):
            lines.append(f"| {name} | {break_line(by_time[t], d, state, tf)} |")

    lines += ["", "## Causes of the first iteration's order block mismatches", "",
              f"The first iteration has {len(first_rows)} order block rows at g = {params.g}: "
              f"{len(first_rows) - len(mismatches)} match and {len(mismatches)} do not.", "",
              "| Cause | Rows | After the second iteration |", "|---|---|---|"]
    lines += [f"| {name} | {n} | {NEXT[name]} |" for name, n in counts.items()]
    lines += [f"| **Total** | **{len(mismatches)}** | |", "",
              "## Every mismatch", "",
              "| # | Marked k | Marked break | Code k | Code break | Direction | Cause | Evidence |",
              "|---|---|---|---|---|---|---|---|"]
    ordered = sorted(zip(mismatches, causes), key=lambda x: list(counts).index(x[1][0]))
    for i, (r, (name, evidence)) in enumerate(ordered, 1):
        cells = [short(x) if x else "" for x in r[:4]]
        lines.append(f"| {i} | " + " | ".join(cells) + f" | {r[4].lower()} | {name} | {evidence} |")

    table, _ = break_rows(rows, second_breaks, found_breaks)
    lines += ["", "## Break differences left in the second iteration", "",
              "The close of the code's break candle against its level. The code breaks when the close is past the "
              f"level by at least C = {params.c} × ATR.", "",
              "| # | Marked candle | Code candle | Direction | Code's close past the level | Result |",
              "|---|---|---|---|---|---|"]
    left = [r for r in table if r[5] != "Match"]
    for i, (mt, _, ct, _, d, result) in enumerate(left, 1):
        _, _, _, in_atr = past_level(by_time[ct], d, state)
        lines.append(f"| {i} | {short(mt) if mt else ''} | {short(ct)} | {d.lower()} | {in_atr:+.2f} × ATR | {result} |")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("causes:", counts)
    print(f"break differences left: {len(left)}")
    print(f"report -> {REPORT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
