"""
Inputs of the orders for the back-test (Chapter 5), built with the frozen code only.

X1 and X2 come from Baseline B's layer2/baseline_b/features.py (VOL_MA candles).
The Bi-LSTM inputs come from layer2/bilstm_features/: build_sequence (each
series' own closes known at the open of the confirmation candle), atr_series
and zone_size_atr (Layer 1's ATR), and apply with the frozen
normalisation.json. This file holds only the joins (order -> zone -> break ->
move start), the same joins as layer2/baseline_b/run_baseline_b.py and
layer2/bilstm_features/run_bilstm_features.py. Values are rounded to 6 decimals
(X2's averages to 2), as in the frozen feature files, so the test orders get
exactly the processing the model was trained on. glue_check rebuilds the train
and validation rows and compares them with the frozen files before the test
split is read.
"""

import json

import pandas as pd

from layer1.scripts import params
from layer2.baseline_b.features import x1, x2
from layer2.bilstm_features.normalise import BINARY, CHANNELS, apply
from layer2.bilstm_features.sequence import build_sequence
from layer2.bilstm_features.static import DIRECTION, ORIGIN, X2, atr_series, zone_size_atr


def seq_cols(prefix=""):
    return [f"{prefix}{c}_{s:02d}" for c in CHANNELS for s in range(1, params.SEQ_DAYS + 1)]


BILSTM_COLS = ["order_id", "split", "label", *seq_cols(), *BINARY, "zone_size_atr", *seq_cols("z_"), "z_zone_size_atr"]
B_COLS = ["X1", "ma_start", "ma_break", "X2"]


def load_inputs(root):
    data = root / "data" / "interim" / "data_interim"
    m15 = pd.read_csv(data / "XAUUSD_M15_20220701_20260930.csv", usecols=["time", "high", "low", "close", "tickvol"])
    series = []
    for c in CHANNELS:
        df = pd.read_csv(data / f"{c.upper()}_D1_20220701_20260930.csv", usecols=["Date", "available_from", "Close"])
        series.append(list(df[["Date", "available_from", "Close"]].itertuples(index=False, name=None)))
    out = root / "layer1" / "output"
    zones = pd.read_csv(out / "zones.csv")[["k_time", "direction", "break_time", "top", "bottom"]]
    breaks = pd.read_csv(out / "breaks_m15.csv")[["time", "move_start"]].rename(columns={"time": "break_time"})
    norm = json.loads((root / "layer2" / "bilstm_features" / "normalisation.json").read_text(encoding="utf-8"))
    return {"m15": m15, "index": {t: i for i, t in enumerate(m15.time)}, "tickvol": list(m15.tickvol),
            "atr": atr_series(m15.high, m15.low, m15.close), "series": series, "zones": zones, "breaks": breaks,
            "norm": norm["parameters"]}


def build(labels, inp):
    """labels: the rows of labels.csv to build. Returns (features DataFrame, orders without enough history)."""
    df = labels.merge(inp["zones"], on=["k_time", "direction"], how="left").merge(inp["breaks"], on="break_time", how="left")
    assert len(df) == len(labels) and df.move_start.notna().all() and df.top.notna().all(), "an order has no zone or break"
    index, n = inp["index"], params.SEQ_DAYS
    records, short = [], []
    for o in df.itertuples(index=False):
        vol = x2(inp["tickvol"], index[o.move_start], index[o.break_time], params.VOL_MA)
        seq = build_sequence(inp["series"], o.confirm_time, n)
        if vol is None or seq is None:
            short.append({"order_id": o.order_id, "split": o.split, "confirm_time": o.confirm_time,
                          "missing": ", ".join(s for s, v in (("X2", vol), ("sequence", seq)) if v is None)})
            continue
        row = {"seq": seq[1], "direction": DIRECTION[o.direction], "origin": ORIGIN[o.origin_type], "x2": X2[vol[2]],
               "zone_size_atr": zone_size_atr(o.top, o.bottom, inp["atr"][index[o.k_time]])}
        z = apply(row, inp["norm"])
        flat = [step[c] for c in range(len(CHANNELS)) for step in row["seq"]]
        zflat = [step[c] for c in range(len(CHANNELS)) for step in z["seq"]]
        records.append([o.order_id, o.split, o.label, *flat, *(row[b] for b in BINARY), row["zone_size_atr"],
                        *zflat, z["zone_size_atr"], x1(o.direction, o.origin_type), round(vol[0], 2),
                        round(vol[1], 2), vol[2]])
    feat = pd.DataFrame(records, columns=BILSTM_COLS + B_COLS)
    numeric = [c for c in BILSTM_COLS if c not in ("order_id", "split", "label")]
    feat[numeric] = feat[numeric].round(6)
    return feat, short


def glue_check(root, inp):
    """Rebuild the train and validation rows and compare them with the frozen feature files.
    Returns (rows compared, [mismatch descriptions])."""
    labels = pd.read_csv(root / "layer2" / "labelling" / "labels.csv")
    labels = labels[labels.split.isin(["train", "validation"])]
    feat, short = build(labels, inp)
    frozen = pd.read_csv(root / "layer2" / "bilstm_features" / "bilstm_features.csv")
    frozen_b = pd.read_csv(root / "layer2" / "baseline_b" / "features.csv")
    bad = [f"order {s['order_id']}: no {s['missing']}" for s in short]
    if list(feat.order_id) != list(frozen.order_id) or list(feat.order_id) != list(frozen_b.order_id):
        return len(feat), bad + ["the order lists differ"]
    for c in BILSTM_COLS:
        if c in ("order_id", "split", "label"):
            if list(feat[c]) != list(frozen[c]):
                bad.append(f"column {c} differs")
        elif (feat[c] - frozen[c]).abs().max() > 1e-9:
            bad.append(f"column {c}: largest difference {(feat[c] - frozen[c]).abs().max()}")
    for c in B_COLS:
        same = list(feat[c]) == list(frozen_b[c]) if c in ("X1", "X2") else (feat[c] - frozen_b[c]).abs().max() <= 1e-9
        if not same:
            bad.append(f"Baseline B column {c} differs")
    return len(feat), bad
