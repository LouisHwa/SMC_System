"""
Train the Bi-LSTM filter (Section 3.4.4, Algorithm 3.7, Table 3.2), run 2,
once per seed, freeze it and score the validation orders. Writes, in
layer2/bilstm/run2/: bilstm_seed_<s>.pt (the best epoch's weights),
config.json, epoch_log_seed_<s>.csv (from epoch 0), loss_curves.png,
validation_predictions.csv and bilstm_report.md.

Run from the repo root with .venv active, after bilstm_tests.py passes:
    python layer2/bilstm/run_bilstm.py

Run 2 differs from run 1 (layer2/bilstm/run1/, kept unchanged) in one thing
only: after each seed's model is built, the dense layer's bias is set to
ln(train wins / train losses), computed from the train labels, without a
random draw. Reads layer2/bilstm_features/bilstm_features.csv only (train and
validation rows; the test split is not in it and is never read). Weights are
updated on train orders only; validation loss picks each run's best epoch.
P(win) is the average of the runs, accepted when at or above float(1/3). No
setting is tuned and no run is picked or dropped. The measures are Baseline
B's own, imported read-only, with the same threshold value as the decisions.
"""

import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch

from layer1.scripts import params
from layer2.baseline_b.naive_bayes import measures
from layer2.bilstm.data import STATIC, load, step_columns, to_tensors
from layer2.bilstm.filter import ACCEPT, THRESHOLD_FLOAT, average, decide
from layer2.bilstm.model import BiLSTMFilter, weight_count
from layer2.bilstm.train import predict, start_bias, train_seed

FEATURES = ROOT / "layer2" / "bilstm_features" / "bilstm_features.csv"
RUN1 = ROOT / "layer2" / "bilstm" / "run1"
OUT = ROOT / "layer2" / "bilstm" / "run2"
TRAIN, VALIDATION = "train", "validation"
P = {"hidden": params.HIDDEN, "layers": params.NUM_LAYERS, "dropout": params.DROPOUT, "lr": params.LR,
     "batch": params.BATCH, "max_epochs": params.MAX_EPOCHS, "patience": params.PATIENCE}


def frac(x):
    return "n/a" if x is None else f"{x} ({float(x):.3f})"


def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    return out + ["| " + " | ".join(str(v) for v in r) + " |" for r in rows]


def metric_row(name, m):
    return [name, m["accepted"], m["rejected"], f"{m['tp']}/{m['accepted']} = {frac(m['accepted_win_rate'])}",
            frac(m["precision"]), f"{m['tp']}/{m['tp'] + m['fn']} = {frac(m['recall'])}", frac(m["f1"]),
            frac(m["auroc"])]


def p_summary(name, p):
    return [name, len(p), f"{p.min():.4f}", f"{np.median(p):.4f}", f"{p.max():.4f}",
            f"{int((p >= THRESHOLD_FLOAT).sum())} of {len(p)}"]


def run1_summary(labels):
    """Run 1's per-seed training results, accepted counts and 5-seed average, from its own files."""
    pred = pd.read_csv(RUN1 / "validation_predictions.csv")
    assert pred.label.astype(int).tolist() == labels, "run 1 predictions are not on the same validation orders"
    seeds = {}
    for s in params.SEEDS:
        log = pd.read_csv(RUN1 / f"epoch_log_seed_{s}.csv")
        best = log.loc[log.val_loss.idxmin()]                # first epoch with the lowest validation loss
        seeds[s] = {"best_epoch": int(best.epoch), "stop_epoch": int(log.epoch.max()), "best_loss": best.val_loss,
                    "accepted": int((pred[f"p_seed_{s}"] >= THRESHOLD_FLOAT).sum())}
    return seeds, measures(list(zip(pred.p_mean, labels)), THRESHOLD_FLOAT)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    df = load(FEATURES)
    train_df, val_df = df[df.split == TRAIN].reset_index(drop=True), df[df.split == VALIDATION].reset_index(drop=True)
    train, val = to_tensors(train_df), to_tensors(val_df)
    wins, losses = int(train_df.label.sum()), int(len(train_df) - train_df.label.sum())
    init_bias = start_bias(train_df.label.tolist())
    print(f"Train {len(train_df)} orders ({wins} wins), validation {len(val_df)} ({int(val_df.label.sum())} wins); "
          f"starting bias ln({wins}/{losses}) = {init_bias:.6f}; torch {torch.__version__}")

    runs = []
    for seed in params.SEEDS:
        details = []
        model, log, best_epoch, best_loss, stop_epoch = train_seed(seed, train, val, P, init_bias=init_bias, details=details)
        torch.save(model.state_dict(), OUT / f"bilstm_seed_{seed}.pt")
        pd.DataFrame(details, columns=["epoch", "train_loss", "val_loss", "mean_p_train", "mean_p_val"]).to_csv(
            OUT / f"epoch_log_seed_{seed}.csv", index=False)
        runs.append({"seed": seed, "details": details, "best_epoch": best_epoch, "best_loss": best_loss,
                     "stop_epoch": stop_epoch, "train_loss_at_best": dict((e, t) for e, t, _ in log)[best_epoch],
                     "p_train": predict(model, train), "p_val": predict(model, val)})
        print(f"  seed {seed}: epoch 0 mean P train {details[0][3]:.4f} val {details[0][4]:.4f}; "
              f"best epoch {best_epoch}, stop {stop_epoch}, best val loss {best_loss:.6f}")

    p_train = average([r["p_train"] for r in runs])
    p_val = average([r["p_val"] for r in runs])
    decisions = [decide(p) for p in p_val]

    pred = pd.DataFrame({"order_id": val_df.order_id, "label": val_df.label,
                         **{f"p_seed_{r['seed']}": r["p_val"] for r in runs}, "p_mean": p_val, "decision": decisions})
    pred.round(10).to_csv(OUT / "validation_predictions.csv", index=False)

    labels = val_df.label.astype(int).tolist()
    per_seed = {r["seed"]: measures(list(zip(r["p_val"], labels)), THRESHOLD_FLOAT) for r in runs}
    avg = measures(list(zip(p_val, labels)), THRESHOLD_FLOAT)
    assert avg["accepted"] == decisions.count(ACCEPT), "measures and decisions disagree"
    all_same = avg["accepted"] in (0, len(val_df))
    run1_seeds, run1_avg = run1_summary(labels)

    model = BiLSTMFilter(P["hidden"], P["layers"], P["dropout"])
    (OUT / "config.json").write_text(json.dumps({
        "model": "Bi-LSTM filter, Algorithm 3.7 (Section 3.4.4, Table 3.2), run 2",
        "change_from_run_1": "dense layer bias set to ln(train wins / train losses) after the model is built, "
                             "in place, without a random draw; nothing else changed",
        "init_bias": {"rule": "ln(train wins / train losses)", "train_wins": wins, "train_losses": losses,
                      "value": init_bias, "sigmoid": wins / (wins + losses)},
        "architecture": {"input_channels": 3, "sequence_steps": params.SEQ_DAYS, "hidden": P["hidden"],
                         "layers": P["layers"], "bidirectional": True,
                         "joined_state": "final forward state and final backward state, concatenated (2 x hidden)",
                         "static_inputs": STATIC, "dense_inputs": 2 * P["hidden"] + len(STATIC),
                         "dropout": P["dropout"], "output": "sigmoid = P(win)", "weights": weight_count(model)},
        "sequence_columns": step_columns(),
        "training": {"loss": "BCE, mean over the batch, no class weighting", "optimiser": "Adam", "lr": P["lr"],
                     "batch": P["batch"], "max_epochs": P["max_epochs"], "patience": P["patience"],
                     "improvement": "strictly lower validation loss",
                     "losses_logged": "train and validation, eval mode (no dropout), full set, from epoch 0",
                     "epoch_0": "before any training; logged only, never a candidate for the best epoch",
                     "restore": "weights of the best epoch", "weights_updated_on": f"train ({len(train_df)} orders)",
                     "early_stopping_on": f"validation ({len(val_df)} orders)"},
        "seeds": params.SEEDS,
        "determinism": {"seeded": ["torch", "numpy", "random", "batch order (torch.Generator)"], "device": "cpu",
                        "use_deterministic_algorithms": True, "threads": 1},
        "filter": {"p_win": "64-bit average of the seeds' probabilities", "threshold": str(params.THRESHOLD),
                   "threshold_float": THRESHOLD_FLOAT, "accept": "P(win) >= threshold_float"},
        "weights_files": [f"bilstm_seed_{s}.pt" for s in params.SEEDS],
        "torch": torch.__version__,
    }, indent=2) + "\n", encoding="utf-8")

    # ---- figure ----
    fig, ax = plt.subplots(figsize=(9, 5))
    for r, colour in zip(runs, plt.rcParams["axes.prop_cycle"].by_key()["color"]):
        e, t, v, _, _ = zip(*r["details"])
        ax.plot(e, v, color=colour, label=f"seed {r['seed']} validation")
        ax.plot(e, t, color=colour, linestyle="--", alpha=0.7, label=f"seed {r['seed']} train")
        ax.plot(r["best_epoch"], r["best_loss"], "o", color=colour)
    ax.set_xlabel("Epoch (0 = before training)")
    ax.set_ylabel("BCE loss (eval mode)")
    ax.set_title("Bi-LSTM run 2 loss per epoch (dot = best epoch, restored)")
    ax.legend(fontsize=7, ncol=2)
    fig.tight_layout()
    fig.savefig(OUT / "loss_curves.png", dpi=150)

    # ---- report ----
    aurocs = [float(m["auroc"]) for m in per_seed.values()]
    accepted = [m["accepted"] for m in per_seed.values()]
    spread = [["AUROC", f"{statistics.mean(aurocs):.3f}", f"{statistics.pstdev(aurocs):.3f}",
               ", ".join(f"{a:.3f}" for a in aurocs)],
              ["Accepted", f"{statistics.mean(accepted):.1f}", f"{statistics.pstdev(accepted):.1f}",
               ", ".join(str(a) for a in accepted)]]
    for name, m in [*((f"seed {s}", m) for s, m in per_seed.items()), ("5-seed average", avg)]:
        print(f"  {name:<14} accepted {m['accepted']:>2}, win rate {frac(m['accepted_win_rate'])}, AUROC {frac(m['auroc'])}")
    compare = [[f"seed {r['seed']}", run1_seeds[r["seed"]]["best_epoch"], r["best_epoch"],
                run1_seeds[r["seed"]]["stop_epoch"], r["stop_epoch"], f"{run1_seeds[r['seed']]['best_loss']:.6f}",
                f"{r['best_loss']:.6f}", run1_seeds[r["seed"]]["accepted"], per_seed[r["seed"]]["accepted"]]
               for r in runs]
    warning = ([f"> **Warning:** the 5-seed average {'accepts' if avg['accepted'] else 'rejects'} every one of the "
                f"{len(val_df)} validation orders. Run 2 is final: no setting was changed.", ""] if all_same else [])
    lines = [
        "# Layer 2: Bi-LSTM Report, run 2", "",
        "Written by `layer2/bilstm/run_bilstm.py`. Bi-LSTM filter (Section 3.4.4, Algorithm 3.7, Table 3.2), "
        "run 2, trained once per seed and frozen. Run 1 is kept unchanged in `layer2/bilstm/run1/`. The test split "
        "is not read. Tests: `../bilstm_test_report.md`. Settings: `config.json`. Loss curves: `loss_curves.png`.", "",
        *warning,
        f"**Result:** on the {len(val_df)} validation orders, the 5-seed average accepts {avg['accepted']} and "
        f"rejects {avg['rejected']}; accepted win rate {frac(avg['accepted_win_rate'])} against "
        f"{frac(avg['overall_win_rate'])} for all validation orders; AUROC {frac(avg['auroc'])}.", "",
        "## Setup", "",
        f"- **The only change from run 1:** after each seed's model is built, the dense layer's bias is set to "
        f"ln(train wins / train losses) = ln({wins}/{losses}) = {init_bias:.6f} (sigmoid = {wins}/{wins + losses} = "
        f"{wins / (wins + losses):.4f}), in place and without a random draw. Every other starting weight, the "
        "dropout masks and the batch order follow the same random stream as run 1.",
        f"- Input: `layer2/bilstm_features/bilstm_features.csv`: {len(train_df)} train orders ({wins} wins), "
        f"{len(val_df)} validation orders ({int(val_df.label.sum())} wins). Step t of the sequence is "
        "(z_dxy_t, z_spx_t, z_tnx_t); statics: direction, origin, x2, z_zone_size_atr.",
        f"- Model: bidirectional LSTM (3 inputs, hidden {P['hidden']}, {P['layers']} layer); final forward and "
        f"backward states joined ({2 * P['hidden']}) plus the 4 statics ({2 * P['hidden'] + 4}), dropout "
        f"{P['dropout']}, one dense layer, sigmoid. {weight_count(model):,} weights.",
        f"- Training: BCE (no class weighting), Adam lr {P['lr']}, batch {P['batch']}, weights updated on train "
        f"only. Early stopping on validation loss: strictly lower is an improvement, patience {P['patience']}, "
        f"max {P['max_epochs']} epochs, best epoch's weights restored. Seeds {params.SEEDS}, CPU, deterministic; "
        f"torch {torch.__version__}.",
        "- Losses are measured in eval mode (no dropout) over the full set, train and validation alike, from epoch 0 "
        "(before any training). Epoch 0 is logged only; it is never a candidate for the best epoch.",
        f"- Filter: P(win) = 64-bit average of the 5 seeds; ACCEPT when P ≥ float(1/3) = {THRESHOLD_FLOAT!r}. "
        "Measures are Baseline B's own (`layer2/baseline_b/naive_bayes.py`), with the same threshold value; AUROC "
        "counts a tied pair as half.",
        "- Validation chose each seed's best epoch, so the validation measures are not from untouched data.", "",
        "## Epoch 0 (before training)", "",
        *md_table(["Seed", "Train loss", "Validation loss", "Mean P(win), train", "Mean P(win), validation"],
                  [[r["seed"], f"{r['details'][0][1]:.6f}", f"{r['details'][0][2]:.6f}", f"{r['details'][0][3]:.4f}",
                    f"{r['details'][0][4]:.4f}"] for r in runs]), "",
        "## Training per seed", "",
        *md_table(["Seed", "Best epoch", "Stopping epoch", "Best validation loss", "Train loss at the best epoch"],
                  [[r["seed"], r["best_epoch"], r["stop_epoch"], f"{r['best_loss']:.6f}", f"{r['train_loss_at_best']:.6f}"]
                   for r in runs]), "",
        "Every epoch of every seed, with the mean P(win) on train and validation: `epoch_log_seed_<seed>.csv`.", "",
        f"## Validation ({len(val_df)} orders, {int(val_df.label.sum())} wins)", "",
        *md_table(["Run", "Accepted", "Rejected", "Accepted win rate", "Precision", "Recall", "F1", "AUROC"],
                  [*(metric_row(f"seed {s}", m) for s, m in per_seed.items()), metric_row("**5-seed average**", avg)]), "",
        "Confusion matrix of the 5-seed average:", "",
        *md_table(["", "Win", "Loss", "Total"], [
            ["Accepted", avg["tp"], avg["fp"], avg["accepted"]],
            ["Rejected", avg["fn"], avg["tn"], avg["rejected"]],
            ["**Total**", avg["tp"] + avg["fn"], avg["fp"] + avg["tn"], len(val_df)]]), "",
        "## Spread across seeds", "",
        "Mean and population std (divide by n) over the 5 seeds.", "",
        *md_table(["Measure", "Mean", "Std", "Per seed (1 to 5)"], spread), "",
        "## P(win) of the 5-seed average", "",
        *md_table(["Split", "Orders", "Min", "Median", "Max", "At or above 1/3"],
                  [p_summary(TRAIN, p_train), p_summary(VALIDATION, p_val)]), "",
        "Every validation order's probabilities and decision: `validation_predictions.csv`.", "",
        "## Run 1 vs run 2", "",
        "Run 1's figures are read from its own files in `layer2/bilstm/run1/`.", "",
        *md_table(["Seed", "Best epoch, run 1", "Best epoch, run 2", "Stopping epoch, run 1", "Stopping epoch, run 2",
                   "Best validation loss, run 1", "Best validation loss, run 2", "Accepted, run 1", "Accepted, run 2"],
                  compare), "",
        *md_table(["5-seed average", "Accepted", "Accepted win rate", "AUROC"], [
            ["Run 1", run1_avg["accepted"], f"{run1_avg['tp']}/{run1_avg['accepted']} = {frac(run1_avg['accepted_win_rate'])}",
             frac(run1_avg["auroc"])],
            ["Run 2", avg["accepted"], f"{avg['tp']}/{avg['accepted']} = {frac(avg['accepted_win_rate'])}",
             frac(avg["auroc"])]]), "",
    ]
    (OUT / "bilstm_report.md").write_text("\n".join(lines), encoding="utf-8")
    print("Wrote run2/: the weights, config.json, epoch logs, loss_curves.png, validation_predictions.csv and bilstm_report.md")
    if all_same:
        print(f"WARNING: the 5-seed average {'accepts' if avg['accepted'] else 'rejects'} every validation order")


if __name__ == "__main__":
    main()
