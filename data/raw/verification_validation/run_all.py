"""
Run every raw data check and write data/raw/raw_verification_report.md.

Run from the repo root with .venv active:
    python data/raw/verification_validation/run_all.py

Each check also runs on its own (console only, no report), e.g.
    python data/raw/verification_validation/scripts/v2_candle_validity.py

Reference: data/raw/raw_data_verification_steps.md. Read only: nothing in
data/raw/ is changed. Every check always runs, even after a FAIL, so one
run shows every problem. Exit code 1 if any check FAILS.

What the results mean (notes and hand-checks, the points carried forward
to the interim stage, the limitations) is written by hand, once the results are final,
in data/raw/raw_verification_findings.md.

The report carries no run time, so the same raw files always give the same
report.
"""

import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import pandas as pd

from data.raw.verification_validation.scripts import (
    v0_clock, v1_integrity, v2_candle_validity, v3_coverage, v4_missing_candles,
    v4b_calendars, v5_m15_h4_agree, v6_broker_clock, v7_untrusted_columns, v8_dates_line_up,
    v9_values_make_sense, v9b_second_source, v10_spikes_jumps,
)
from data.raw.verification_validation.common import (
    CALENDAR_FILES, DATA_DIR, FILES, FRED_FILES, FXTM_FILE, NOTICE_REVIEW, NOTICE_REVIEW_YAHOO,
    FINDINGS_DOC, REPORT, SECOND_SOURCE_DIR, STEPS_DOC, Result, load_raw, print_result,
)

# In the order of the steps doc. V4b runs before V4 because V4
# judges the data against the calendars V4b checks. Part B (validation) follows
# Part A, with V4b kept up front.
CHECKS = [
    v0_clock,
    v1_integrity,
    v2_candle_validity,
    v3_coverage,
    v4b_calendars,
    v4_missing_candles,
    v5_m15_h4_agree,
    v7_untrusted_columns,
    v8_dates_line_up,
    v6_broker_clock,
    v9_values_make_sense,
    v9b_second_source,
    v10_spikes_jumps,
]


def write_report(results, raw):
    lines = [
        "# Raw data verification and validation report",
        "",
        f"Written by `data/raw/verification_validation/run_all.py`. Rules: `{STEPS_DOC}`. "
        "Read only: no raw file is changed.",
        "",
        f"Raw data: the pull of {raw.symbol_info.get('pulled_at_local')} (Malaysia time). "
        "Every row behind every finding is listed under its check. What the results mean (notes and "
        f"hand-checks, the points carried forward to the interim stage, the limitations): `{FINDINGS_DOC}`.",
        "",
        "## Input files",
        "",
        "| file | rows |",
        "|---|---|",
    ]
    for name in FILES:
        rows = len(raw.symbol_info) if name == "symbol_info" else len(raw.frames[name])
        lines.append(f"| `{raw.rel(name)}` | {rows:,} |")
    for path in [*CALENDAR_FILES.values(), NOTICE_REVIEW, NOTICE_REVIEW_YAHOO, *FRED_FILES.values(),
                 FXTM_FILE]:
        rows = len(pd.read_csv(path, dtype=str))
        lines.append(f"| `{path.relative_to(DATA_DIR).as_posix()}` | {rows:,} |")
    lines += ["", f"Second-source pull record (FRED, FXTM): "
              f"`{(SECOND_SOURCE_DIR / 'SOURCES.md').relative_to(DATA_DIR).as_posix()}`."]

    lines += ["", "## Summary", "",
              "| ID | Check | Type | Status | Result |",
              "|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r.cid} | {r.name} | {r.kind} | **{r.status}** | "
                     f"{'<br>'.join(r.summary)} |")

    for r in results:
        lines += ["", f"## {r.cid}. {r.name}: {r.status}", "", f"Rule: {r.rule}", ""]
        lines += [f"- {s}" for s in r.summary]
        if r.extra_md:
            lines += [""] + r.extra_md
        if r.details:
            lines += ["", "<details><summary>Rows</summary>", ""]
            lines += [f"- {label}: {item}" for label, item in r.details]
            lines += ["", "</details>"]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_check(check, raw):
    """Run one check. A crash becomes a FAIL for that check, so every other check still runs."""
    try:
        return check.run(raw)
    except Exception:                                    # noqa: BLE001
        cid = check.__name__.rsplit(".", 1)[-1].split("_")[0].upper()
        r = Result(cid, check.__name__.rsplit(".", 1)[-1], "-", "the check itself crashed")
        r.fail("the check crashed before it finished; its result is unknown. Traceback below")
        r.list_rows("traceback", traceback.format_exc().splitlines())
        return r


def main():
    raw = load_raw()
    results = [run_check(check, raw) for check in CHECKS]

    print("RAW DATA CHECKS")
    print("=" * 70)
    for r in results:
        print_result(r)
    print("\n" + "=" * 70)
    for r in results:
        print(f"{r.cid:<4} {r.status:<4}  {r.name}")

    write_report(results, raw)
    print(f"\nreport -> {REPORT.relative_to(DATA_DIR.parent).as_posix()}")
    sys.exit(1 if any(r.status == "FAIL" for r in results) else 0)


if __name__ == "__main__":
    main()
