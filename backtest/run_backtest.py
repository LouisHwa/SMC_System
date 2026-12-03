"""
The Chapter 5 back-test (Sections 3.5.1 to 3.5.6, Table 3.3), run once on the
test split, after backtest_tests.py passes:
    python backtest/run_backtest.py

Order: (1) the glue check rebuilds the train and validation features and must
match the frozen files exactly, before the test split is read; (2) the test
orders' inputs (test_features.csv); (3) the A, B and C decisions
(decisions.csv); (4) trades and equity per configuration and spread; (5) the
built-in check: at 8 points A must give 8 wins and 27 losses and every outcome
must match labels.csv, otherwise it stops before any measure is computed;
(6) Table 1, (7) Table 2, (8) the decision check, (9) the charts and the reports.
Everything is frozen: no setting, threshold, seed, feature or rule is changed,
and the Bi-LSTM is not retrained (16 and 24 points change outcomes only).
"""

import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd

from backtest import charts
from backtest.decisions import b_table, c_models, c_probabilities, decide_c
from backtest.metrics import max_drawdown, profit_factor, sharpe, table1, test_years
from backtest.significance import bootstrap, compare, z_test
from backtest.simulate import outcome, simulate
from backtest.test_features import build, glue_check, load_inputs
from layer1.scripts import params
from layer2.baseline_b.naive_bayes import measures
from layer2.bilstm.filter import ACCEPT, REJECT, THRESHOLD_FLOAT

CONFIGS = ["A", "B", "C"]
TEST_COUNTS = (8, 27)                                    # wins and losses of the test split at 8 points (labelling)


def fmt(x, spec=".4f", pct=False):
    if x is None:
        return "n/a"
    return f"{x * 100:{spec}}%" if pct else f"{x:{spec}}"


def frac(x):
    return "n/a" if x is None else f"{x} ({float(x):.3f})"


def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    return out + ["| " + " | ".join(str(v) for v in r) + " |" for r in rows] if rows else ["None."]


def write_check(out, lines):
    (out / "reports").mkdir(exist_ok=True)
    (out / "reports" / "check_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def boot_measure(years):
    def measure(rows, equity):
        return {"sharpe": sharpe([r["r_multiple"] * params.RISK_PCT for r in rows], years),
                "max_drawdown": max_drawdown(equity), "profit_factor": profit_factor(rows)}
    return measure


def main(split="test", out=ROOT / "backtest"):
    sys.stdout.reconfigure(encoding="utf-8")
    for d in ("config_a", "config_b", "config_c", "charts", "reports"):
        (out / d).mkdir(parents=True, exist_ok=True)
    check = ["# Back-test: Check Report", "", f"Written by `backtest/run_backtest.py` ({split} split). All times are "
             "candle open times, server time (New York + 7).", ""]

    # 1. glue check, before the split is read
    inp = load_inputs(ROOT)
    n_glue, glue_bad = glue_check(ROOT, inp)
    check += ["## 1. Glue check (train and validation, before the test split is read)", "",
              f"The joins of `test_features.py` rebuilt {n_glue} train and validation rows and compared them with "
              "`layer2/bilstm_features/bilstm_features.csv` (all 128 columns) and `layer2/baseline_b/features.csv` "
              "(X1, X2, ma_start, ma_break).", "",
              f"**Result: {'PASS, every value matches' if not glue_bad else 'FAIL'}.**", "",
              *([f"- {b}" for b in glue_bad] + [""] if glue_bad else [])]
    print(f"Glue check: {n_glue} rows, {len(glue_bad)} mismatches")
    if glue_bad:
        write_check(out, check + ["Stopped: the test split was not read."])
        return 1

    # 2. inputs of the split's orders
    labels = pd.read_csv(ROOT / "layer2" / "labelling" / "labels.csv")
    lab = labels[labels.split == split].reset_index(drop=True)
    feat, short = build(lab, inp)
    feat.to_csv(out / "test_features.csv", index=False)
    feat = pd.read_csv(out / "test_features.csv")       # the same 6-decimal values the model was trained on
    check += [f"## 2. History of the {len(lab)} {split} orders", "",
              *md_table(["Order", "Split", "Confirmation", "Missing"],
                        [[s["order_id"], s["split"], s["confirm_time"], s["missing"]] for s in short]), ""]
    print(f"Inputs: {len(feat)} of {len(lab)} orders, {len(short)} without enough history")
    if short:
        write_check(out, check + ["Stopped: an order has no inputs, so B and C cannot decide it."])
        return 1

    # 3. decisions
    table = b_table(ROOT)
    p_b = [table[(a, b)][0] for a, b in zip(feat.X1, feat.X2)]
    per_seed, p_c = c_probabilities(c_models(ROOT), feat)
    dec = pd.DataFrame({"order_id": feat.order_id, "confirm_time": lab.set_index("order_id").loc[feat.order_id].confirm_time.values,
                        "X1": feat.X1, "X2": feat.X2, "decision_a": ACCEPT,
                        "p_b": [str(p) for p in p_b], "p_b_decimal": [float(p) for p in p_b],
                        "decision_b": [table[(a, b)][1] for a, b in zip(feat.X1, feat.X2)],
                        **{f"p_c_seed_{s}": p for s, p in zip(params.SEEDS, per_seed)},
                        "p_c": p_c, "decision_c": [decide_c(p) for p in p_c]})
    dec.round(10).to_csv(out / "decisions.csv", index=False)
    accepted = {c: set(dec.order_id[dec[f"decision_{c.lower()}"] == ACCEPT]) for c in CONFIGS}
    print("Accepted: " + ", ".join(f"{c} {len(accepted[c])}" for c in CONFIGS))

    # 4. trades and equity
    m15 = inp["m15"]
    high, low, close, times = list(m15.high), list(m15.low), list(m15.close), list(m15.time)
    orders = pd.read_csv(ROOT / "layer1" / "output" / "orders.csv")
    orders.insert(0, "order_id", range(1, len(orders) + 1))
    o = lab.merge(orders[["order_id", "entry", "stop_loss", "take_profit", "end_time", "status"]], on="order_id")
    assert (o.status == "FILLED").all() and (o.end_time == o.fill_time).all(), "labels and orders disagree"
    o = o.sort_values(["fill_time", "order_id"]).reset_index(drop=True)
    outcomes, results, equities = {}, {}, {}
    for spread in params.SPREADS:
        trades = []
        for r in o.itertuples(index=False):
            label, reason, k, rm = outcome(high, low, close, inp["index"][r.fill_time], r.direction, r.entry,
                                           r.stop_loss, r.take_profit, spread)
            trades.append({"order_id": r.order_id, "direction": r.direction, "fill_time": r.fill_time,
                           "close_time": times[k], "exit_reason": reason, "label": label, "entry": r.entry,
                           "stop_loss": r.stop_loss, "take_profit": r.take_profit,
                           "r_distance": round(abs(r.entry - r.stop_loss), 2), "r_multiple": rm})
        outcomes[spread] = trades
        for c in CONFIGS:
            rows, equity = simulate([t for t in trades if t["order_id"] in accepted[c]])
            results[(c, spread)], equities[(c, spread)] = rows, equity
            pd.DataFrame(rows).to_csv(out / f"config_{c.lower()}" / f"trades_{spread}.csv", index=False)
            pd.DataFrame([{"step": 0, "order_id": "", "time": params.TEST_START, "pnl": 0.0, "balance": params.START_BALANCE}]
                         + [{"step": i, "order_id": r["order_id"], "time": r["close_time"], "pnl": r["pnl"],
                             "balance": r["balance_after"]} for i, r in enumerate(rows, 1)]
                         ).to_csv(out / f"config_{c.lower()}" / f"equity_{spread}.csv", index=False)

    # 5. built-in check, before any measure
    base = params.SPREADS[0]
    ref = lab.set_index("order_id")
    rows = []
    for t in sorted(outcomes[base], key=lambda t: t["order_id"]):
        e = ref.loc[t["order_id"]]
        ok = (t["label"], t["exit_reason"], t["close_time"]) == (e.label, e.exit_reason, e.close_time)
        rows.append([t["order_id"], e.label, t["label"], e.exit_reason, t["exit_reason"], e.close_time, t["close_time"],
                     "match" if ok else "**MISMATCH**"])
    wins = sum(t["label"] for t in outcomes[base])
    counts_ok = (wins, len(outcomes[base]) - wins) == ((TEST_COUNTS) if split == "test" else
                                                        (int(lab.label.sum()), int(len(lab) - lab.label.sum())))
    passed = counts_ok and all(r[-1] == "match" for r in rows)
    check += [f"## 3. Built-in check (A at {base} points against labels.csv)", "",
              f"A gives {wins} wins and {len(outcomes[base]) - wins} losses"
              + (f" (required: {TEST_COUNTS[0]} and {TEST_COUNTS[1]})" if split == "test" else "") + ".", "",
              f"**Result: {'PASS' if passed else 'FAIL'}.**", "",
              *md_table(["Order", "Label (labels.csv)", "Label (back-test)", "Exit (labels.csv)", "Exit (back-test)",
                         "Close (labels.csv)", "Close (back-test)", "Check"], rows), ""]
    print(f"Built-in check: {wins} wins, {len(outcomes[base]) - wins} losses; {'PASS' if passed else 'FAIL'}")
    if not passed:
        write_check(out, check + ["Stopped: no measure was computed or read."])
        return 1

    # 6. Table 1 and the classifier measures
    years = test_years()
    t1 = {(c, s): table1(results[(c, s)], equities[(c, s)], years) for c in CONFIGS for s in params.SPREADS}
    cls = {}
    for s in params.SPREADS:
        label_at = {t["order_id"]: t["label"] for t in outcomes[s]}
        y = [label_at[i] for i in dec.order_id]
        cls[("B", s)] = measures(list(zip(p_b, y)), params.THRESHOLD)
        cls[("C", s)] = measures(list(zip(dec.p_c, y)), THRESHOLD_FLOAT)
        assert cls[("B", s)]["accepted"] == len(accepted["B"]) and cls[("C", s)]["accepted"] == len(accepted["C"])

    # 7. Table 2, at 8 points
    base_trades = outcomes[base]
    boot = bootstrap(base_trades, accepted, boot_measure(years), params.BOOT_ROUNDS, params.BOOT_SEED)
    t2 = []
    for other in ("A", "B"):
        a, b = t1[("C", base)], t1[(other, base)]
        z = z_test(a["wins"], a["trades"], b["wins"], b["trades"])
        diff = None if a["win_rate"] is None or b["win_rate"] is None else a["win_rate"] - b["win_rate"]
        t2.append({"measure": "Win rate", "vs": other, "c": a["win_rate"], "base": b["win_rate"], "diff": diff,
                   "test": "two-proportion z-test", "z": z, "significant": None if z is None else z[1] < params.ALPHA})
        for name, label in (("sharpe", "Sharpe"), ("max_drawdown", "Maximum drawdown"), ("profit_factor", "Profit factor")):
            cmp = compare(boot, "C", other, name, params.ALPHA)
            d = None if a[name] is None or b[name] is None else a[name] - b[name]
            t2.append({"measure": label, "vs": other, "c": a[name], "base": b[name], "diff": d,
                       "test": "paired bootstrap", **cmp})
    for r in t2:
        sig = r["significant"]
        print(f"  C vs {r['vs']} {r['measure']:<17} diff {fmt(r['diff'])}  significant: {'n/a' if sig is None else sig}")

    # 8. decision check
    collapse = len(accepted["C"]) < len(accepted["A"]) / 2

    # 9. charts and reports
    charts.equity_curves({c: equities[(c, base)] for c in CONFIGS}, out / "charts" / "equity_curves.png")
    charts.drawdown({c: equities[(c, base)] for c in CONFIGS}, out / "charts" / "drawdown.png")
    charts.order_strip(dec, {t["order_id"]: t["label"] for t in base_trades}, out / "charts" / "order_strip.png")
    charts.spread_check(t1, out / "charts" / "spread_check.png")

    check += [f"## 4. Bootstrap rounds left out ({params.BOOT_ROUNDS:,} rounds, seed {params.BOOT_SEED}, {base} points)", "",
              "A round is left out of a measure when that measure is undefined for C or for the baseline in that "
              "round (Sharpe: fewer than 2 trades or no spread of returns; profit factor: no losing trade).", "",
              *md_table(["Comparison", "Measure", "Rounds left out", "Rounds used"],
                        [[f"C vs {r['vs']}", r["measure"], r["left_out"], r["rounds"] - r["left_out"]]
                         for r in t2 if r["test"] == "paired bootstrap"]), ""]
    write_check(out, check)

    t1_rows = [[c, s, m["trades"], m["wins"], fmt(m["win_rate"]), fmt(m["profit_factor"]), fmt(m["expectancy"]),
                fmt(m["total_return"], ".2f", True), fmt(m["max_drawdown"], ".2f", True), fmt(m["sharpe"], ".3f"),
                f"{m['final_balance']:,.2f}"] for c in CONFIGS for s in params.SPREADS for m in [t1[(c, s)]]]
    cls_rows = [[c, s, m["accepted"], m["rejected"], f"{m['tp']}/{m['accepted']} = {frac(m['accepted_win_rate'])}",
                 frac(m["precision"]), f"{m['tp']}/{m['tp'] + m['fn']} = {frac(m['recall'])}", frac(m["f1"]),
                 frac(m["auroc"])] for c in ("B", "C") for s in params.SPREADS for m in [cls[(c, s)]]]

    def t2_row(r):
        pct = r["measure"] == "Maximum drawdown"
        spec = ".3f" if r["measure"] == "Sharpe" else ".4f"
        if r["test"] == "two-proportion z-test":
            stat = "n/a" if r["z"] is None else f"z = {r['z'][0]:.3f}, p = {r['z'][1]:.4f}"
        else:
            iv = r["interval"]
            stat = ("n/a" if iv is None else f"[{fmt(iv[0], spec, pct)}, {fmt(iv[1], spec, pct)}]") + \
                   f" ({r['rounds'] - r['left_out']:,} rounds)"
        sig = "n/a" if r["significant"] is None else ("**yes**" if r["significant"] else "no")
        return [r["measure"], f"C vs {r['vs']}", fmt(r["c"], spec, pct), fmt(r["base"], spec, pct),
                fmt(r["diff"], spec, pct), r["test"], stat, sig]

    any_sig = any(r["significant"] for r in t2)
    verdict = ("At least one difference is significant at α = 0.025; see Table 2." if any_sig else
               "No difference in Table 2 is significant at α = 0.025, so the comparison is **inconclusive**: the "
               "test split does not show the Bi-LSTM filter to be better or worse than either baseline.")
    report = [
        "# Back-test: Main Report", "",
        f"Written by `backtest/run_backtest.py`, run once on the {split} split ({params.TEST_START} to "
        f"{params.TEST_END}, {len(lab)} filled orders). Configurations: A = Layer 1 alone (accepts every order), "
        "B = Baseline B (Naive Bayes on X1 and X2), C = the Bi-LSTM filter (run 2, 5-seed average). Everything is "
        "frozen; the Bi-LSTM is not retrained, and 16 and 24 points change outcomes only. Checks: "
        "`reports/check_report.md` (all passed). Tests: `reports/backtest_test_report.md`.", "",
        "## Setup", "",
        f"- Start {params.START_BALANCE:,} USD; each trade risks {params.RISK_PCT:.0%} of the balance at its fill "
        "(including every trade closed by then). TP +2R, SL or BOTH −1R, VERTICAL (close − entry − spread) ÷ R "
        "for longs and (entry − close − spread) ÷ R for shorts. Overlapping trades allowed; at one timestamp, "
        "closes of earlier fills are booked before fills, and a trade closing on its own fill candle after them.",
        f"- Outcomes: Algorithm 3.6 with each spread ({', '.join(str(s) for s in params.SPREADS)} points). The "
        "spread moves the barriers only: a win is always +2R and a loss −1R, and a fill does not depend on the spread.",
        f"- Sharpe: mean ÷ population std of per-trade returns × √(trades per year), risk-free 0, "
        f"{years:.1f} years ({params.TEST_START} to {params.TEST_END}, both days). Maximum drawdown from the "
        "running peak of the balance after each closed trade, 10,000 being the first peak.", "",
        "## Table 1: Performance per configuration and spread", "",
        *md_table(["Config", "Spread", "Trades", "Wins", "Win rate", "Profit factor", "Expectancy (R)",
                   "Total return", "Max drawdown", "Sharpe", "Final balance"], t1_rows), "",
        "### Classifier measures of B and C (labels from each spread's outcomes)", "",
        *md_table(["Config", "Spread", "Accepted", "Rejected", "Accepted win rate", "Precision", "Recall", "F1",
                   "AUROC"], cls_rows), "",
        f"## Table 2: C against each baseline, {base} points", "",
        f"Difference = C − baseline. Win rate: two-proportion z-test (pooled), two-sided p, significant when "
        f"p < {params.ALPHA}. Sharpe, maximum drawdown and profit factor: paired bootstrap, {params.BOOT_ROUNDS:,} "
        f"rounds, seed {params.BOOT_SEED}, 97.5% percentile interval of the difference, significant when it does "
        "not include 0. A lower maximum drawdown is better, so a negative difference favours C.", "",
        *md_table(["Measure", "Comparison", "C", "Baseline", "Difference", "Test", "p or interval", "Significant"],
                  [t2_row(r) for r in t2]), "",
        verdict, "",
        "## Decision check", "",
        f"C collapses if it trades fewer than half of A's trades ({len(accepted['A'])} ÷ 2 = "
        f"{len(accepted['A']) / 2:g}). C trades {len(accepted['C'])}, B trades {len(accepted['B'])}.", "",
        f"**{'C collapses.' if collapse else 'C does not collapse.'}**", "",
        "## Limitations", "",
        "- The z-test assumes independent groups, but C's trades are a subset of A's and overlap with B's, so its "
        "p-values are approximate.",
        "- The spread only moves the barriers (Algorithm 3.6): it changes which barrier is hit, not what a hit pays, "
        "and it never stops a limit order from filling.",
        f"- {len(lab)} orders is a small sample: the intervals are wide.",
        "- Bootstrap rounds where a measure is undefined are left out of that measure; the counts are in "
        "`reports/check_report.md`.", "",
        "## Charts", "",
        "- `charts/equity_curves.png`, `charts/drawdown.png`: A, B and C at 8 points.",
        "- `charts/order_strip.png`: every test order, accepted or rejected by each configuration, win or loss.",
        "- `charts/spread_check.png`: Sharpe and maximum drawdown at 8, 16 and 24 points.", "",
    ]
    (out / "main_report.md").write_text("\n".join(report), encoding="utf-8")
    print(f"Wrote {out}: test_features.csv, decisions.csv, config_a/b/c, charts, reports, main_report.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
