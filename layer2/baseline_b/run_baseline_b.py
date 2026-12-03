"""
Baseline B (Section 3.5.2): build X1 and X2 for the train and validation
orders, fit the categorical Naive Bayes on train only, save the frozen model
and score the validation orders. Writes, in layer2/baseline_b/:
features.csv, baseline_b_model.json and baseline_b_report.md.

Run from the repo root with .venv active, after baseline_b_tests.py passes:
    python layer2/baseline_b/run_baseline_b.py

Read-only on layer1/output/, layer2/labelling/ and the interim M15 file. The
test split is filtered out before anything else is read: no feature,
prediction or measure is computed on it.
"""

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd

from layer1.scripts import params
from layer2.baseline_b.features import X1_CLASSES, X2_CLASSES, x1, x2
from layer2.baseline_b.naive_bayes import LOSS, WIN, fit, measures, p_win, table

LABELS = ROOT / "layer2" / "labelling" / "labels.csv"
M15_FILE = ROOT / "data" / "interim" / "data_interim" / "XAUUSD_M15_20220701_20260930.csv"
L1_OUT = ROOT / "layer1" / "output"
OUT_DIR = ROOT / "layer2" / "baseline_b"
FEATURES, MODEL, REPORT = OUT_DIR / "features.csv", OUT_DIR / "baseline_b_model.json", OUT_DIR / "baseline_b_report.md"
TRAIN, VALIDATION = "train", "validation"


def frac(p):
    return "n/a" if p is None else f"{p} ({float(p):.3f})"


def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    return out + ["| " + " | ".join(str(v) for v in r) + " |" for r in rows] if rows else ["None."]


def load():
    labels = pd.read_csv(LABELS)
    labels = labels[labels.split.isin([TRAIN, VALIDATION])].copy()   # the test split is never read further
    assert set(labels.split) == {TRAIN, VALIDATION}
    zones = pd.read_csv(L1_OUT / "zones.csv")[["k_time", "direction", "break_time"]]
    breaks = pd.read_csv(L1_OUT / "breaks_m15.csv")[["time", "move_start"]].rename(columns={"time": "break_time"})
    df = labels.merge(zones, on=["k_time", "direction"], how="left").merge(breaks, on="break_time", how="left")
    assert len(df) == len(labels) and df.move_start.notna().all(), "an order does not reach its break"
    return df


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    m15 = pd.read_csv(M15_FILE, usecols=["time", "tickvol"])
    tickvol, index = list(m15.tickvol), {t: i for i, t in enumerate(m15.time)}
    df = load()
    n = params.VOL_MA

    rows, short = [], []
    for o in df.itertuples(index=False):
        ms, br = index[o.move_start], index[o.break_time]
        vol = x2(tickvol, ms, br, n)
        if vol is None:
            short.append([o.order_id, o.split, o.move_start, ms])
            continue
        rows.append({"order_id": o.order_id, "split": o.split, "X1": x1(o.direction, o.origin_type),
                     "ma_start": round(vol[0], 2), "ma_break": round(vol[1], 2), "X2": vol[2], "label": o.label,
                     "move_rows": br - ms, "k_time": o.k_time, "break_time": o.break_time, "move_start": o.move_start})
    feat = pd.DataFrame(rows)
    feat[["order_id", "split", "X1", "ma_start", "ma_break", "X2", "label"]].to_csv(FEATURES, index=False)

    # ---- fit on train only ----
    train, val = feat[feat.split == TRAIN], feat[feat.split == VALIDATION]
    model = fit(list(zip(train.X1, train.X2, train.label)), params.NB_ALPHA)
    fitted = table(model, params.THRESHOLD)
    lookup = {(a, b): (p, d) for a, b, p, d in fitted}

    name = {WIN: "win", LOSS: "loss"}
    MODEL.write_text(json.dumps({
        "model": "Baseline B, categorical Naive Bayes on X1 and X2 (Section 3.5.2)",
        "fitted_on": f"train ({len(train)} orders)",
        "VOL_MA": n, "alpha": params.NB_ALPHA, "threshold": str(params.THRESHOLD),
        "X1_classes": X1_CLASSES, "X2_classes": X2_CLASSES,
        "class_counts": {name[y]: model["n"][y] for y in (WIN, LOSS)},
        "prior": {name[y]: str(model["prior"][y]) for y in (WIN, LOSS)},
        "x1": {name[y]: {v: {"count": model["x1_counts"][y][v], "p": str(model["p_x1"][y][v])} for v in X1_CLASSES}
               for y in (WIN, LOSS)},
        "x2": {name[y]: {v: {"count": model["x2_counts"][y][v], "p": str(model["p_x2"][y][v])} for v in X2_CLASSES}
               for y in (WIN, LOSS)},
        "table": [{"X1": a, "X2": b, "p_win": str(p), "p_win_decimal": round(float(p), 6), "decision": d}
                  for a, b, p, d in fitted],
    }, indent=2) + "\n", encoding="utf-8")

    # ---- score validation ----
    scored = [(lookup[(a, b)][0], y) for a, b, y in zip(val.X1, val.X2, val.label)]
    m = measures(scored, params.THRESHOLD)

    print(f"Features: {len(train)} train, {len(val)} validation, {len(short)} without enough history")
    for a, b, p, d in fitted:
        print(f"  {a:<14} {b:<4} P(win) {str(p):>9} = {float(p):.3f}  {d}")
    print(f"Validation: accepted {m['accepted']}, rejected {m['rejected']}, accepted win rate {frac(m['accepted_win_rate'])} "
          f"vs all {frac(m['overall_win_rate'])}; precision {frac(m['precision'])}, recall {frac(m['recall'])}, "
          f"F1 {frac(m['f1'])}, AUROC {frac(m['auroc'])}")

    # ---- report ----
    combo = Counter(zip(train.X1, train.X2, train.label))
    combo_rows = []
    for a in X1_CLASSES:
        for b in X2_CLASSES:
            w, l = combo[(a, b, WIN)], combo[(a, b, LOSS)]
            combo_rows.append([a, b, w + l, w, l, f"{w / (w + l):.1%}" if w + l else "n/a"])
    tw, tl = int(train.label.sum()), int(len(train) - train.label.sum())
    combo_rows.append(["**total**", "", len(train), tw, tl, f"{tw / len(train):.1%}"])

    lik_rows = [[f"X1 = {v}", model["x1_counts"][WIN][v], str(model["p_x1"][WIN][v]),
                 model["x1_counts"][LOSS][v], str(model["p_x1"][LOSS][v])] for v in X1_CLASSES]
    lik_rows += [[f"X2 = {v}", model["x2_counts"][WIN][v], str(model["p_x2"][WIN][v]),
                  model["x2_counts"][LOSS][v], str(model["p_x2"][LOSS][v])] for v in X2_CLASSES]

    val_rows = []
    for r in val.itertuples(index=False):
        p, d = lookup[(r.X1, r.X2)]
        val_rows.append([r.order_id, r.k_time, r.X1, r.move_start, r.break_time, f"{r.ma_start:.2f}",
                         f"{r.ma_break:.2f}", r.X2, f"{p} ({float(p):.3f})", d, "win" if r.label else "loss"])

    overlap = {s: int((feat[feat.split == s].move_rows < n).sum()) for s in (TRAIN, VALIDATION)}
    lines = [
        "# Layer 2: Baseline B Report", "",
        "Written by `layer2/baseline_b/run_baseline_b.py`. Baseline B (Section 3.5.2): a categorical Naive Bayes "
        "on market structure (X1) and volume movement (X2), fitted on the train split only and scored on the "
        "validation split. The test split is not read: no feature, prediction or measure is computed on it. "
        "Tests: `baseline_b_test_report.md`. Frozen model: `baseline_b_model.json`. All times are candle open "
        "times, server time (New York + 7).", "",
        f"**Result:** fitted on {len(train)} train orders. On the {len(val)} validation orders it accepts "
        f"{m['accepted']} and rejects {m['rejected']}; accepted win rate {frac(m['accepted_win_rate'])} against "
        f"{frac(m['overall_win_rate'])} for all validation orders.", "",
        "## Inputs and parameters", "",
        *md_table(["File", "Used for"], [
            ["`layer2/labelling/labels.csv`", f"train and validation rows only ({len(df)} orders): direction, origin type, label"],
            ["`layer1/output/zones.csv`", "candle k → its break candle"],
            ["`layer1/output/breaks_m15.csv`", "break candle → its move-start candle"],
            [f"`{M15_FILE.relative_to(ROOT).as_posix()}`", f"`tickvol` of {len(m15):,} M15 candles"]]), "",
        f"- VOL_MA = {n} candle rows, each window ending at, and including, its candle. X2 = UP if the break "
        "window's average is above the move-start window's, otherwise DOWN (equal is DOWN).",
        f"- Naive Bayes: alpha = {params.NB_ALPHA} (Laplace), prior learned from the train counts, no class weighting. "
        f"Accept when P(win) ≥ {params.THRESHOLD}, the break-even win rate for rr-ratio = 2. P(win) is an exact fraction.",
        f"- The move from move start to break is shorter than {n} candles in {overlap[TRAIN]} of {len(train)} train and "
        f"{overlap[VALIDATION]} of {len(val)} validation orders. There the two windows overlap, and X2 compares "
        "only the candles they do not share.", "",
        f"## Orders with fewer than {n} candles up to the move start ({len(short)})", "",
        *md_table(["Order", "Split", "Move start", "Row"], short), "",
        f"## Train: X1 × X2 combinations ({len(train)} orders)", "",
        *md_table(["X1", "X2", "Orders", "Wins", "Losses", "Win rate"], combo_rows), "",
        "## Fitted model", "",
        f"Prior: P(win) = {model['prior'][WIN]} ({float(model['prior'][WIN]):.3f}), "
        f"P(loss) = {model['prior'][LOSS]} ({float(model['prior'][LOSS]):.3f}).", "",
        f"Likelihoods with alpha = {params.NB_ALPHA}: (count + {params.NB_ALPHA}) ÷ (class total + "
        f"{params.NB_ALPHA} × number of values), with 4 values for X1 and 2 for X2.", "",
        *md_table(["Value", "Wins", "P(value \\| win)", "Losses", "P(value \\| loss)"], lik_rows), "",
        "### Decision table", "",
        *md_table(["X1", "X2", "P(win)", "Decimal", "Decision"],
                  [[a, b, str(p), f"{float(p):.3f}", d] for a, b, p, d in fitted]), "",
        f"## Validation ({len(val)} orders)", "",
        *md_table(["", "Win", "Loss", "Total"], [
            ["Accepted", m["tp"], m["fp"], m["accepted"]],
            ["Rejected", m["fn"], m["tn"], m["rejected"]],
            ["**Total**", m["tp"] + m["fn"], m["fp"] + m["tn"], len(val)]]), "",
        *md_table(["Measure", "Value", "From"], [
            ["Win rate of accepted orders", frac(m["accepted_win_rate"]), "accepted wins ÷ accepted"],
            ["Win rate of all validation orders", frac(m["overall_win_rate"]), "wins ÷ orders"],
            ["Precision", frac(m["precision"]), "accepted wins ÷ accepted"],
            ["Recall", frac(m["recall"]), "accepted wins ÷ all wins"],
            ["F1", frac(m["f1"]), "harmonic mean of precision and recall"],
            ["AUROC", frac(m["auroc"]), "share of (win, loss) pairs where the win has the higher P(win); ties count half"]]), "",
        "### All validation orders", "",
        *md_table(["Order", "k", "X1", "Move start", "Break", "ma_start", "ma_break", "X2", "P(win)", "Decision", "Label"],
                  val_rows), "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {FEATURES.relative_to(ROOT)}, {MODEL.relative_to(ROOT)} and {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
