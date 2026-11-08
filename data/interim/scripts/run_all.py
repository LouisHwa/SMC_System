"""
Run every interim (data preparation) process in order, write the cleaned
files to data/interim/data_interim/ and write data/interim/interim_report.md.

Run from the repo root with .venv active:
    python data/interim/scripts/run_all.py

Each process also runs on its own (console only, nothing written), e.g.
    python data/interim/scripts/i2_trim_window.py

Plan: data/interim/interim_plan.md. Findings acted on: data/raw/raw_verification_findings.md.
Nothing in data/raw/ is changed. Each process takes the previous one's
output, so a process that cannot finish stops the run and nothing is written.

I7 re-checks the tables exactly as they are written; if it finds a
problem the files and report are still written, and the exit code is 1.
I8 (i8_write_report.py) writes the report.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from data.interim.scripts import (
    i1_one_clock, i2_trim_window, i3_clean_m15, i4_rebuild_h4, i5_clean_cross_market, i6_join_cross_market,
    i7_check_output, i8_write_report,
)
from data.interim.scripts.common import FRAMES, OUT_FILES, REPORT, load_raw_frames, print_step

# In the order of the plan. Each process needs the one before; I7 checks the
# tables exactly as they are written, and I8 writes the report.
PROCESSES = [
    i1_one_clock,
    i2_trim_window,
    i3_clean_m15,
    i4_rebuild_h4,
    i5_clean_cross_market,
    i6_join_cross_market,
    i7_check_output,
]


def main():
    data = load_raw_frames()
    steps = []
    for process in PROCESSES:
        data, step = process.run(data)
        steps.append(step)

    print("INTERIM PROCESSES")
    print("=" * 70)
    for s in steps:
        print_step(s)

    for name in FRAMES:
        data[name].to_csv(OUT_FILES[name], index=False, lineterminator="\n")
    i8_write_report.write(steps)
    print("\n" + "=" * 70)
    for name in FRAMES:
        print(f"{name:<4} -> {i8_write_report.rel(OUT_FILES[name])} ({len(data[name]):,} rows)")
    print(f"report -> {i8_write_report.rel(REPORT)}")
    problems = sum(s.problems for s in steps)
    if problems:
        print(f"\n{problems} PROBLEM(S) in the checks: see I7 in the report")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
