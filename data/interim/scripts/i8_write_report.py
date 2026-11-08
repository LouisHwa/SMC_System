"""
I8. Write the interim report

Called by run_all.py once the cleaned files are written; it writes
data/interim/interim_report.md and nothing else.

The report starts with the link between the V&V findings and the interim
processes (points 1-12), then lists the input and output files, and shows
each process: what the V&V found, what was done, and every row changed. It
carries no run time, so the same inputs always give the same report.
"""

from pathlib import Path

import pandas as pd

from data.interim.scripts.common import (
    CALENDAR_FILES, DATA_DIR, FILES, FINDINGS_DOC, FRAMES, OUT_FILES, PLAN_DOC, POINTS, RAW_REPORT, REPORT,
    STEPS_DOC,
)


def rel(path):
    return Path(path).relative_to(DATA_DIR).as_posix()


def write(steps):
    ran = {s.pid for s in steps}
    lines = [
        "# Interim (data preparation) report",
        "",
        f"Written by `data/interim/scripts/run_all.py` (I8). Plan: `{PLAN_DOC}`. Findings acted on: "
        f"`{FINDINGS_DOC}`, with every row in `{RAW_REPORT}` (rules in `{STEPS_DOC}`). Nothing in `data/raw/` is changed.",
        "",
        f"Processes run: {', '.join(s.pid for s in steps)}, then I8 (this report). Every row a process changed "
        "or dropped is listed under it.",
        "",
        "## From V&V to interim",
        "",
        "Each point carried forward from the V&V (section 2 of the findings file), the check that found it, and the "
        "interim process that handles it.",
        "",
        "| Point | V&V finding | Found by | Interim process | Status |",
        "|---|---|---|---|---|",
    ]
    for point, finding, check, process in POINTS:
        pids = [p.strip() for p in process.split(",")]
        if process == "none":
            status = "no cleaning needed"
        elif not all(p.startswith("I") for p in pids):
            status = "not in this stage"
        elif all(p in ran for p in pids):
            status = "**done**"
        else:
            status = "planned"
        lines.append(f"| {point} | {finding} | {check} | {process} | {status} |")

    lines += ["", "## Input files", "", "| file | rows |", "|---|---|"]
    for name in FRAMES:
        rows = len(pd.read_csv(FILES[name], dtype=str))
        lines.append(f"| `{rel(FILES[name])}` | {rows:,} |")
    for path in CALENDAR_FILES.values():
        rows = len(pd.read_csv(path, dtype=str))
        lines.append(f"| `{rel(path)}` | {rows:,} |")

    lines += ["", "## Output files", "", "| file | rows | columns |", "|---|---|---|"]
    for name in FRAMES:
        df = pd.read_csv(OUT_FILES[name], dtype=str)
        lines.append(f"| `{rel(OUT_FILES[name])}` | {len(df):,} | {', '.join(df.columns)} |")

    lines += ["", "## Summary", "", "| ID | Process | Done | Result |", "|---|---|---|---|"]
    for s in steps:
        lines.append(f"| {s.pid} | {s.name} | {s.done} | {'<br>'.join(s.summary)} |")

    for s in steps:
        lines += ["", f"## {s.pid}. {s.name}", "", "From the V&V:", ""]
        lines += [f"- {f}" for f in s.from_vv]
        lines += ["", f"Done: {s.done}", "", "Result:", ""]
        lines += [f"- {x}" for x in s.summary]
        if s.details:
            lines += ["", "<details><summary>Rows</summary>", ""]
            lines += [f"- {label}: {item}" for label, item in s.details]
            lines += ["", "</details>"]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
