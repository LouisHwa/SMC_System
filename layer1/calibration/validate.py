"""
Compare the hand marks of the second marking window with the code at the
locked c and g (params.py), and write the iteration's report:
validation_first_report.md or validation_second_report.md.

Run from the repo root with .venv active:
    python layer1/calibration/validate.py first
    python layer1/calibration/validate.py second

Nothing is swept or chosen here: the second window plays no part in choosing
c and g (methodology Section 3.3.7). The window is run on its own, M15 only,
and scored with the functions and matching rules of calibrate.py. The first
window is scored the same way, to show both side by side.
The tables list every row. Close pairs share a row to make them easier to
read; only exact matches count towards the score.
ALT_G, the near tie on the first window, is shown for comparison only; it
does not change params.py.
Plan: layer1/layer1_calibration_plan.md.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from layer1.calibration.calibrate import MANUAL, MARKS, WINDOW, detect, load, load_marks, score
from layer1.scripts import params

VALIDATION_WINDOW = MANUAL / "second_manual_M15_validation.csv"
REPORTS = ROOT / "layer1" / "calibration"
ITERATIONS = {                                           # marks, report, order block selection report
    "first": (MANUAL / "second_manual_M15_validation_first_marks.csv", REPORTS / "validation_first_report.md",
              "validation_first_ob_selection_report.md"),
    "second": (MANUAL / "second_manual_M15_validation_second_marks.csv", REPORTS / "validation_second_report.md",
               "validation_second_ob_selection_report.md"),
}
ALT_G = 0.2                                             # near tie with g = 0.4 in calibration_report.md


def compare(window, marks, g=params.g):
    """Score one window at this g: (candles, marked and found breaks and order blocks, two scores)."""
    rows = load(window)
    marked_breaks, marked_obs, problems = load_marks(marks, rows[0][0][:10])
    if problems:
        print("the marks need fixing first:\n  " + "\n  ".join(problems))
        sys.exit(1)
    found_breaks, found_obs = detect(rows, params.c, g)
    return (rows, marked_breaks, marked_obs, found_breaks, found_obs,
            score(params.c, found_breaks, marked_breaks), score(g, found_obs, marked_obs))


def break_rows(rows, marked, found):
    """One row per break, in time order, and the count of each result. A marked and a code break share a
    row on the same candle, or when they are neighbours in time with the same direction."""
    index = {r[0]: i for i, r in enumerate(rows)}
    m, f = {t: (d, y) for t, d, y in marked}, {t: (d, y) for t, d, y in found}
    times = sorted(set(m) | set(f))
    table, counts, i = [], dict(match=0, label=0, earlier=0, later=0, marked=0, code=0), 0
    while i < len(times):
        t = times[i]
        if t in m and t in f:
            same = m[t] == f[t]
            counts["match" if same else "label"] += 1
            direction = m[t][0] if m[t][0] == f[t][0] else f"marked {m[t][0]}, code {f[t][0]}"
            table.append((t, m[t][1], t, f[t][1], direction, "Match" if same else "Same candle, different label"))
            i += 1
            continue
        n = times[i + 1] if i + 1 < len(times) else None
        if n is not None and (t in m) != (n in m) and not (n in m and n in f) \
                and (m.get(t) or f.get(t))[0] == (m.get(n) or f.get(n))[0]:
            tm, tf = (t, n) if t in m else (n, t)
            gap = index[tf] - index[tm]
            word = "earlier" if gap < 0 else "later"
            counts[word] += 1
            note = f"Code {abs(gap)} candle{'' if abs(gap) == 1 else 's'} {word}"
            if m[tm][1] != f[tf][1]:
                note += ", type differs"
            table.append((tm, m[tm][1], tf, f[tf][1], m[tm][0], note))
            i += 2
            continue
        if t in m:
            table.append((t, m[t][1], "", "", m[t][0], "Marked only"))
            counts["marked"] += 1
        else:
            table.append(("", "", t, f[t][1], f[t][0], "Code only"))
            counts["code"] += 1
        i += 1
    return table, counts


def ob_rows(marked, found, marked_breaks, found_breaks):
    """One row per order block, in order of break candle, and the count of each result. A marked and a code
    order block share a row when they have the same break candle or the same candle k."""
    marked_times, found_times = {t for t, _, _ in marked_breaks}, {t for t, _, _ in found_breaks}
    exact = marked & found
    left_m, left_f = set(marked) - exact, set(found) - exact
    table = [(k, b, k, b, d, "Match") for k, d, b in exact]
    counts = dict(match=len(exact), k=0, brk=0, marked=0, code=0)
    for name, label, same in (("k", "Same break, different k", lambda x, y: x[2] == y[2]),
                              ("brk", "Same k, different break candle", lambda x, y: x[:2] == y[:2])):
        for x in sorted(left_m):
            y = next((y for y in sorted(left_f) if same(x, y)), None)
            if y is not None:
                table.append((x[0], x[2], y[0], y[2], x[1], label))
                counts[name] += 1
                left_m, left_f = left_m - {x}, left_f - {y}
    for k, d, b in left_m:
        why = "code has this break, no order block" if b in found_times else "code does not have this break candle"
        table.append((k, b, "", "", d, f"Marked only ({why})"))
        counts["marked"] += 1
    for k, d, b in left_f:
        why = "break marked, no order block marked" if b in marked_times else "this break candle is not marked"
        table.append(("", "", k, b, d, f"Code only ({why})"))
        counts["code"] += 1
    return sorted(table, key=lambda r: (r[1] or r[3], r[0] or r[2])), counts


def score_line(measure, window, s):
    return (f"| {measure} | {window} | {s['found']} | {s['marked']} | {s['matched']} | "
            f"{s['precision']:.3f} | {s['recall']:.3f} | {s['f1']:.3f} |")


def count_lines(results, total):
    lines = ["| Result | Rows | Counts as a match |", "|---|---|---|"]
    lines += [f"| {name} | {n} | {'Yes' if name == 'Match' else 'No'} |" for name, n in results if n or name == "Match"]
    return lines + [f"| **Total rows** | **{total}** | |"]


def row_lines(head, table):
    lines = [f"| # | {head} |", "|---|---|---|---|---|---|---|"]
    return lines + [f"| {i} | " + " | ".join(row) + " |" for i, row in enumerate(table, 1)]


def ob_section(g, o_table, o, n_marked, n_found):
    """The count table and every row of the order blocks at one g."""
    shared = o["match"] + o["k"] + o["brk"]
    if (shared + o["marked"], shared + o["code"]) != (n_marked, n_found):
        raise SystemExit(f"the rows at g = {g} do not add up to the marks and the code's results")
    return [*count_lines((("Match", o["match"]), ("Same break, different k", o["k"]),
                          ("Same k, different break candle", o["brk"]), ("Marked only", o["marked"]),
                          ("Code only", o["code"])), len(o_table)), "",
            f"Marked: {shared} shared + {o['marked']} marked only = {n_marked}. "
            f"Code: {shared} shared + {o['code']} code only = {n_found}.", "",
            f"### Every row at g = {g}", "",
            "Rows are in order of break candle. A marked and a code order block share a row when they have the "
            "same break candle or the same candle k.", "",
            *row_lines("Marked k | Marked break | Code k | Code break | Direction | Result", o_table)]


def g_difference_lines(found, alt_found, marked):
    """Every code order block found at only one of the two g values, and whether it matches a mark."""
    rows = [(k, b, d, f"{params.g} only", "Yes" if (k, d, b) in marked else "No") for k, d, b in found - alt_found]
    rows += [(k, b, d, f"{ALT_G} only", "Yes" if (k, d, b) in marked else "No") for k, d, b in alt_found - found]
    lines = ["| Code k | Code break | Direction | Found at g = | Matches a mark |", "|---|---|---|---|---|"]
    return lines + ["| " + " | ".join(r) + " |" for r in sorted(rows)]


def main(iteration):
    VALIDATION_MARKS, REPORT, selection_report = ITERATIONS[iteration]
    *_, first_breaks, first_obs = compare(WINDOW, MARKS)
    rows, marked_breaks, marked_obs, found_breaks, found_obs, s_breaks, s_obs = compare(VALIDATION_WINDOW, VALIDATION_MARKS)
    first_alt = compare(WINDOW, MARKS, ALT_G)[6]
    alt = compare(VALIDATION_WINDOW, VALIDATION_MARKS, ALT_G)
    alt_found_obs, s_alt = alt[4], alt[6]
    if alt[3] != found_breaks:
        raise SystemExit("the breaks should not depend on g")
    b_table, b = break_rows(rows, marked_breaks, found_breaks)
    o_table, o = ob_rows(marked_obs, found_obs, marked_breaks, found_breaks)
    alt_table, alt_counts = ob_rows(marked_obs, alt_found_obs, marked_breaks, found_breaks)
    shared = b["match"] + b["label"] + b["earlier"] + b["later"]

    # Every mark and every code result must land in exactly one row (the order blocks are checked in ob_section).
    if (shared + b["marked"], shared + b["code"]) != (len(marked_breaks), len(found_breaks)):
        raise SystemExit("the rows do not add up to the marks and the code's results")

    print(f"window {rows[0][0]} to {rows[-1][0]} ({len(rows):,} M15 candles); "
          f"marks: {len(marked_breaks)} breaks, {len(marked_obs)} order blocks")
    print(f"c = {params.c}: break F1 {s_breaks['f1']:.3f}; order block F1: g = {params.g} {s_obs['f1']:.3f}, "
          f"g = {ALT_G} {s_alt['f1']:.3f}")

    lines = [f"# Layer 1: Validation Report, {iteration.capitalize()} Iteration", "",
             f"Written by `layer1/calibration/validate.py {iteration}`. Plan: `layer1/layer1_calibration_plan.md`. "
             "Methodology Section 3.3.7.", "",
             f"- **Window:** `{VALIDATION_WINDOW.relative_to(ROOT).as_posix()}`, {rows[0][0]} to {rows[-1][0]} "
             f"({len(rows):,} M15 candles), run on its own, M15 only.",
             f"- **Marks:** `{VALIDATION_MARKS.relative_to(ROOT).as_posix()}`, {len(marked_breaks)} breaks and "
             f"{len(marked_obs)} order blocks.",
             *(["- **Changes from the first iteration:** `validation_iteration_difference_report.md`."]
               if iteration == "second" else []),
             f"- **Values:** c = {params.c}, g = {params.g}, fixed from calibration. Nothing is swept or chosen here. "
             f"Other values: P = {params.P}, B = {params.B}, E = {params.E} (params.py).",
             f"- **Also shown:** g = {ALT_G}, for comparison only, because it was a near tie on the first window "
             f"(F1 {first_alt['f1']:.3f} against {first_obs['f1']:.3f}). `params.py` stays at g = {params.g}.",
             "- **Method:** the same functions as `calibrate.py` (`load_marks`, `detect`, `score`). A break matches "
             "when the break candle, direction and type are the same; an order block when candle k and its break "
             "candle are the same.", "",
             "## Calibration and validation scores", "",
             "| Measure | Window | Found | Marked | Matched | Precision | Recall | F1 |",
             "|---|---|---|---|---|---|---|---|",
             score_line("Breaks (any g)", "First (calibration)", first_breaks),
             score_line("Breaks (any g)", "Second (validation)", s_breaks),
             score_line(f"Order blocks, g = {params.g}", "First (calibration)", first_obs),
             score_line(f"Order blocks, g = {params.g}", "Second (validation)", s_obs),
             score_line(f"Order blocks, g = {ALT_G}", "First (calibration)", first_alt),
             score_line(f"Order blocks, g = {ALT_G}", "Second (validation)", s_alt), "",
             f"The breaks are the same at both g values, because g only affects order blocks (c = {params.c}).", "",
             f"## g = {params.g} and g = {ALT_G}: what changes on the second window", "",
             "Every code order block found at only one of the two values.", "",
             *g_difference_lines(found_obs, alt_found_obs, marked_obs), "",
             "## Breaks: how the marks and the code compare", "",
             *count_lines((("Match", b["match"]), ("Same candle, different label", b["label"]),
                           ("Same direction, code earlier", b["earlier"]), ("Same direction, code later", b["later"]),
                           ("Marked only", b["marked"]), ("Code only", b["code"])), len(b_table)), "",
             f"Marked: {shared} shared + {b['marked']} marked only = {len(marked_breaks)}. "
             f"Code: {shared} shared + {b['code']} code only = {len(found_breaks)}.", "",
             "## Breaks: every row", "",
             "Rows are in time order. A marked break and a code break share a row when they are neighbours in time "
             "with the same direction. This only makes the table easier to read; the score uses exact matches.", "",
             *row_lines("Marked candle | Marked type | Code candle | Code type | Direction | Result", b_table), "",
             f"## Order blocks at g = {params.g}: how the marks and the code compare", "",
             f"`{selection_report}` explains each choice at g = {params.g}.", "",
             *ob_section(params.g, o_table, o, len(marked_obs), len(found_obs)), "",
             f"## Order blocks at g = {ALT_G}: how the marks and the code compare", "",
             *ob_section(ALT_G, alt_table, alt_counts, len(marked_obs), len(alt_found_obs))]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"report -> {REPORT.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main(sys.argv[1])
