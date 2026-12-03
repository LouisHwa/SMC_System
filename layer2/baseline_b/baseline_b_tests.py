"""
Tests for Baseline B (same approach as the Layer 1 and label tests) and
layer2/baseline_b/baseline_b_test_report.md.

Run from the repo root with .venv active:
    python layer2/baseline_b/baseline_b_tests.py

Each expected output was worked out by hand and fixed in the plan before the
code was run. An expected output is never changed to match the code. Exit
code 1 if any test fails.

X2 tests use a 3-candle window so the sums can be checked by eye; the rule is
the same at VOL_MA = 20. Naive Bayes tests use alpha = 1 and threshold 1/3.
"""

import sys
import traceback
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from layer2.baseline_b.features import x1, x2
from layer2.baseline_b.naive_bayes import decide, fit, measures, p_win

REPORT = ROOT / "layer2" / "baseline_b" / "baseline_b_test_report.md"
ALPHA, THRESHOLD, N = 1, Fraction(1, 3), 3


def show_x2(out):
    return "no X2" if out is None else f"{out[0]:.2f}, {out[1]:.2f}, {out[2]}"


def nb_checks(rows, cases):
    model = fit(rows, ALPHA)
    out = []
    for a, b, expected in cases:
        p = p_win(model, a, b)
        out.append((f"{a}, {b}", expected, f"{p}, {decide(p, THRESHOLD)}"))
    return out


# Dataset 1: 2 wins, 2 losses (prior 1/2 each).
DATA1 = [("BULLISH_BOS", "UP", 1), ("BULLISH_BOS", "UP", 1),
         ("BULLISH_BOS", "DOWN", 0), ("BEARISH_BOS", "UP", 0)]
# Dataset 2: 1 win, 3 losses (prior 1/4 and 3/4).
DATA2 = [("BULLISH_BOS", "UP", 1),
         ("BULLISH_BOS", "UP", 0), ("BEARISH_BOS", "DOWN", 0), ("BEARISH_BOS", "DOWN", 0)]


def data_text(rows):
    return "; ".join(f"{a} {b} {'win' if y else 'loss'}" for a, b, y in rows)


def bb13():
    m = measures([(Fraction(3, 5), 1), (Fraction(3, 5), 0), (Fraction(2, 5), 1), (Fraction(1, 5), 0)], THRESHOLD)
    exp = {"accepted": "3", "rejected": "1", "accepted_win_rate": "2/3", "overall_win_rate": "1/2",
           "precision": "2/3", "recall": "1", "f1": "4/5", "auroc": "5/8"}
    return [(k, v, str(m[k])) for k, v in exp.items()]


# (id, group, case, input text, function returning [(check, expected, actual)])
TESTS = [
    ("BB-01", "X1", "Bullish BOS", "BULLISH, BOS", lambda: [("X1", "BULLISH_BOS", x1("BULLISH", "BOS"))]),
    ("BB-02", "X1", "Bearish BOS", "BEARISH, BOS", lambda: [("X1", "BEARISH_BOS", x1("BEARISH", "BOS"))]),
    ("BB-03", "X1", "Bullish CHoCH", "BULLISH, CHoCH", lambda: [("X1", "BULLISH_CHOCH", x1("BULLISH", "CHoCH"))]),
    ("BB-04", "X1", "Bearish CHoCH", "BEARISH, CHoCH", lambda: [("X1", "BEARISH_CHOCH", x1("BEARISH", "CHoCH"))]),
    ("BB-05", "X2", "Average rising", "tickvol 10, 10, 10, 20, 20, 20; move start 2, break 5",
     lambda: [("ma_start, ma_break, X2", "10.00, 20.00, UP", show_x2(x2([10, 10, 10, 20, 20, 20], 2, 5, N)))]),
    ("BB-06", "X2", "Average falling", "tickvol 20, 20, 20, 10, 10, 10; move start 2, break 5",
     lambda: [("ma_start, ma_break, X2", "20.00, 10.00, DOWN", show_x2(x2([20, 20, 20, 10, 10, 10], 2, 5, N)))]),
    ("BB-07", "X2", "Exactly equal is DOWN", "tickvol 10, 20, 30, 30, 20, 10; move start 2, break 5",
     lambda: [("ma_start, ma_break, X2", "20.00, 20.00, DOWN", show_x2(x2([10, 20, 30, 30, 20, 10], 2, 5, N)))]),
    ("BB-08", "X2", "Move-start candle included", "tickvol 1, 1, 1, 30, 10, 10, 10; move start 3, break 6",
     lambda: [("ma_start, ma_break, X2", "10.67, 10.00, DOWN", show_x2(x2([1, 1, 1, 30, 10, 10, 10], 3, 6, N)))]),
    ("BB-09", "X2", "Break candle included", "tickvol 10, 10, 10, 1, 1, 40; move start 2, break 5",
     lambda: [("ma_start, ma_break, X2", "10.00, 14.00, UP", show_x2(x2([10, 10, 10, 1, 1, 40], 2, 5, N)))]),
    ("BB-10", "X2", "Not enough history", "tickvol 10, 10, 10, 20; move start 1, break 3",
     lambda: [("ma_start, ma_break, X2", "no X2", show_x2(x2([10, 10, 10, 20], 1, 3, N)))]),
    ("BB-11", "Naive Bayes", "Dataset 1, all 8 combinations; zero-order combinations and P(win) exactly 1/3",
     data_text(DATA1), lambda: nb_checks(DATA1, [
         ("BULLISH_BOS", "UP", "9/13, ACCEPT"), ("BULLISH_BOS", "DOWN", "3/7, ACCEPT"),
         ("BEARISH_BOS", "UP", "3/7, ACCEPT"), ("BEARISH_BOS", "DOWN", "1/5, REJECT"),
         ("BULLISH_CHOCH", "UP", "3/5, ACCEPT"), ("BULLISH_CHOCH", "DOWN", "1/3, ACCEPT"),
         ("BEARISH_CHOCH", "UP", "3/5, ACCEPT"), ("BEARISH_CHOCH", "DOWN", "1/3, ACCEPT")])),
    ("BB-12", "Naive Bayes", "Dataset 2, unequal prior; one zero-order combination",
     data_text(DATA2), lambda: nb_checks(DATA2, [
         ("BULLISH_BOS", "UP", "7/16, ACCEPT"), ("BEARISH_BOS", "DOWN", "7/88, REJECT"),
         ("BEARISH_CHOCH", "DOWN", "7/34, REJECT")])),
    ("BB-13", "Measures", "Validation measures with a tied score",
     "(3/5, win), (3/5, loss), (2/5, win), (1/5, loss); threshold 1/3", bb13),
]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    results = []
    for tid, group, case, text, fn in TESTS:
        try:
            checks = [(name, exp, act, exp == act) for name, exp, act in fn()]
        except Exception:                                # noqa: BLE001
            checks = [("crashed", "no crash", traceback.format_exc().strip().splitlines()[-1], False)]
        ok = all(c[3] for c in checks)
        results.append((tid, group, case, text, checks, ok))
        print(f"{'PASS' if ok else 'FAIL'}  {tid}  {case}")
        for name, exp, act, passed in checks:
            if not passed:
                print(f"        {name}: expected {exp} | actual {act}")
    passed = sum(r[5] for r in results)
    print(f"\n{passed} of {len(results)} tests pass")

    lines = [
        "# Layer 2: Baseline B Test Report", "",
        "Written by `layer2/baseline_b/baseline_b_tests.py`. Baseline B (Section 3.5.2). Every expected output "
        "was worked out by hand and fixed in the plan before the first run; none was changed to match the code.", "",
        f"**Result: {passed} of {len(results)} tests pass.**", "",
        "## Setup", "",
        "- X2 tests use a 3-candle window so the sums can be checked by eye (the rule is the same at VOL_MA = 20). "
        "Rows are counted from 0; both windows end at, and include, their candle.",
        "- Naive Bayes: alpha = 1, threshold 1/3, P(win) as an exact fraction. With W wins, L losses and "
        "N = W + L: P(x | win) = W/N × (n_x1 + 1)/(W + 4) × (n_x2 + 1)/(W + 2), the same for losses, and "
        "P(win) = P(x | win) / (P(x | win) + P(x | loss)).",
        "- Measures: a positive is a win, a predicted positive is an accepted order; AUROC counts a tied "
        "(win, loss) pair as half.", "",
        "## Summary", "",
        "| ID | Group | Case | Result |", "|---|---|---|---|",
        *[f"| {tid} | {group} | {case} | {'PASS' if ok else '**FAIL**'} |" for tid, group, case, _, _, ok in results],
        "", "## All checks", "",
        "| ID | Input | Check | Expected | Actual | Result |", "|---|---|---|---|---|---|",
    ]
    for tid, _, _, text, checks, _ in results:
        for i, (name, exp, act, ok) in enumerate(checks):
            lines.append(f"| {tid if i == 0 else ''} | {text if i == 0 else ''} | {name} | {exp} | {act} | "
                         f"{'PASS' if ok else '**FAIL**'} |")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
