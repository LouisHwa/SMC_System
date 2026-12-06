"""
The three filters on one order (Batch 2), with the frozen models only:
A accepts every order; B looks up the frozen Naive Bayes table
(layer2/baseline_b/baseline_b_model.json) and accepts when P(win) >= 1/3;
C averages the 5 frozen run 2 Bi-LSTM models and accepts when P(win) >=
float(1/3). The functions are the back-test's own (backtest/decisions.py).
Only live_params.FILTER counts; all three are logged.
"""

import json

from backtest.decisions import b_table, c_models, c_probabilities, decide_c
from live_demo import live_params as lp

ACCEPT = "ACCEPT"
KEY = {"all": "A", "naive_bayes": "B", "bilstm": "C"}


class Filters:
    def __init__(self):
        self.table = b_table(lp.ROOT)
        self.models = c_models(lp.ROOT)
        self.norm = json.loads((lp.ROOT / "layer2" / "bilstm_features" / "normalisation.json")
                               .read_text(encoding="utf-8"))["parameters"]

    def decide(self, feat):
        """feat: one-row features DataFrame (live_demo.features.order_features)."""
        x1, x2 = feat.X1.iloc[0], feat.X2.iloc[0]
        p_b, d_b = self.table[(x1, x2)]
        per_seed, p_c = c_probabilities(self.models, feat)
        out = {"A": ACCEPT, "B": d_b, "C": decide_c(p_c[0]), "p_b": str(p_b), "p_b_decimal": float(p_b),
               "p_c_seeds": [float(p[0]) for p in per_seed], "p_c": float(p_c[0]), "X1": x1, "X2": x2,
               "zone_size_atr": float(feat.zone_size_atr.iloc[0])}
        out["counts"] = KEY[lp.FILTER]
        out["decision"] = out[out["counts"]]
        return out
