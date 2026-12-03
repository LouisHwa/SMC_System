"""
The three configurations' decisions on each test order (Chapter 5).

A (Layer 1 alone) accepts every order. B (Baseline B) looks up the frozen
8-row table in layer2/baseline_b/baseline_b_model.json and accepts when the
exact fraction P(win) >= 1/3; the result must equal the decision stored in the
table. C (Bi-LSTM, run 2) averages the 5 frozen run 2 models' probabilities and
decides with the frozen layer2/bilstm/filter.py (P >= float(1/3)).
"""

import json
from fractions import Fraction

import torch

from layer1.scripts import params
from layer2.bilstm.data import to_tensors
from layer2.bilstm.filter import ACCEPT, REJECT, average, decide
from layer2.bilstm.model import BiLSTMFilter
from layer2.bilstm.train import predict


def b_table(root):
    """{(X1, X2): (P(win) as a Fraction, decision)} with every decision rechecked."""
    model = json.loads((root / "layer2" / "baseline_b" / "baseline_b_model.json").read_text(encoding="utf-8"))
    table = {}
    for r in model["table"]:
        p = Fraction(r["p_win"])
        decision = decide_b(p)
        assert decision == r["decision"], f"Baseline B table row {r['X1']} {r['X2']} disagrees with its own decision"
        table[(r["X1"], r["X2"])] = (p, decision)
    return table


def decide_b(p):
    return ACCEPT if p >= params.THRESHOLD else REJECT


def c_models(root):
    models = []
    for s in params.SEEDS:
        m = BiLSTMFilter(params.HIDDEN, params.NUM_LAYERS, params.DROPOUT)
        m.load_state_dict(torch.load(root / "layer2" / "bilstm" / "run2" / f"bilstm_seed_{s}.pt", weights_only=True))
        models.append(m)
    return models


def c_probabilities(models, feat):
    """Each model's P(win) per order, and their 64-bit average."""
    data = to_tensors(feat)
    per_seed = [predict(m, data) for m in models]
    return per_seed, average(per_seed)


def decide_c(p):
    return decide(p)
