"""
Tests for the Bi-LSTM features (same approach as the Layer 1, label and
Baseline B tests) and layer2/bilstm_features/bilstm_features_test_report.md.

Run from the repo root with .venv active:
    python layer2/bilstm_features/bilstm_features_tests.py

Each expected output was worked out by hand and fixed in the plan before the
code was run (BF-08b was added before the first run, when BF-08 turned out not
to tell Wilder smoothing from a plain average). An expected output is never
changed to match the code. Exit code 1 if any test fails.

Sequence tests shorten SEQ_DAYS to 2 (3 closes, 2 steps) unless stated. Each
series is a list of (date, available_from, close) with the real timing: SPX at
23:00 and TNX at 22:00 the same day, DXY at 00:00 the next day (server time).
Results are rounded to 4 decimals.
"""

import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from layer2.bilstm_features import normalise
from layer2.bilstm_features.sequence import build_sequence, mismatched_steps
from layer2.bilstm_features.static import DIRECTION, ORIGIN, X2, atr_series, zone_size_atr

REPORT = ROOT / "layer2" / "bilstm_features" / "bilstm_features_test_report.md"


def r4(x):
    return f"{round(x, 4) + 0.0:+.4f}"                   # + 0.0 turns -0.0 into 0.0


def seq_checks(series, confirm_open, n_days, exp_dates, exp_steps, exp_mismatch):
    out = build_sequence(series, confirm_open, n_days)
    if out is None:
        return [("sequence", exp_steps, "no sequence")]
    dates, steps = out
    dates_text = " | ".join(f"{name} " + ", ".join(d[5:] for d in ds) for name, ds in zip(("DXY", "SPX", "TNX"), dates))
    steps_text = "; ".join("(" + ", ".join(r4(v) for v in s) + ")" for s in steps)
    checks = [("steps", exp_steps, steps_text), ("mismatched steps", exp_mismatch, str(mismatched_steps(dates)))]
    return ([("close dates", exp_dates, dates_text)] if exp_dates else []) + checks


def rows(*items):
    """(date, available_from, close) rows; a bare 'MM-DD HH:MM' gets the year 2025."""
    return [(f"2025-{d}", f"2025-{a}:00", c) for d, a, c in items]


# BF-01: confirmation opens Wed 2025-03-05 14:00; the 03-05 closes arrive after it.
BF01_DXY = rows(("02-28", "03-01 00:00", 100.00), ("03-03", "03-04 00:00", 101.00),
                ("03-04", "03-05 00:00", 101.505), ("03-05", "03-06 00:00", 999))
BF01_SPX = rows(("02-28", "02-28 23:00", 5000), ("03-03", "03-03 23:00", 5100),
                ("03-04", "03-04 23:00", 4998), ("03-05", "03-05 23:00", 9999))
BF01_TNX = rows(("02-28", "02-28 22:00", 4.00), ("03-03", "03-03 22:00", 4.10),
                ("03-04", "03-04 22:00", 4.05), ("03-05", "03-05 22:00", 9.99))
BF01 = [BF01_DXY, BF01_SPX, BF01_TNX]
BF01_DATES = "DXY 02-28, 03-03, 03-04 | SPX 02-28, 03-03, 03-04 | TNX 02-28, 03-03, 03-04"
BF01_STEPS = "(+1.0000, +2.0000, +0.1000); (+0.5000, -2.0000, -0.0500)"
# BF-02: confirmation opens Tue 2025-03-04 23:00:00, exactly when SPX's 03-04 close arrives.
BF02 = [rows(("02-27", "02-28 00:00", 100.00), ("02-28", "03-01 00:00", 101.00),
             ("03-03", "03-04 00:00", 102.01), ("03-04", "03-05 00:00", 999)),
        rows(("02-28", "02-28 23:00", 5000), ("03-03", "03-03 23:00", 5100), ("03-04", "03-04 23:00", 5049)),
        rows(("02-28", "02-28 22:00", 4.00), ("03-03", "03-03 22:00", 4.10), ("03-04", "03-04 22:00", 4.30))]
# BF-03: Thu 03-06, Fri 03-07, Mon 03-10; confirmation opens Tue 03-11 10:00.
BF03 = [rows(("03-06", "03-07 00:00", 100), ("03-07", "03-08 00:00", 102), ("03-10", "03-11 00:00", 103.02)),
        rows(("03-06", "03-06 23:00", 5000), ("03-07", "03-07 23:00", 4900), ("03-10", "03-10 23:00", 4949)),
        rows(("03-06", "03-06 22:00", 4.00), ("03-07", "03-07 22:00", 4.20), ("03-10", "03-10 22:00", 4.20))]
# BF-04: SPX has no row on Thu 06-19 (US holiday); confirmation opens Fri 06-20 14:00.
BF04 = [rows(("06-17", "06-18 00:00", 100), ("06-18", "06-19 00:00", 101), ("06-19", "06-20 00:00", 99.99)),
        rows(("06-16", "06-16 23:00", 5000), ("06-17", "06-17 23:00", 5100), ("06-18", "06-18 23:00", 5049)),
        rows(("06-17", "06-17 22:00", 4.00), ("06-18", "06-18 22:00", 4.10), ("06-19", "06-19 22:00", 4.05))]
# BF-05: real-sized values, SEQ_DAYS = 1; confirmation opens Wed 03-05 14:00.
BF05 = [rows(("03-03", "03-04 00:00", 106.75), ("03-04", "03-05 00:00", 106.00)),
        rows(("03-03", "03-03 23:00", 5849.72), ("03-04", "03-04 23:00", 5778.15)),
        rows(("03-03", "03-03 22:00", 4.18), ("03-04", "03-04 22:00", 4.21))]
# BF-06: BF-01 with SPX holding only its 03-03 and 03-04 rows.
BF06 = [BF01_DXY, BF01_SPX[1:3], BF01_TNX]
# BF-06b: BF-01 with every row after the confirmation set to 1, and Thursday rows added.
BF06B = [BF01_DXY[:3] + rows(("03-05", "03-06 00:00", 1), ("03-06", "03-07 00:00", 500)),
         BF01_SPX[:3] + rows(("03-05", "03-05 23:00", 1), ("03-06", "03-06 23:00", 500)),
         BF01_TNX[:3] + rows(("03-05", "03-05 22:00", 1), ("03-06", "03-06 22:00", 5.00))]

FLAT = (105, 110, 100, 105)                              # open, high, low, close: true range 10
K = (105, 112, 100, 106)                                 # candle k: true range 12
BF08 = [FLAT] * 14 + [K]
BF08B = [(105, 120, 100, 105)] + [FLAT] * 13 + [K]       # candle 0 has a true range of 20
BF09 = BF08 + [(105, 200, 50, 105)] * 2


def zone_check(candles, k, expected):
    atr = atr_series([c[1] for c in candles], [c[2] for c in candles], [c[3] for c in candles])
    return [("zone_size_atr", expected, f"{zone_size_atr(candles[k][1], candles[k][2], atr[k]):.4f}")]


TRAIN_ROWS = [
    {"split": "train", "seq": [(1, 0, 0.1), (3, 10, 0.1)], "zone_size_atr": 1.0},
    {"split": "train", "seq": [(5, 20, 0.3), (7, 30, 0.3)], "zone_size_atr": 3.0},
]
BF10_EXPECTED = [("dxy mean, std", "4.0000, 2.2361"), ("spx mean, std", "15.0000, 11.1803"),
                 ("tnx mean, std", "0.2000, 0.1000"), ("zone_size_atr mean, std", "2.0000, 1.0000")]


def fit_checks(rows):
    p = normalise.fit(rows)
    names = ["dxy", "spx", "tnx", "zone_size_atr"]
    return [(label, exp, f"{p[n]['mean']:.4f}, {p[n]['std']:.4f}") for (label, exp), n in zip(BF10_EXPECTED, names)]


def bf11():
    def val(v):
        return {"split": "validation", "seq": [(v[0], v[1], v[2]), (v[3], v[4], v[5])], "zone_size_atr": v[6]}
    added = fit_checks(TRAIN_ROWS + [val((100, -50, 9, 200, 50, 9, 50))])
    changed = fit_checks(TRAIN_ROWS + [val((0, 0, 0, 0, 0, 0, 0))])
    return [(f"with validation rows: {n}", e, a) for n, e, a in added] + \
           [(f"validation values changed: {n}", e, a) for n, e, a in changed]


def bf12():
    p = normalise.fit(TRAIN_ROWS)
    out = normalise.apply({"seq": [(6, 5, 0.4)], "zone_size_atr": 3.0, "direction": 1, "origin": 0, "x2": 1}, p)
    d, s, t = out["seq"][0]
    return [("z dxy, spx, tnx", "+0.8944, -0.8944, +2.0000", f"{r4(d)}, {r4(s)}, {r4(t)}"),
            ("z zone_size_atr", "+1.0000", r4(out["zone_size_atr"])),
            ("direction, origin, x2", "1, 0, 1", f"{out['direction']}, {out['origin']}, {out['x2']}")]


# (id, group, case, input text, function returning [(check, expected, actual)])
TESTS = [
    ("BF-01", "Sequence", "A close that arrives after the confirmation is excluded",
     "Confirmation opens Wed 03-05 14:00. DXY 100.00, 101.00, 101.505, then 999 (03-06 00:00); SPX 5000, 5100, "
     "4998, then 9999 (03-05 23:00); TNX 4.00, 4.10, 4.05, then 9.99 (03-05 22:00)",
     lambda: seq_checks(BF01, "2025-03-05 14:00:00", 2, BF01_DATES, BF01_STEPS, "0")),
    ("BF-02", "Sequence", "A close that arrives exactly at the open is included",
     "Confirmation opens Tue 03-04 23:00:00. DXY 100.00, 101.00, 102.01 (03-04 close not known until 00:00); "
     "SPX 5000, 5100, 5049 (03-04 close at 03-04 23:00); TNX 4.00, 4.10, 4.30",
     lambda: seq_checks(BF02, "2025-03-04 23:00:00", 2,
                        "DXY 02-27, 02-28, 03-03 | SPX 02-28, 03-03, 03-04 | TNX 02-28, 03-03, 03-04",
                        "(+1.0000, +2.0000, +0.1000); (+1.0000, -1.0000, +0.2000)", "2")),
    ("BF-03", "Sequence", "Weekend between two closes",
     "Thu 03-06, Fri 03-07, Mon 03-10; confirmation opens Tue 03-11 10:00. DXY 100, 102, 103.02; "
     "SPX 5000, 4900, 4949; TNX 4.00, 4.20, 4.20",
     lambda: seq_checks(BF03, "2025-03-11 10:00:00", 2,
                        "DXY 03-06, 03-07, 03-10 | SPX 03-06, 03-07, 03-10 | TNX 03-06, 03-07, 03-10",
                        "(+2.0000, -2.0000, +0.2000); (+1.0000, +1.0000, +0.0000)", "0")),
    ("BF-04", "Sequence", "A US holiday where one series has no row",
     "SPX has no row on Thu 06-19; confirmation opens Fri 06-20 14:00. DXY 100, 101, 99.99 (06-17 to 06-19); "
     "SPX 5000, 5100, 5049 (06-16 to 06-18); TNX 4.00, 4.10, 4.05 (06-17 to 06-19)",
     lambda: seq_checks(BF04, "2025-06-20 14:00:00", 2,
                        "DXY 06-17, 06-18, 06-19 | SPX 06-16, 06-17, 06-18 | TNX 06-17, 06-18, 06-19",
                        "(+1.0000, +2.0000, +0.1000); (-1.0000, -1.0000, -0.0500)", "2")),
    ("BF-05", "Sequence", "% change and point change on real-sized values (SEQ_DAYS = 1)",
     "03-03 to 03-04: DXY 106.75 to 106.00, SPX 5849.72 to 5778.15, TNX 4.18 to 4.21; confirmation opens "
     "Wed 03-05 14:00",
     lambda: seq_checks(BF05, "2025-03-05 14:00:00", 1, None, "(-0.7026, -1.2235, +0.0300)", "0")),
    ("BF-06", "Sequence", "Not enough history", "BF-01 with SPX holding only its 03-03 and 03-04 rows",
     lambda: seq_checks(BF06, "2025-03-05 14:00:00", 2, None, "no sequence", None)),
    ("BF-06b", "Sequence", "Look-ahead: rows arriving after the confirmation are changed",
     "BF-01 with every 03-05 row set to 1 and Thursday 03-06 rows (500, 500, 5.00) added",
     lambda: seq_checks(BF06B, "2025-03-05 14:00:00", 2, BF01_DATES, BF01_STEPS, "0")),
    ("BF-07", "Static", "Binary flags", "BULLISH, BEARISH, CHoCH, BOS, UP, DOWN",
     lambda: [("BULLISH", "1", str(DIRECTION["BULLISH"])), ("BEARISH", "0", str(DIRECTION["BEARISH"])),
              ("CHoCH", "1", str(ORIGIN["CHoCH"])), ("BOS", "0", str(ORIGIN["BOS"])),
              ("UP", "1", str(X2["UP"])), ("DOWN", "0", str(X2["DOWN"]))]),
    ("BF-08", "Static", "zone_size_atr by hand",
     "Candles 0-13: 105/110/100/105 (TR 10); k = 14: 105/112/100/106 (TR 12); ATR14(k) = 142/14",
     lambda: zone_check(BF08, 14, "1.1831")),
    ("BF-08b", "Static", "Wilder smoothing, not a plain 14-candle average",
     "As BF-08 but candle 0 is 105/120/100/105 (TR 20); ATR14(k) = 1059/98",
     lambda: zone_check(BF08B, 14, "1.1105")),
    ("BF-09", "Static", "Look-ahead: candles after k leave zone_size_atr unchanged",
     "BF-08 plus candles 15 and 16 at high 200, low 50",
     lambda: zone_check(BF09, 14, "1.1831")),
    ("BF-10", "Normalisation", "Fit by hand: pooled over steps, population std",
     "Train A: dxy 1, 3; spx 0, 10; tnx 0.1, 0.1; zone 1.0. Train B: dxy 5, 7; spx 20, 30; tnx 0.3, 0.3; zone 3.0",
     lambda: fit_checks(TRAIN_ROWS)),
    ("BF-11", "Normalisation", "Validation rows added, then changed: parameters unchanged",
     "BF-10 plus a validation row (dxy 100, 200; spx -50, 50; tnx 9, 9; zone 50), then the same row set to 0",
     bf11),
    ("BF-12", "Normalisation", "Applying the fit; binary features not scaled",
     "BF-10 fit; row dxy 6, spx 5, tnx 0.4, zone 3.0, direction 1, origin 0, x2 1",
     bf12),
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
        "# Layer 2: Bi-LSTM Features Test Report", "",
        "Written by `layer2/bilstm_features/bilstm_features_tests.py`. Bi-LSTM features (Section 3.4.3). Every "
        "expected output was worked out by hand and fixed in the plan before the first run; none was changed to "
        "match the code. BF-08b was added before the first run, because BF-08 cannot tell Wilder smoothing from a "
        "plain 14-candle average (both give 142/14 there).", "",
        f"**Result: {passed} of {len(results)} tests pass.**", "",
        "## Setup", "",
        "- Sequence tests shorten SEQ_DAYS to 2 (3 closes, 2 steps) unless stated. Each series is a list of "
        "closes, each with its date and available_from time: SPX at 23:00 and TNX at 22:00 the same day, DXY at "
        "00:00 the next day (server time, all in 2025). A close is used only when its available_from is at or "
        "before the open of the confirmation candle.",
        "- A step is (DXY %, SPX %, TNX points), oldest first, rounded to 4 decimals. Close dates are shown as "
        "month-day per series. A mismatched step is one whose start and end dates differ between the series.",
        "- Static tests use Layer 1's own `update_atr` (Wilder smoothing). Candles are open/high/low/close.",
        "- Normalisation: population std (divide by n), pooled over every step of every train order.", "",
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
