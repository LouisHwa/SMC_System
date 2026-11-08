"""
Run every rule test (methodology Section 3.3.7, first check) and write
layer1/ruletest/ruletest_report.md.

Run from the repo root with .venv active:
    python layer1/ruletest/run_ruletests.py

Each sequence's expected output was worked out by hand from the rule text
before the first run (plan: layer1/layer1_ruletest_plan.md). A sequence
passes when every check's actual output equals its expected output; the code
passes only when every sequence does. Exit code 1 if any fails.
"""

import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from layer1.ruletest import rt_order_blocks, rt_orders, rt_structure

REPORT = ROOT / "layer1" / "ruletest" / "ruletest_report.md"
# (group, algorithms, rules, module)
GROUPS = [
    ("Structure", "3.1, 3.2", "S1 to S8", rt_structure),
    ("Order blocks", "3.3", "O1 to O5", rt_order_blocks),
    ("Zones and orders", "3.3 to 3.5", "O6, Section 3.3.5", rt_orders),
]


def run_test(fn):
    """[(check, expected, actual, passed)]; a crash is one failed check."""
    try:
        return [(name, exp, got, exp == got) for name, exp, got in fn()]
    except Exception:                                    # noqa: BLE001
        return [("the sequence crashed", "no crash", traceback.format_exc().strip().splitlines()[-1], False)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")             # the ★ of the edge cases
    results = []
    for group, algorithms, _, module in GROUPS:
        title = f"{group} (Algorithm{'s' if ',' in algorithms or 'to' in algorithms else ''} {algorithms})"
        for tid, rule, scenario, fn in module.TESTS:
            checks = run_test(fn)
            note = getattr(module, "NOTES", {}).get(tid, "")
            results.append((title, tid, rule, scenario, checks, note))

    failed = [r for r in results if not all(c[3] for c in r[4])]
    for _, tid, rule, _, checks, _ in results:
        ok = all(c[3] for c in checks)
        print(f"{'PASS' if ok else 'FAIL'}  {tid:<10} {rule}")
        for name, exp, got, passed in checks:
            if not passed:
                print(f"        {name}\n          expected {exp}\n          actual   {got}")
    print(f"\n{len(results) - len(failed)} of {len(results)} sequences pass")

    lines = ["# Layer 1: Rule Test Report", "",
             "Written by `layer1/ruletest/run_ruletests.py`. Plan: `layer1/layer1_ruletest_plan.md`. Methodology "
             "Section 3.3.7, first check: every expected output was worked out by hand from the rule text before "
             "the first run. Candle indices: day 1 is 0 to 13, day-2 candle #n is 13 + n.", "",
             f"**Result: {len(results) - len(failed)} of {len(results)} sequences pass.**", "",
             "## Summary", "",
             "| Group | Algorithms | Rules | Sequences | Passed |", "|---|---|---|---|---|"]
    for group, algorithms, rules, _ in GROUPS:
        rows = [r for r in results if r[0].startswith(group + " (")]
        passed = sum(all(c[3] for c in r[4]) for r in rows)
        lines.append(f"| {group} | {algorithms} | {rules} | {len(rows)} | {passed} |")
    lines += [f"| **Total** | | | **{len(results)}** | **{len(results) - len(failed)}** |", "",
              "## All sequences", "",
              "| ID | Rule | Scenario | Result |", "|---|---|---|---|"]
    for _, tid, rule, scenario, checks, _ in results:
        lines.append(f"| {tid} | {rule} | {scenario} | {'PASS' if all(c[3] for c in checks) else '**FAIL**'} |")
    current = None
    for title, tid, rule, scenario, checks, note in results:
        if title != current:
            lines += ["", f"## {title}"]
            current = title
        lines += ["", f"### {tid} ({rule}): {'PASS' if all(c[3] for c in checks) else 'FAIL'}", "",
                  scenario, "", "| Check | Expected | Actual | Result |", "|---|---|---|---|"]
        lines += [f"| {name} | `{exp}` | `{got}` | {'PASS' if passed else '**FAIL**'} |"
                  for name, exp, got, passed in checks]
        if note:
            lines += ["", f"Note: {note}"]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"report -> {REPORT.relative_to(ROOT).as_posix()}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
