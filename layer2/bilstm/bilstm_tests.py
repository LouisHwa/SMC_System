"""
Tests for the Bi-LSTM training (same approach as before) and
layer2/bilstm/bilstm_test_report.md.

Run from the repo root with .venv active:
    python layer2/bilstm/bilstm_tests.py

Each expected output was worked out by hand and fixed in the plan before the
code was run. An expected output is never changed to match the code. Exit code
1 if any test fails. BL-06 to BL-08 train on a small made-up dataset (40 train
and 10 validation orders from a fixed generator), never on real orders.
"""

import math
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd
import torch

from layer1.scripts import params
from layer2.bilstm.data import load, to_tensors
from layer2.bilstm.filter import THRESHOLD_FLOAT, average, decide
from layer2.bilstm.model import BiLSTMFilter, weight_count
from layer2.bilstm.train import LOSS, EarlyStopping, eval_loss, predict, start_bias, start_model, train_seed

REPORT = ROOT / "layer2" / "bilstm" / "bilstm_test_report.md"
FEATURES = ROOT / "layer2" / "bilstm_features" / "bilstm_features.csv"
RUN1_SEED1 = ROOT / "layer2" / "bilstm" / "run1" / "bilstm_seed_1.pt"
REAL_P = {"hidden": params.HIDDEN, "layers": params.NUM_LAYERS, "dropout": params.DROPOUT, "lr": params.LR,
          "batch": params.BATCH, "max_epochs": params.MAX_EPOCHS, "patience": params.PATIENCE}


def bl01():
    row = {"order_id": 1, "split": "train", "label": 1}
    for c, base in (("dxy", 100), ("spx", 200), ("tnx", 300)):
        for t in range(1, 21):
            row[f"{c}_{t:02d}"] = -1                     # raw columns must not be used
            row[f"z_{c}_{t:02d}"] = base + t
    row.update({"direction": 1, "origin": 0, "x2": 1, "zone_size_atr": -1, "z_zone_size_atr": -0.5})
    seq, static, _ = to_tensors(pd.DataFrame([row]))
    step = lambda t: "(" + ", ".join(f"{v:g}" for v in seq[0, t - 1].tolist()) + ")"
    return [("shape", "20 x 3", f"{seq.shape[1]} x {seq.shape[2]}"),
            ("step 1", "(101, 201, 301)", step(1)), ("step 2", "(102, 202, 302)", step(2)),
            ("step 20", "(120, 220, 320)", step(20)),
            ("statics", "(1, 0, 1, -0.5)", "(" + ", ".join(f"{v:g}" for v in static[0].tolist()) + ")")]


def bl02():
    m = BiLSTMFilter(16, 1, 0.3)
    return [("LSTM", "2688", str(weight_count(m.lstm))), ("dense layer", "37", str(weight_count(m.dense))),
            ("total", "2725", str(weight_count(m)))]


def bl03():
    pairs = [(0.5, 1), (0.8, 1), (0.8, 0), (0.25, 0)]
    out = [(f"({p}, {y})", exp, f"{LOSS(torch.tensor([p]), torch.tensor([float(y)])).item():.4f}")
           for (p, y), exp in zip(pairs, ["0.6931", "0.2231", "1.6094", "0.2877"])]
    batch = LOSS(torch.tensor([p for p, _ in pairs]), torch.tensor([float(y) for _, y in pairs])).item()
    return out + [("batch mean of the four", "0.7034", f"{batch:.4f}")]


def stopping(losses, patience, max_epochs):
    """The same loop as train_seed, on made-up validation losses."""
    s = EarlyStopping(patience)
    for epoch, loss in enumerate(losses[:max_epochs], 1):
        if s.step(epoch, loss):
            break
    return f"best epoch {s.best_epoch}, best loss {s.best_loss:.2f}, stop epoch {epoch}"


def toy(n, gen_seed):
    g = torch.Generator().manual_seed(gen_seed)
    seq = torch.randn(n, 20, 3, generator=g)
    static = torch.cat([torch.randint(0, 2, (n, 3), generator=g).float(), torch.randn(n, 1, generator=g)], 1)
    label = (torch.rand(n, generator=g) < 0.4).float()
    return seq, static, label


TOY_TRAIN, TOY_VAL = toy(40, 101), toy(10, 202)
TOY_P = {"hidden": 16, "layers": 1, "dropout": 0.3, "lr": 0.001, "batch": 32, "max_epochs": 6, "patience": 2}


def bl06():
    model, log, best_epoch, best_loss, _ = train_seed(1, TOY_TRAIN, TOY_VAL, TOY_P)
    diff = abs(eval_loss(model, TOY_VAL) - dict((e, v) for e, _, v in log)[best_epoch])
    return [("restored model's validation loss vs logged best", "equal", "equal" if diff < 1e-6 else f"differs by {diff}")]


def bl07():
    p = {**TOY_P, "max_epochs": 2, "patience": 10}
    run = lambda seed: torch.tensor(predict(train_seed(seed, TOY_TRAIN, TOY_VAL, p)[0], TOY_VAL))
    a, b, c = run(1), run(1), run(2)
    same, other = (a - b).abs().max().item(), (a - c).abs().max().item()
    return [("seed 1 twice", "identical", "identical" if same == 0 else f"max difference {same}"),
            ("seed 1 vs seed 2", "different", "different" if other > 0 else "identical")]


def bl08():
    p = {**TOY_P, "max_epochs": 1}
    flipped = (TOY_VAL[0], TOY_VAL[1], 1 - TOY_VAL[2])
    m1, log1, *_ = train_seed(1, TOY_TRAIN, TOY_VAL, p)
    m2, log2, *_ = train_seed(1, TOY_TRAIN, flipped, p)
    same = all(torch.equal(a, b) for a, b in zip(m1.state_dict().values(), m2.state_dict().values()))
    return [("weights after the epoch", "identical", "identical" if same else "different"),
            ("validation loss", "different", "different" if log1[0][2] != log2[0][2] else "identical")]


def bl09():
    show = lambda p: f"{p:.4f}, {decide(p)}"
    above = average([[0.30], [0.35], [0.40], [0.30], [0.35]])[0]
    below = average([[0.30], [0.30], [0.35], [0.35], [0.30]])[0]
    return [("average above", "0.3400, ACCEPT", show(above)), ("average below", "0.3200, REJECT", show(below)),
            ("exactly at the threshold (0.3333333333333333)", "ACCEPT", decide(THRESHOLD_FLOAT)),
            ("the next decimal below it", "REJECT", decide(math.nextafter(THRESHOLD_FLOAT, 0)))]


def bl10():
    return [("ln(52/100)", "-0.6539", f"{start_bias([1.0] * 52 + [0.0] * 100):.4f}")]


def bl11():
    bias = start_model(1, REAL_P, start_bias([1.0] * 52 + [0.0] * 100)).dense.bias
    return [("dense bias", "-0.6539", f"{bias.item():.4f}"), ("sigmoid(bias)", "0.3421", f"{torch.sigmoid(bias).item():.4f}")]


def bl12():
    plain = start_model(1, REAL_P)
    rng_plain = torch.get_rng_state()
    biased = start_model(1, REAL_P, start_bias([1.0] * 52 + [0.0] * 100))
    rng_biased = torch.get_rng_state()
    a, b = plain.state_dict(), biased.state_dict()
    others = [k for k in a if k != "dense.bias"]
    n = sum(a[k].numel() for k in others)
    same = all(torch.equal(a[k], b[k]) for k in others)
    return [("other starting weights", "identical (2724 values)", f"{'identical' if same else 'different'} ({n} values)"),
            ("random generator state afterwards", "identical", "identical" if torch.equal(rng_plain, rng_biased) else "different"),
            ("dense bias", "different", "identical" if torch.equal(a["dense.bias"], b["dense.bias"]) else "different")]


def bl13():
    df = load(FEATURES)
    train, val = to_tensors(df[df.split == "train"]), to_tensors(df[df.split == "validation"])
    model = train_seed(1, train, val, REAL_P, init_bias=None, details=[])[0]
    run1 = BiLSTMFilter(REAL_P["hidden"], REAL_P["layers"], REAL_P["dropout"])
    run1.load_state_dict(torch.load(RUN1_SEED1, weights_only=True))
    same_w = all(torch.equal(x, y) for x, y in zip(model.state_dict().values(), run1.state_dict().values()))
    same_p = (predict(model, val) == predict(run1, val)).all()
    return [("weights vs run1/bilstm_seed_1.pt", "identical", "identical" if same_w else "different"),
            ("validation probabilities", "identical", "identical" if same_p else "different")]


# (id, group, case, input text, function returning [(check, expected, actual)])
TESTS = [
    ("BL-01", "Data", "Reshape: step t = (z_dxy_t, z_spx_t, z_tnx_t), and the 4 statics",
     "z_dxy_t = 100 + t, z_spx_t = 200 + t, z_tnx_t = 300 + t; raw columns -1; direction 1, origin 0, x2 1, "
     "z_zone_size_atr -0.5", bl01),
    ("BL-02", "Model", "Weight count by hand",
     "Per direction 4·16·3 + 4·16·16 + 64 + 64 = 1,344; two directions 2,688; dense 36 + 1 = 37", bl02),
    ("BL-03", "Training", "BCE by hand", "(0.5, 1), (0.8, 1), (0.8, 0), (0.25, 0)", bl03),
    ("BL-04", "Training", "Early stopping, patience 3: ties do not count, an improvement resets",
     "Validation losses 0.70, 0.65, 0.66, 0.65, 0.64, 0.64, 0.67, 0.66 (max 10 epochs)",
     lambda: [("result", "best epoch 5, best loss 0.64, stop epoch 8",
               stopping([0.70, 0.65, 0.66, 0.65, 0.64, 0.64, 0.67, 0.66], 3, 10))]),
    ("BL-05", "Training", "Early stopping at the maximum", "Patience 3, max 5 epochs; losses 0.9, 0.8, 0.7, 0.6, 0.5",
     lambda: [("result", "best epoch 5, best loss 0.50, stop epoch 5", stopping([0.9, 0.8, 0.7, 0.6, 0.5], 3, 5))]),
    ("BL-06", "Training", "The best epoch's weights are restored",
     "Made-up data, seed 1, patience 2, max 6 epochs", bl06),
    ("BL-07", "Training", "Same seed twice gives identical probabilities; a different seed does not",
     "Made-up data, 2 epochs, seeds 1, 1 and 2", bl07),
    ("BL-08", "Training", "Validation labels changed: the weights after an epoch are unchanged",
     "Made-up data, seed 1, 1 epoch, validation labels as given and flipped", bl08),
    ("BL-09", "Filter", "Averaging and the threshold, equality counts as ACCEPT",
     "Five runs' P: 0.30, 0.35, 0.40, 0.30, 0.35 and 0.30, 0.30, 0.35, 0.35, 0.30; threshold float(1/3)", bl09),
    ("BL-10", "Run 2 bias", "The starting bias by hand", "52 wins and 100 losses: ln(52/100) = ln 0.52", bl10),
    ("BL-11", "Run 2 bias", "With the bias set and nothing trained, sigmoid(bias) = the train win rate",
     "Seed 1 starting model; sigmoid(ln r) = r / (1 + r) = 0.52 / 1.52 = 52/152", bl11),
    ("BL-12", "Run 2 bias", "The other starting weights are identical with and without the bias step",
     "Seed 1 starting model, built without and with the bias step", bl12),
    ("BL-13", "Run 2 bias", "With the bias switched off, the code reproduces run 1 exactly",
     "Seed 1, real train and validation orders, init_bias=None, epoch-0 logging on; against run1/bilstm_seed_1.pt",
     bl13),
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
        "# Layer 2: Bi-LSTM Test Report", "",
        "Written by `layer2/bilstm/bilstm_tests.py`. Bi-LSTM training (Section 3.4.4, Algorithm 3.7). Every "
        "expected output was worked out by hand and fixed in the plan before the first run; none was changed to "
        "match the code.", "",
        f"**Result: {passed} of {len(results)} tests pass.**", "",
        "## Setup", "",
        "- BL-06 to BL-08 train on made-up data (40 train and 10 validation orders from a fixed generator), never "
        "on real orders. Settings there: hidden 16, 1 layer, dropout 0.3, lr 0.001, batch 32.",
        "- BCE: loss = −[y·ln P + (1 − y)·ln(1 − P)], mean over the batch, rounded to 4 decimals.",
        "- Early stopping: epochs count from 1; only a strictly lower validation loss is an improvement; "
        "stop at best epoch + patience, or at the maximum.",
        f"- Threshold: float(1/3) = {THRESHOLD_FLOAT!r}; ACCEPT when P is at or above it.", "",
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
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
