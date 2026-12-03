"""
Hand-worked tests for the back-test (same approach as before), run before the
real run; writes backtest/reports/backtest_test_report.md.

Run from the repo root with .venv active:
    python backtest/backtest_tests.py

Each expected output was worked out by hand and fixed in the plan before the
code was run (BT-02b was added before the first run, for a trade that closes
on its own fill candle). An expected output is never changed to match the code.
All data here is made up; the test split is not read. Exit code 1 if any fails.
"""

import math
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backtest.decisions import b_table, decide_c
from backtest.metrics import expectancy, max_drawdown, profit_factor, sharpe, test_years, total_return, win_rate
from backtest.significance import bootstrap, compare, z_test
from backtest.simulate import outcome, r_multiple, simulate
from layer2.bilstm.filter import average

REPORT = ROOT / "backtest" / "reports" / "backtest_test_report.md"


def trade(oid, fill, close, r, label=None):
    return {"order_id": oid, "fill_time": f"2026-03-02 {fill}:00", "close_time": f"2026-03-02 {close}:00",
            "r_multiple": r, "label": (1 if r > 0 else 0) if label is None else label}


def money(values):
    return ", ".join(f"{v:.2f}" for v in values)


def sim_checks(trades, exp_risks, exp_equity):
    rows, equity = simulate(trades)
    risks = [r["risk"] for r in sorted(rows, key=lambda r: r["order_id"])]
    return [("risk per trade (by order)", exp_risks, money(risks)),
            ("equity curve", exp_equity, money(v for _, v in equity))]


def bt03():
    s = 0.08
    show = lambda r: f"{r:.2f} R, {r * 100:+.2f}"
    return [("long, close 101.00", "0.46 R, +46.00", show(r_multiple("VERTICAL", "BULLISH", 100, 98, 101.00, s))),
            ("long, close 99.90", "-0.09 R, -9.00", show(r_multiple("VERTICAL", "BULLISH", 100, 98, 99.90, s))),
            ("short, close 99.00", "0.46 R, +46.00", show(r_multiple("VERTICAL", "BEARISH", 100, 102, 99.00, s)))]


def bt04():
    candles = [(101.20, 99.90, 100.30), (104.10, 100.40, 103.90), (100.20, 97.50, 97.80)]
    h, l, c = (list(x) for x in zip(*candles))
    show = lambda o: f"{o[0]}, {o[1]}, {o[2]}"
    return [("spread 8", "1, TP, 1", show(outcome(h, l, c, 0, "BULLISH", 100, 98, 104, 8))),
            ("spread 16", "0, SL, 2", show(outcome(h, l, c, 0, "BULLISH", 100, 98, 104, 16)))]


FIVE = [trade(1, "01:00", "02:00", 2), trade(2, "03:00", "04:00", -1), trade(3, "05:00", "06:00", 2),
        trade(4, "07:00", "08:00", -1), trade(5, "09:00", "10:00", -1)]


def bt05():
    rows, equity = simulate(FIVE)
    return [("equity curve", "10000.00, 10200.00, 10098.00, 10299.96, 10196.96, 10094.99", money(v for _, v in equity)),
            ("maximum drawdown", "0.0199", f"{max_drawdown(equity):.4f}"),
            ("profit factor", "1.3094", f"{profit_factor(rows):.4f}"),
            ("expectancy", "0.2000", f"{expectancy(rows):.4f}"),
            ("total return", "0.9499%", f"{total_return(equity) * 100:.4f}%"),
            ("win rate", "0.4000", f"{win_rate(rows):.4f}")]


def bt06():
    return [("years", "0.6000", f"{test_years():.4f}"),
            ("Sharpe", "0.8607", f"{sharpe([0.02, -0.01, -0.01, 0.02], 0.6):.4f}")]


def bt07():
    z = z_test(6, 10, 3, 10)
    show = f"z {z[0]:.4f}, p {z[1]:.4f}, {'significant' if z[1] < 0.025 else 'not significant'}"
    return [("6 of 10 against 3 of 10", "z 1.3484, p 0.1775, not significant", show),
            ("0 of 5 against 0 of 5", "n/a", "n/a" if z_test(0, 5, 0, 5) is None else "defined")]


SIX = [{"order_id": i, "fill_time": f"2026-03-0{d} 01:00:00", "close_time": f"2026-03-0{d} 03:00:00",
        "r_multiple": r, "label": 1 if r > 0 else 0}
       for i, d, r in [(1, 2, 2.0), (2, 3, -1.0), (3, 4, 0.46), (4, 5, -0.09), (5, 6, 2.0), (6, 9, -1.0)]]
ACCEPTED = {"A": {1, 2, 3, 4, 5, 6}, "B": {1, 3, 5}, "C": {1, 2, 4, 5}}


def sharpe_measure(rows, equity):
    return {"sharpe": sharpe([r["r_multiple"] * 0.01 for r in rows], 0.6)}


def bt08():
    run = lambda seed, record=None: compare(bootstrap(SIX, ACCEPTED, sharpe_measure, 50, seed, record),
                                            "C", "A", "sharpe", 0.025)["interval"]
    record = []
    a, b, c = run(1, record), run(1), run(2)
    by_round = {}
    for r, cfg, ids in record:
        by_round.setdefault(r, {})[cfg] = ids
    shared = all(d["B"] == [i for i in d["A"] if i in ACCEPTED["B"]] and d["C"] == [i for i in d["A"] if i in ACCEPTED["C"]]
                 and len(d["A"]) == len(SIX) for d in by_round.values())
    return [("seed 1 twice", "identical interval", "identical interval" if a == b else f"{a} vs {b}"),
            ("seed 1 against seed 2", "different", "different" if a != c else "identical"),
            ("A, B and C in each round", "same draw in every round", "same draw in every round" if shared else "not shared")]


def bt09():
    pf = lambda rows, equity: {"profit_factor": profit_factor(rows)}
    res = compare(bootstrap(SIX, {"A": ACCEPTED["A"], "C": {1}}, pf, 50, 1), "C", "A", "profit_factor", 0.025)
    return [("profit factor, C accepts one +2R order", "left out 50 of 50, interval n/a",
             f"left out {res['left_out']} of {res['rounds']}, interval {'n/a' if res['interval'] is None else res['interval']}")]


def bt10():
    table = b_table(ROOT)
    show_b = lambda k: f"{table[k][0]}, {table[k][1]}"
    p = average([[0.30], [0.35], [0.40], [0.30], [0.35]])[0]
    return [("B: BULLISH_BOS, DOWN", "25857/63482, ACCEPT", show_b(("BULLISH_BOS", "DOWN"))),
            ("B: BEARISH_CHOCH, UP", "1014/3079, REJECT", show_b(("BEARISH_CHOCH", "UP"))),
            ("C: average of 0.30, 0.35, 0.40, 0.30, 0.35", "0.3400, ACCEPT", f"{p:.4f}, {decide_c(p)}"),
            ("C: 0.3333333333333333", "ACCEPT", decide_c(1 / 3)),
            ("C: the next decimal below it", "REJECT", decide_c(math.nextafter(1 / 3, 0)))]


# (id, group, case, input text, function returning [(check, expected, actual)])
TESTS = [
    ("BT-01", "Simulation", "Compounding: TP, SL, TP one after another", "R +2, -1, +2; no overlap",
     lambda: sim_checks([trade(1, "01:00", "02:00", 2), trade(2, "03:00", "04:00", -1), trade(3, "05:00", "06:00", 2)],
                        "100.00, 102.00, 100.98", "10000.00, 10200.00, 10098.00, 10299.96")),
    ("BT-02", "Simulation", "Overlapping trades, each risking 1% at its own fill; closes before fills at one time",
     "T1 fill 10:00 TP 12:00; T2 fill 11:00 SL 13:00; T3 fill 13:00 TP 14:00",
     lambda: sim_checks([trade(1, "10:00", "12:00", 2), trade(2, "11:00", "13:00", -1), trade(3, "13:00", "14:00", 2)],
                        "100.00, 100.00, 101.00", "10000.00, 10200.00, 10100.00, 10302.00")),
    ("BT-02b", "Simulation", "A trade that closes on its own fill candle",
     "T fill 10:00 SL 10:00; U fill 10:00 TP 11:00",
     lambda: sim_checks([trade(1, "10:00", "10:00", -1), trade(2, "10:00", "11:00", 2)],
                        "100.00, 100.00", "10000.00, 9900.00, 10100.00")),
    ("BT-03", "Simulation", "Vertical-barrier P&L with the spread, long and short",
     "Spread 0.08, risk 100; long entry 100 SL 98; short entry 100 SL 102", bt03),
    ("BT-04", "Simulation", "A spread of 16 turns a TP hit into a miss",
     "Long entry 100, SL 98, TP 104; candles 101.20/99.90/100.30, 104.10/100.40/103.90, 100.20/97.50/97.80", bt04),
    ("BT-05", "Metrics", "Maximum drawdown, profit factor, expectancy, total return and win rate by hand",
     "R +2, -1, +2, -1, -1 one after another from 10,000", bt05),
    ("BT-05b", "Metrics", "Drawdown when the first trade loses", "10,000 then 9,900",
     lambda: [("maximum drawdown", "0.0100", f"{max_drawdown([(None, 10000), ('t', 9900)]):.4f}")]),
    ("BT-06", "Metrics", "Sharpe by hand", "+2%, -1%, -1%, +2% over 0.6 years (219 days / 365)", bt06),
    ("BT-07", "Significance", "Two-proportion z-test on small hand counts", "6/10 against 3/10; 0/5 against 0/5", bt07),
    ("BT-08", "Significance", "Bootstrap: same seed same interval; A, B and C share each round's sample",
     "6 made-up orders, 50 rounds, Sharpe C - A", bt08),
    ("BT-09", "Significance", "A round with an undefined measure is left out and counted",
     "6 made-up orders, 50 rounds; C accepts only one +2R order", bt09),
    ("BT-10", "Decisions", "A B table lookup, and the C average at exactly 1/3",
     "Frozen baseline_b_model.json; frozen filter.average and decide", bt10),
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
        "# Back-test: Test Report", "",
        "Written by `backtest/backtest_tests.py`. Every expected output was worked out by hand and fixed in the plan "
        "before the first run; none was changed to match the code. BT-02b was added before the first run, for a "
        "trade that closes on its own fill candle. All data here is made up; the test split is not read.", "",
        f"**Result: {passed} of {len(results)} tests pass.**", "",
        "## Setup", "",
        "- Start 10,000, risk 1% of the balance at the fill. R multiples: TP +2, SL or BOTH -1, VERTICAL "
        "(close - entry - spread) / R for longs and (entry - close - spread) / R for shorts.",
        "- At one timestamp: closes of trades filled earlier, then fills, then closes of trades that filled on "
        "that same candle.",
        "- Sharpe: mean / population std of per-trade returns x sqrt(trades / years); years = 219 / 365 = 0.6.",
        "- z-test: pooled proportion, two-sided p, significant when p < 0.025. Bootstrap interval: 1.25th to "
        "98.75th percentiles of C - baseline.", "",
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
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
