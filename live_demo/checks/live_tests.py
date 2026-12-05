"""
Unit tests for the live demo, Batch 1 (same approach as before): broker time
to UTC (including both US daylight-saving switch dates and the weeks where the
US and Europe differ), the next M15 close, the closed-candle filter, gap
catch-up and no duplicate processing. No MT5 connection is used.

Run from the repo root with .venv active:
    python -m live_demo.checks.live_tests

Each expected output was worked out by hand and fixed in the plan before the
code was run. Writes live_demo/reports/live_test_report.md; exit code 1 if any fails.
"""

import sys
import traceback
from datetime import datetime, timezone

import pandas as pd

from live_demo import live_params as lp
from live_demo.main import drop_reason, new_candles, next_m15_close
from live_demo.mt5_gateway import closed_only, server_to_utc, utc_to_server

REPORT = lp.REPORT_DIR / "live_test_report.md"
FMT = "%Y-%m-%d %H:%M:%S"


def s2u(text):
    return server_to_utc(datetime.strptime(text, FMT)).strftime("%Y-%m-%d %H:%M UTC")


def u2s(text):
    return utc_to_server(datetime.strptime(text, FMT).replace(tzinfo=timezone.utc)).strftime("%Y-%m-%d %H:%M server")


def nxt(text):
    return next_m15_close(datetime.strptime(text, FMT).replace(tzinfo=timezone.utc)).strftime("%Y-%m-%d %H:%M:%S")


def frame(times):
    return pd.DataFrame({"time": [f"2026-12-03 {t}:00" for t in times]})


def short(df):
    return ", ".join(t[11:16] for t in df["time"]) or "nothing"


def lt11_12():
    fetched = frame(["10:00", "10:15", "10:30", "10:45"])
    first = new_candles(fetched, "2026-12-03 10:00:00")
    again = new_candles(fetched, first["time"].iloc[-1])
    return [("last processed 10:00; fetch 10:00, 10:15, 10:30, 10:45", "10:15, 10:30, 10:45", short(first)),
            ("the same fetch again (last processed now 10:45)", "nothing", short(again))]


TESTS = [
    ("LT-01", "US winter, before the March switch", lambda: [("Fri 2026-03-06 10:00 server", "2026-03-06 08:00 UTC", s2u("2026-03-06 10:00:00"))]),
    ("LT-02", "The US switch day, Sun 8 Mar 2026", lambda: [
        ("08:59 server", "2026-03-08 06:59 UTC", s2u("2026-03-08 08:59:00")),
        ("10:00 server", "2026-03-08 07:00 UTC", s2u("2026-03-08 10:00:00"))]),
    ("LT-03", "US summer", lambda: [("Mon 2026-03-09 10:00 server", "2026-03-09 07:00 UTC", s2u("2026-03-09 10:00:00"))]),
    ("LT-04", "US switched, Europe not yet (a European rule gives 08:00)",
     lambda: [("Fri 2026-03-27 10:00 server", "2026-03-27 07:00 UTC", s2u("2026-03-27 10:00:00"))]),
    ("LT-05", "Europe switched back, US not yet (a European rule gives 08:00)",
     lambda: [("Wed 2026-10-28 10:00 server", "2026-10-28 07:00 UTC", s2u("2026-10-28 10:00:00"))]),
    ("LT-06", "The US switch back, Sun 1 Nov 2026", lambda: [
        ("07:00 server", "2026-11-01 04:00 UTC", s2u("2026-11-01 07:00:00")),
        ("10:00 server", "2026-11-01 08:00 UTC", s2u("2026-11-01 10:00:00"))]),
    ("LT-07", "US winter again", lambda: [("Mon 2026-11-02 10:00 server", "2026-11-02 08:00 UTC", s2u("2026-11-02 10:00:00"))]),
    ("LT-08", "UTC back to server time", lambda: [
        ("2026-03-06 08:00 UTC", "2026-03-06 10:00 server", u2s("2026-03-06 08:00:00")),
        ("2026-03-09 07:00 UTC", "2026-03-09 10:00 server", u2s("2026-03-09 07:00:00")),
        ("2026-11-02 08:00 UTC", "2026-11-02 10:00 server", u2s("2026-11-02 08:00:00"))]),
    ("LT-09", "Next M15 close", lambda: [
        ("10:07:30 UTC", "2026-12-03 10:15:00", nxt("2026-12-03 10:07:30")),
        ("10:15:00 UTC", "2026-12-03 10:30:00", nxt("2026-12-03 10:15:00")),
        ("23:59:59 UTC", "2026-12-04 00:00:00", nxt("2026-12-03 23:59:59"))]),
    ("LT-10", "Closed-candle filter at server time 11:05", lambda: [
        ("candles 10:45 and 11:00", "10:45", short(closed_only(frame(["10:45", "11:00"]), datetime(2026, 12, 3, 11, 5))))]),
    ("LT-11/12", "Gap catch-up and no duplicate processing", lt11_12),
    ("LT-13", "Drop rule: candles outside scheduled trading hours (test early close: 24 Dec 21:00)", lambda: [
        (f"{t} server", exp, drop_reason(t, [("2026-12-24", "21:00")]) or "kept") for t, exp in [
            ("2026-12-01 00:15:00", "daily break 00:00-00:45"),
            ("2026-12-05 10:00:00", "weekend"),
            ("2026-12-24 21:00:00", "at or after the early close 21:00"),
            ("2026-12-24 21:30:00", "at or after the early close 21:00"),
            ("2026-12-24 20:45:00", "kept"),
            ("2026-12-03 23:45:00", "kept")]]),
]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    results = []
    for tid, case, fn in TESTS:
        try:
            checks = [(n, e, a, e == a) for n, e, a in fn()]
        except Exception:                                # noqa: BLE001
            checks = [("crashed", "no crash", traceback.format_exc().strip().splitlines()[-1], False)]
        ok = all(c[3] for c in checks)
        results.append((tid, case, checks, ok))
        print(f"{'PASS' if ok else 'FAIL'}  {tid}  {case}")
        for n, e, a, p in checks:
            if not p:
                print(f"        {n}: expected {e} | actual {a}")
    passed = sum(r[3] for r in results)
    print(f"\n{passed} of {len(results)} tests pass")
    lines = ["# Live demo: Unit Test Report", "",
             "Written by `live_demo/checks/live_tests.py`. Every expected output was worked out by hand and fixed in the plan "
             "before the code was run. No MT5 connection is used.", "",
             f"**Result: {passed} of {len(results)} tests pass.**", "",
             "Server time = New York + 7 (US daylight-saving dates): GMT+3 from 8 Mar to 1 Nov 2026, GMT+2 otherwise.", "",
             "| ID | Case | Check | Expected | Actual | Result |", "|---|---|---|---|---|---|"]
    for tid, case, checks, _ in results:
        for i, (n, e, a, ok) in enumerate(checks):
            lines.append(f"| {tid if i == 0 else ''} | {case if i == 0 else ''} | {n} | {e} | {a} | {'PASS' if ok else '**FAIL**'} |")
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
