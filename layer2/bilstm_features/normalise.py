"""
Bi-LSTM feature normalisation (Section 3.4.3): z-scores fitted on the train
split only.

One mean and population std (divide by n) per sequence channel, pooled over
every step of every train order, and one for zone_size_atr. fit receives all
rows and keeps the train rows itself, so validation rows can never change the
parameters. The binary features (direction, origin, x2) are not scaled.
"""

CHANNELS = ["dxy", "spx", "tnx"]
BINARY = ["direction", "origin", "x2"]


def stats(values):
    mean = sum(values) / len(values)
    std = (sum((v - mean) ** 2 for v in values) / len(values)) ** 0.5
    return {"mean": mean, "std": std, "n": len(values)}


def fit(rows):
    """rows: dicts with 'split', 'seq' [(dxy, spx, tnx) per step] and 'zone_size_atr'."""
    train = [r for r in rows if r["split"] == "train"]
    params = {name: stats([step[c] for r in train for step in r["seq"]]) for c, name in enumerate(CHANNELS)}
    params["zone_size_atr"] = stats([r["zone_size_atr"] for r in train])
    return params


def z(value, p):
    return (value - p["mean"]) / p["std"]


def apply(row, params):
    """The normalised copy of one row: z-scored sequence and zone size, binaries unchanged."""
    return {
        "seq": [tuple(z(step[c], params[name]) for c, name in enumerate(CHANNELS)) for step in row["seq"]],
        "zone_size_atr": z(row["zone_size_atr"], params["zone_size_atr"]),
        **{b: row[b] for b in BINARY},
    }
