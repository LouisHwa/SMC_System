"""
Label tests for Algorithm 3.6 (same approach as the Layer 1 rule tests) and
layer2/labelling/label_test_report.md.

Run from the repo root with .venv active:
    python layer2/labelling/label_tests.py

Each sequence's expected output was worked out by hand from the rule text and
fixed in the plan before the code was run. An expected output is never changed
to match the code. Exit code 1 if any test fails.

Common setup: spread = 8 points = 0.08, MAX_HOLD = 5. The fill candle is
index 0 unless the test says otherwise. Candles are (high, low, close).
  Long:  entry 100.00, SL 98.00, TP 104.00 -> TP at high >= 104.08,
         SL at low <= 98.08, vertical win if close > 100.08.
  Short: entry 100.00, SL 102.00, TP 96.00 -> TP at low <= 95.92,
         SL at high >= 101.92, vertical win if close < 99.92.
"""

import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from layer2.labelling.algo3_6_triple_barrier import BOTH, SL, TP, VERTICAL, label_order

REPORT = ROOT / "layer2" / "labelling" / "label_test_report.md"
SPREAD, MAX_HOLD = 0.08, 5
LONG = ("BULLISH", 100.00, 98.00, 104.00)                # direction, entry, stop-loss, take-profit
SHORT = ("BEARISH", 100.00, 102.00, 96.00)

F = (101.20, 99.90, 100.30)                              # long fill candle
N = (101.00, 99.50, 100.50)                              # long filler
f = (100.10, 98.80, 99.70)                               # short fill candle
n = (100.50, 99.00, 99.50)                               # short filler

# (id, case, order, candles, fill, expected (label, exit, close index, TP on fill ignored, cut short))
TESTS = [
    ("LT-01", "Clean TP, long", LONG, [F, N, (104.50, 100.40, 104.20)], 0, (1, TP, 2, False, False)),
    ("LT-02", "Clean SL, long", LONG, [F, N, (100.20, 97.50, 97.80)], 0, (0, SL, 2, False, False)),
    ("LT-03", "Clean TP, short", SHORT, [f, n, (99.60, 95.50, 95.80)], 0, (1, TP, 2, False, False)),
    ("LT-04", "Clean SL, short", SHORT, [f, n, (102.50, 99.40, 102.20)], 0, (0, SL, 2, False, False)),
    ("LT-05", "TP and SL on one candle", LONG, [F, N, (104.50, 97.50, 101.00)], 0, (0, BOTH, 2, False, False)),
    ("LT-06", "TP on the fill candle is ignored", LONG,
     [(104.50, 99.90, 100.20), N, (100.20, 97.50, 97.80)], 0, (0, SL, 2, True, False)),
    ("LT-07", "SL on the fill candle", LONG, [(100.80, 97.90, 98.50)], 0, (0, SL, 0, False, False)),
    ("LT-08", "Spread makes TP just miss, long", LONG,
     [F, (104.07, 100.40, 103.90), N, N, N], 0, (1, VERTICAL, 4, False, False)),
    ("LT-09", "Spread makes TP just miss, short", SHORT,
     [f, (99.60, 95.93, 96.20), n, n, n], 0, (1, VERTICAL, 4, False, False)),
    ("LT-10", "Spread makes SL just hit, long", LONG, [F, (100.50, 98.05, 98.60)], 0, (0, SL, 1, False, False)),
    ("LT-11", "Spread makes SL just hit, short", SHORT, [f, (101.95, 99.40, 101.50)], 0, (0, SL, 1, False, False)),
    ("LT-12", "Vertical barrier win, long", LONG,
     [F, N, N, N, (100.80, 100.00, 100.10)], 0, (1, VERTICAL, 4, False, False)),
    ("LT-13", "Vertical barrier loss because of the spread, long", LONG,
     [F, N, N, N, (100.80, 100.00, 100.05)], 0, (0, VERTICAL, 4, False, False)),
    ("LT-14", "Vertical barrier win, short", SHORT,
     [f, n, n, n, (100.00, 99.20, 99.90)], 0, (1, VERTICAL, 4, False, False)),
    ("LT-15", "Vertical barrier loss because of the spread, short", SHORT,
     [f, n, n, n, (100.00, 99.20, 99.95)], 0, (0, VERTICAL, 4, False, False)),
    ("LT-16", "Vertical barrier after exactly MAX_HOLD candles, fill included", LONG,
     [F, N, N, N, (100.80, 100.00, 100.05), (105.00, 100.50, 104.50)], 0, (0, VERTICAL, 4, False, False)),
    ("LT-17", "End of data before MAX_HOLD", LONG, [F, N, N], 0, (1, VERTICAL, 2, False, True)),
    ("LT-18", "Candles before the fill are ignored", LONG,
     [(105.00, 97.00, 100.00), F, (104.50, 100.40, 104.20)], 1, (1, TP, 2, False, False)),
    ("LT-19", "High exactly on the TP barrier, long", LONG, [F, (104.08, 100.40, 104.00)], 0, (1, TP, 1, False, False)),
    ("LT-20", "High exactly on the SL barrier, short", SHORT, [f, (101.92, 99.40, 101.50)], 0, (0, SL, 1, False, False)),
]


def show(out):
    label, reason, idx, ignored, cut = out
    extra = [s for s, on in (("TP ignored", ignored), ("cut short", cut)) if on]
    return f"{label}, {reason}, {idx}" + (f"; {', '.join(extra)}" if extra else "")


def candles_text(candles, fill):
    parts = [f"{h:.2f}/{l:.2f}/{c:.2f}" for h, l, c in candles]
    if fill:
        parts[fill] = "**fill** " + parts[fill]
    return ", ".join(parts)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rows = []
    for tid, case, order, candles, fill, expected in TESTS:
        direction, entry, sl, tp = order
        high, low, close = (list(col) for col in zip(*candles))
        try:
            actual = show(label_order(high, low, close, fill, direction, entry, sl, tp, SPREAD, MAX_HOLD))
        except Exception:                                # noqa: BLE001
            actual = "crashed: " + traceback.format_exc().strip().splitlines()[-1]
        ok = actual == show(expected)
        rows.append((tid, case, "Long" if direction == "BULLISH" else "Short",
                     candles_text(candles, fill), show(expected), actual, ok))
        print(f"{'PASS' if ok else 'FAIL'}  {tid}  {case}" + ("" if ok else f"\n        expected {show(expected)}\n        actual   {actual}"))

    passed = sum(r[6] for r in rows)
    print(f"\n{passed} of {len(rows)} tests pass")

    lines = [
        "# Layer 2: Label Test Report", "",
        "Written by `layer2/labelling/label_tests.py`. Algorithm 3.6 (Section 3.4.3). Every expected output was "
        "worked out by hand from the rule text and fixed in the plan before the first run; none was changed to "
        "match the code.", "",
        f"**Result: {passed} of {len(rows)} tests pass.**", "",
        "## Setup", "",
        "- Spread = 8 points = 0.08. MAX_HOLD = 5 (kept short; the rule is the same at 276).",
        "- The fill candle is index 0 unless marked **fill**. Candles are written high/low/close.",
        "- Long: entry 100.00, SL 98.00, TP 104.00. TP at high ≥ 104.08, SL at low ≤ 98.08, "
        "vertical win if close > 100.08.",
        "- Short: entry 100.00, SL 102.00, TP 96.00. TP at low ≤ 95.92, SL at high ≥ 101.92, "
        "vertical win if close < 99.92.",
        "- Output: label, exit reason, close candle index; plus \"TP ignored\" when a TP on the fill candle was "
        "ignored and \"cut short\" when the data ended before MAX_HOLD.", "",
        "## All tests", "",
        "| ID | Case | Order | Candles from the fill | Expected | Actual | Result |",
        "|---|---|---|---|---|---|---|",
    ]
    for tid, case, side, ctext, exp, act, ok in rows:
        lines.append(f"| {tid} | {case} | {side} | {ctext} | {exp} | {act} | {'PASS' if ok else '**FAIL**'} |")
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
