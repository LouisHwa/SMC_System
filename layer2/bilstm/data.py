"""
Bi-LSTM inputs from layer2/bilstm_features/bilstm_features.csv (Section 3.4.4).

The CSV holds the normalised sequence channel by channel (z_dxy_01..20, then
z_spx_01..20, then z_tnx_01..20), so step t is rebuilt as (z_dxy_t, z_spx_t,
z_tnx_t): a 20 x 3 sequence per order. The statics are direction, origin, x2
and z_zone_size_atr. Only the train and validation splits may be present.
"""

import numpy as np
import pandas as pd
import torch

from layer1.scripts.params import SEQ_DAYS

CHANNELS = ["dxy", "spx", "tnx"]
STATIC = ["direction", "origin", "x2", "z_zone_size_atr"]
SPLITS = {"train", "validation"}


def step_columns(n=SEQ_DAYS):
    """[[z_dxy_01, z_spx_01, z_tnx_01], ..., [z_dxy_n, z_spx_n, z_tnx_n]]"""
    return [[f"z_{c}_{t:02d}" for c in CHANNELS] for t in range(1, n + 1)]


def load(path):
    df = pd.read_csv(path)
    assert set(df.split) <= SPLITS, f"unexpected split in {path}: {set(df.split) - SPLITS}"
    return df


def to_tensors(df, n=SEQ_DAYS):
    """(sequences N x n x 3, statics N x 4, labels N), all float32."""
    seq = np.stack([df[cols].to_numpy(dtype=np.float32) for cols in step_columns(n)], axis=1)
    static = df[STATIC].to_numpy(dtype=np.float32)
    label = df["label"].to_numpy(dtype=np.float32)
    return torch.from_numpy(seq), torch.from_numpy(static), torch.from_numpy(label)
