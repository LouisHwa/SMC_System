"""
Replay test (Batch 2): the test period through the live code, compared with the back-test.

Run from the repo root with .venv active:
    python -m live_demo.checks.replay_test

Section 1: the live code's warm_up() and process() (live_demo/main.py) with the
stored interim data instead of MT5 and Yahoo. Warm-up on one month (23 Jan to
23 Feb 2026), go-live at its last candle, then the test period (24 Feb to
30 Sep 2026) fed one trading day at a time. Every new order gets its A, B and
C decisions from the stored interim DXY, SPX and TNX (with the training
available_from), and Layer 1's fills and final outcomes are tracked. The
filled orders must be the back-test's 35 (labels.csv), with the same P values
(backtest/decisions.csv), B accepting 5 and C 22, and the same outcomes at
8 points (backtest/config_a/trades_8.csv).

Section 2: a live fetch_macro() of July to September 2026 against the stored
interim closes: matches, mismatches and missing rows per series.

Writes live_demo/reports/replay_test_report.md.
"""

import sys
import time
from datetime import datetime

import pandas as pd

from layer2.bilstm_features.normalise import CHANNELS
from live_demo import features
from live_demo import live_params as lp
from live_demo import mt5_gateway as gw
from live_demo.filter import Filters
from live_demo.main import Paper, process, warm_up

DATA = lp.ROOT / "data" / "interim" / "data_interim"
REPORT = lp.REPORT_DIR / "replay_test_report.md"
FMT = "%Y-%m-%d %H:%M:%S"
WARM = ("2026-01-23", "2026-02-23")
TEST = ("2026-02-24", "2026-09-30")
TOL_C = 1e-7       # C's P(win), average and each seed (was 1e-9 in the first run; see the record in the report)


def stored_series():
    out = []
    for c in CHANNELS:
        df = pd.read_csv(DATA / f"{c.upper()}_D1_20220701_20260930.csv", usecols=["Date", "available_from", "Close"])
        out.append(list(df[["Date", "available_from", "Close"]].itertuples(index=False, name=None)))
    return out


def between(df, first, last):
    return df[(df.time >= first) & (df.time < f"{last} 99")].reset_index(drop=True)


def table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    return out + ["| " + " | ".join(str(v) for v in r) + " |" for r in rows] if rows else ["None."]


def replay():
    m15 = pd.read_csv(DATA / "XAUUSD_M15_20220701_20260930.csv", usecols=["time", "open", "high", "low", "close", "tickvol"])
    m15.insert(1, "time_utc", [gw.server_to_utc(datetime.strptime(t, FMT)).strftime(FMT) for t in m15.time])
    events = []
    log = lambda event, message="", **fields: events.append({"event": event, **fields})
    series = stored_series()
    paper = Paper(Filters(), lambda confirm_time: series)
    history, go_live, _ = warm_up(log, between(m15, *WARM))
    test = between(m15, *TEST)
    for _, day in test.groupby(test.time.str[:10], sort=True):
        history = process(history, day.reset_index(drop=True), go_live, log, paper)
    return events, test


def compare(events):
    labels = pd.read_csv(lp.ROOT / "layer2" / "labelling" / "labels.csv")
    labels = labels[labels.split == "test"].copy()
    labels["key"] = labels.k_time + " " + labels.direction
    dec = pd.read_csv(lp.ROOT / "backtest" / "decisions.csv").merge(labels[["order_id", "key"]], on="order_id")
    trades = pd.read_csv(lp.ROOT / "backtest" / "config_a" / "trades_8.csv").merge(labels[["order_id", "key"]], on="order_id")
    by = lambda name: {e["key"]: e for e in events if e["event"] == name}
    fills, decisions, exits = by("layer1_fill"), by("decision"), by("layer1_exit")

    rows, problems, c_diffs = [], [], []
    keys = sorted(set(labels.key) | set(fills))
    for k in keys:
        lab = labels[labels.key == k]
        if lab.empty or k not in fills:
            problems.append(f"{k}: {'filled in the replay only' if lab.empty else 'filled in the back-test only'}")
            continue
        lab = lab.iloc[0]
        d, t = dec[dec.key == k].iloc[0], trades[trades.key == k].iloc[0]
        r, x = decisions.get(k), exits.get(k)
        checks = {
            "fill time": (lab.fill_time, fills[k]["fill_time"]),
            "P(win) B": (str(d.p_b), r and r["p_b"]),
            "decision B": (d.decision_b, r and r["B"]),
            "decision C": (d.decision_c, r and r["C"]),
            "exit": (t.exit_reason.replace("VERTICAL", "max_hold"), x and x["exit"]),
            "label": (int(t.label), x and x["label"]),
            "close time": (t.close_time, x and x["close_time"]),
            "R": (round(t.r_multiple, 4), x and x["r_multiple"]),
        }
        seed_diff = [abs(d[f"p_c_seed_{s}"] - r["p_c_seeds"][s - 1]) for s in range(1, 6)] if r else []
        p_c_ok = r is not None and abs(d.p_c - r["p_c"]) <= TOL_C and max(seed_diff) <= TOL_C
        if r is not None and (abs(d.p_c - r["p_c"]) > 1e-9 or max(seed_diff) > 1e-9):
            c_diffs.append([lab.order_id, k, f"{d.p_c:.10f}", f"{r['p_c']:.10f}", f"{abs(d.p_c - r['p_c']):.3e}",
                            ", ".join(f"seed {s}: {v:.3e}" for s, v in enumerate(seed_diff, 1) if v > 1e-9),
                            d.decision_c, r["C"]])
        bad = [f"{n}: back-test {a}, replay {b}" for n, (a, b) in checks.items() if a != b]
        if not p_c_ok:
            bad.append(f"P(win) C: back-test {d.p_c:.10f}, replay {r['p_c'] if r else None}")
        problems += [f"{k}: {b}" for b in bad]
        rows.append([lab.order_id, k, fills[k]["fill_time"], r["p_b"] if r else "-", f"{r['p_c']:.10f}" if r else "-",
                     f"{d.p_c:.10f}", r["B"] if r else "-", r["C"] if r else "-",
                     f"{x['exit']} {x['label']} {x['r_multiple']:+.2f}" if x else "-", "match" if not bad else "**differs**"])
    filled_keys = set(fills) & set(labels.key)
    accepted = {c: sum(decisions[k][c] == "ACCEPT" for k in filled_keys if k in decisions) for c in ("B", "C")}
    others = sum(1 for k in decisions if k not in fills)
    near = min(((abs(decisions[k]["p_c"] - 1 / 3), decisions[k]["p_c"], k) for k in filled_keys if k in decisions),
               default=None)
    return rows, problems, accepted, others, len(fills), len(decisions), c_diffs, near


def macro_check():
    live = features.fetch_macro("2026-07-01", "2026-10-01")
    stored = stored_series()
    rows, detail = [], []
    for c, lv, st in zip(CHANNELS, live, stored):
        st = {d: (a, v) for d, a, v in st if "2026-07-01" <= d <= "2026-09-30"}
        lv = {d: (a, v) for d, a, v in lv}
        both = sorted(set(st) & set(lv))
        bad = [d for d in both if abs(st[d][1] - lv[d][1]) > 1e-6]
        avail = [d for d in both if st[d][0] != lv[d][0]]
        rows.append([c.upper(), len(st), len(lv), len(both) - len(bad), len(bad), len(set(st) - set(lv)),
                     len(set(lv) - set(st)), len(avail)])
        detail += [f"{c.upper()} {d}: stored close {st[d][1]}, Yahoo {lv[d][1]}" for d in bad[:10]]
        detail += [f"{c.upper()} {d}: stored only" for d in sorted(set(st) - set(lv))]
        detail += [f"{c.upper()} {d}: Yahoo only" for d in sorted(set(lv) - set(st))]
        detail += [f"{c.upper()} {d}: available_from stored {st[d][0]}, live rule {lv[d][0]} (early-close day: usual "
                   "time kept, decision 2)" for d in avail]
    ok = all(r[4] == 0 and r[5] == 0 and r[6] == 0 for r in rows)
    return rows, detail, ok


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    started = time.time()
    events, test = replay()
    runtime = time.time() - started
    rows, problems, accepted, others, n_fills, n_decisions, c_diffs, near = compare(events)
    ok1 = not problems and len(rows) == 35 and accepted == {"B": 5, "C": 22}
    print(f"Replay: {test.time.str[:10].nunique()} days, {n_decisions} decisions, {n_fills} fills, {len(rows)} of the "
          f"back-test's 35 compared, {len(problems)} differences; B accepts {accepted['B']}, C {accepted['C']}; "
          f"{runtime / 60:.1f} min -> {'PASS' if ok1 else 'FAIL'}")
    for p in problems[:20]:
        print("  ", p)
    m_rows, m_detail, ok2 = macro_check()
    print(f"fetch_macro July-September 2026: {'PASS' if ok2 else 'DIFFERENCES'}; {m_rows}")
    for d in m_detail[:20]:
        print("  ", d)

    warm = next(e for e in events if e["event"] == "warm_up_done")
    lines = [
        "# Live demo: Replay Test", "",
        "Written by `live_demo/checks/replay_test.py`. The live code (`warm_up()` and `process()` in "
        "`live_demo/main.py`, with `features.py` and `filter.py`) run on the stored interim data instead of MT5 and "
        "Yahoo, compared with the back-test.", "",
        f"## 1. Test period through the live code: **{'PASS' if ok1 else 'FAIL'}**", "",
        f"- Warm-up: {warm['candles']:,} candles, {warm['first']} to {warm['last']} server (one month); go-live at its "
        f"last candle. Test period: {test.time.str[:10].nunique()} trading days ({TEST[0]} to {TEST[1]}), fed one day "
        f"at a time. Runtime {runtime / 60:.1f} minutes.",
        f"- Decisions made: {n_decisions} (every new tradable order). Fills: {n_fills}. Orders decided that never "
        f"filled: {others} (count only).",
        f"- The back-test's 35 filled orders compared: {len(rows)}. Accepted among them: B {accepted['B']} "
        f"(back-test 5), C {accepted['C']} (back-test 22). Differences: {len(problems)}.", "",
        f"Compared per order: fill time; P(win) of B (exact fraction) and of C (each seed and the average, within "
        f"{TOL_C:g} of `backtest/decisions.csv`, stored to 10 decimals); the B and C decisions; exit, label, close "
        "time and R at 8 points (`backtest/config_a/trades_8.csv`, VERTICAL = max_hold).", "",
        "### Record: C's tolerance", "",
        "The first run used a tolerance of 1e-9 for C's P(win) and differed on 5 orders by 5.96e-9. That is one "
        "32-bit step (2^-25 = 2.98e-8 for values between 0.25 and 0.5) in one seed, divided by the 5 seeds of the "
        "average. It comes from batch versus one-by-one scoring: the back-test scored the 35 orders as one batch, "
        "the live code scores one order at a time, and scoring the back-test's own features one at a time gives "
        "the same 5 differences. No decision changed. The tolerance was then set to 1e-7 for the average and each "
        "seed. Every order of this run whose C value differs from the back-test by more than 1e-9:", "",
        *table(["Order", "Key", "P(win) C, back-test", "P(win) C, replay", "Difference (average)", "Seeds that differ",
                "C, back-test", "C, replay"], c_diffs), "",
        (f"Closest P(win) of C to the 1/3 threshold among the 35: {near[1]:.4f} ({near[2]}), {near[0]:.4f} away."
         if near else ""), "",
        *table(["Order", "Key (k time, direction)", "Fill", "P(win) B", "P(win) C, replay", "P(win) C, back-test",
                "B", "C", "Outcome (exit, label, R)", "Check"], rows), "",
        "Differences:", "", *([f"- {p}" for p in problems] or ["None."]), "",
        f"## 2. fetch_macro() against the stored interim closes, July to September 2026: **{'PASS' if ok2 else 'DIFFERENCES'}**", "",
        "A live Yahoo download (`live_demo/features.py`, `fetch_macro`) of the training tickers, compared with "
        "`data/interim/data_interim/*_D1_20220701_20260930.csv`. A close matches when it is within 1e-6.", "",
        *table(["Series", "Stored rows", "Yahoo rows", "Matches", "Mismatches", "Stored only", "Yahoo only",
                "available_from differs"], m_rows), "",
        "Details:", "", *([f"- {d}" for d in m_detail] or ["None."]), "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    return 0 if ok1 and ok2 else 1


if __name__ == "__main__":
    sys.exit(main())
