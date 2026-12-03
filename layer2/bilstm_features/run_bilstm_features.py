"""
Bi-LSTM features (Section 3.4.3) for the train and validation orders: a
20 x 3 cross-market sequence and 4 static features per order, z-scored with
parameters fitted on the train split only. Writes, in layer2/bilstm_features/:
bilstm_features.csv, normalisation.json and bilstm_features_report.md.

Run from the repo root with .venv active, after bilstm_features_tests.py passes:
    python layer2/bilstm_features/run_bilstm_features.py

Read-only on layer1/output/, layer2/labelling/, layer2/baseline_b/ and the
interim data. The sequence uses each series' own daily closes (interim DXY,
SPX and TNX files, after I5) known at the open of the confirmation candle;
the M15 file is used for ATR14 only. The test split is filtered out before
anything else is read: its features are built once, at the back-test, with
this frozen code and normalisation.json (its X2 with Baseline B's frozen
features.py).
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd

from layer1.scripts import params
from layer2.bilstm_features.normalise import BINARY, CHANNELS, apply, fit, stats
from layer2.bilstm_features.sequence import build_sequence, mismatched_steps
from layer2.bilstm_features.static import DIRECTION, ORIGIN, X2, atr_series, zone_size_atr

LABELS = ROOT / "layer2" / "labelling" / "labels.csv"
BASELINE_B = ROOT / "layer2" / "baseline_b" / "features.csv"
ZONES = ROOT / "layer1" / "output" / "zones.csv"
DATA = ROOT / "data" / "interim" / "data_interim"
M15_FILE = DATA / "XAUUSD_M15_20220701_20260930.csv"
SERIES_FILES = {c: DATA / f"{c.upper()}_D1_20220701_20260930.csv" for c in CHANNELS}
OUT_DIR = ROOT / "layer2" / "bilstm_features"
FEATURES, NORM, REPORT = OUT_DIR / "bilstm_features.csv", OUT_DIR / "normalisation.json", OUT_DIR / "bilstm_features_report.md"
TRAIN, VALIDATION = "train", "validation"


def seq_cols(prefix=""):
    return [f"{prefix}{c}_{s:02d}" for c in CHANNELS for s in range(1, params.SEQ_DAYS + 1)]


def md_table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    return out + ["| " + " | ".join(str(v) for v in r) + " |" for r in rows] if rows else ["None."]


def load_orders():
    labels = pd.read_csv(LABELS)
    labels = labels[labels.split.isin([TRAIN, VALIDATION])].copy()    # the test split is never read further
    assert set(labels.split) == {TRAIN, VALIDATION}
    x2 = pd.read_csv(BASELINE_B)[["order_id", "X2"]]
    zones = pd.read_csv(ZONES)[["k_time", "direction", "top", "bottom"]]
    df = labels.merge(x2, on="order_id", how="left").merge(zones, on=["k_time", "direction"], how="left")
    assert len(df) == len(labels), "an order matches more than one zone"
    assert df.X2.notna().all() and df.top.notna().all(), "an order has no X2 or no zone"
    return df


def load_series():
    """[(date, available_from, close)] per series, in time order."""
    out = []
    for c in CHANNELS:
        df = pd.read_csv(SERIES_FILES[c], usecols=["Date", "available_from", "Close"])
        assert df.available_from.is_monotonic_increasing, f"{c}: available_from out of order"
        out.append(list(df[["Date", "available_from", "Close"]].itertuples(index=False, name=None)))
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    m15 = pd.read_csv(M15_FILE, usecols=["time", "high", "low", "close"])
    index = {t: i for i, t in enumerate(m15.time)}
    atr = atr_series(m15.high, m15.low, m15.close)
    series = load_series()
    orders = load_orders()
    n = params.SEQ_DAYS

    rows, short, mismatched = [], [], []
    for o in orders.itertuples(index=False):
        out = build_sequence(series, o.confirm_time, n)
        if out is None:
            short.append([o.order_id, o.split, o.confirm_time])
            continue
        dates, seq = out
        assert all(len(d) == n + 1 and d[-1] <= o.confirm_time[:10] for d in dates), f"order {o.order_id}"
        bad = mismatched_steps(dates)
        if bad:
            mismatched.append([o.order_id, o.split, o.confirm_time, bad, *(d[-1] for d in dates)])
        rows.append({"order_id": o.order_id, "split": o.split, "label": o.label, "seq": seq,
                     "direction": DIRECTION[o.direction], "origin": ORIGIN[o.origin_type], "x2": X2[o.X2],
                     "zone_size_atr": zone_size_atr(o.top, o.bottom, atr[index[o.k_time]]),
                     "first_close": min(d[0] for d in dates)})

    norm = fit(rows)
    records = []
    for r in rows:
        z = apply(r, norm)
        flat = [step[c] for c in range(len(CHANNELS)) for step in r["seq"]]          # dxy_01..20, spx_.., tnx_..
        zflat = [step[c] for c in range(len(CHANNELS)) for step in z["seq"]]
        records.append([r["order_id"], r["split"], r["label"], *flat, *(r[b] for b in BINARY),
                        r["zone_size_atr"], *zflat, z["zone_size_atr"]])
    cols = ["order_id", "split", "label", *seq_cols(), *BINARY, "zone_size_atr", *seq_cols("z_"), "z_zone_size_atr"]
    feat = pd.DataFrame(records, columns=cols)
    feat.round(6).to_csv(FEATURES, index=False)

    NORM.write_text(json.dumps({
        "fitted_on": f"train ({sum(r['split'] == TRAIN for r in rows)} orders)",
        "std": "population (divide by n)",
        "pooled": "one mean and std per sequence channel, over every step of every train order",
        "SEQ_DAYS": n,
        "sequence_rule": "each series' own daily closes with available_from at or before the open of the "
                         "confirmation candle; the last SEQ_DAYS + 1 of them",
        "units": {"dxy": "% change", "spx": "% change", "tnx": "change in yield points",
                  "zone_size_atr": "(high(k) - low(k)) / ATR14(k)"},
        "parameters": norm,
        "not_scaled": BINARY,
    }, indent=2) + "\n", encoding="utf-8")

    # ---- report ----
    per_split = {s: feat[feat.split == s] for s in (TRAIN, VALIDATION)}
    missing = feat[cols].isna().sum()
    missing_rows = [[c, int(v)] for c, v in missing.items() if v]

    def channel_values(df, ch):
        return list(df[[f"{ch}_{s:02d}" for s in range(1, n + 1)]].to_numpy().ravel()) if ch in CHANNELS \
            else list(df[ch])
    stat_rows = []
    for ch in [*CHANNELS, "zone_size_atr"]:
        for s, df in per_split.items():
            v = channel_values(df, ch)
            st = stats(v)
            stat_rows.append([ch, s, st["n"], f"{st['mean']:.6f}", f"{st['std']:.6f}", f"{min(v):.6f}", f"{max(v):.6f}"])
    norm_rows = [[ch, norm[ch]["n"], f"{norm[ch]['mean']:.6f}", f"{norm[ch]['std']:.6f}"]
                 for ch in [*CHANNELS, "zone_size_atr"]]
    zero_rows = [[s, len(df), *(int((df[f"{ch}_{n:02d}"] == 0).sum()) for ch in CHANNELS)]
                 for s, df in per_split.items()]
    first = {s: min(r["first_close"] for r in rows if r["split"] == s) for s in (TRAIN, VALIDATION)}

    print(f"Features: {len(per_split[TRAIN])} train, {len(per_split[VALIDATION])} validation, "
          f"{len(short)} without {n + 1} closes, {int(missing.sum())} missing values, "
          f"{len(mismatched)} with mismatched dates")
    for r in norm_rows:
        print(f"  {r[0]:<14} n {r[1]:>5}  mean {r[2]:>10}  std {r[3]:>10}")
    print("  last step 0 (split, orders, DXY, SPX, TNX):", zero_rows)

    lines = [
        "# Layer 2: Bi-LSTM Features Report", "",
        "Written by `layer2/bilstm_features/run_bilstm_features.py`. Bi-LSTM features (Section 3.4.3) for the "
        "train and validation orders. The test split is not read: its features are built once, at the back-test, "
        "with this frozen code and `normalisation.json`. Tests: `bilstm_features_test_report.md`. All times are "
        "server time (New York + 7).", "",
        f"**Result:** {len(rows)} orders, each with a {n} × 3 sequence and 4 static features; "
        f"{len(short)} without {n + 1} closes of history; {int(missing.sum())} missing values; "
        f"{len(mismatched)} whose three series do not share the same dates.", "",
        "## Inputs and parameters", "",
        *md_table(["File", "Used for"], [
            ["`layer2/labelling/labels.csv`", f"train and validation rows only ({len(orders)} orders): direction, "
             "origin type, k, confirmation candle, label"],
            ["`layer2/baseline_b/features.csv`", "X2 of each order"],
            ["`layer1/output/zones.csv`", "high(k) and low(k) (the zone's top and bottom)"],
            *[[f"`{SERIES_FILES[c].relative_to(ROOT).as_posix()}`",
               f"{len(s):,} daily closes of {c.upper()} with their available_from"] for c, s in zip(CHANNELS, series)],
            [f"`{M15_FILE.relative_to(ROOT).as_posix()}`", f"{len(m15):,} M15 candles: high, low and close for ATR14"]]),
        "",
        f"- Sequence: for each series separately, its own daily closes (interim data, after I5) whose available_from "
        f"is at or before the open of the confirmation candle (the as-of rule of I6); the last {n + 1} of them. "
        "Nothing known after that open is read.",
        f"- {n} steps, oldest first (`_01` to `_{n:02d}`): DXY and SPX in % ((today ÷ yesterday − 1) × 100), "
        "TNX in yield points (today − yesterday). Each series keeps its own trading dates.",
        "- Static: direction (1 bullish), origin (1 CHoCH), x2 (1 UP), zone_size_atr = (high(k) − low(k)) ÷ "
        "ATR14(k), with Layer 1's own `update_atr` (Wilder smoothing from the first candle of the data).",
        "- Normalisation: z-score with the mean and population std (divide by n) of the train split only; one per "
        "sequence channel, pooled over every step of every train order; binaries not scaled. Values are written "
        "to 6 decimals.", "",
        "## Orders per split", "",
        *md_table(["Split", "Orders", "Earliest first close of a sequence"],
                  [[s, len(df), first[s]] for s, df in per_split.items()]), "",
        f"## Orders without {n + 1} closes of history ({len(short)})", "",
        *md_table(["Order", "Split", "Confirmation"], short), "",
        f"## Missing values ({int(missing.sum())})", "",
        *md_table(["Column", "Missing"], missing_rows), "",
        "## Values before scaling", "",
        "Sequence channels pool every step of every order in the split; zone_size_atr has one value per order.", "",
        *md_table(["Channel", "Split", "Values", "Mean", "Std", "Min", "Max"], stat_rows), "",
        "## Fitted normalisation (train only)", "",
        *md_table(["Channel", "Values", "Mean", "Std"], norm_rows), "",
        "## Last step equal to 0, per series", "",
        f"Orders whose last step (`_{n:02d}`) is exactly 0, that is, whose last two closes are equal.", "",
        *md_table(["Split", "Orders", "DXY", "SPX", "TNX"], zero_rows), "",
        f"## Orders whose series do not share the same dates ({len(mismatched)})", "",
        "A step is mismatched when its start and end dates are not the same for DXY, SPX and TNX, because one "
        "series has no close on a date the others have (a holiday), or because the confirmation comes after one "
        "series' close is known but before another's. Reported only; nothing is dropped. The last three columns "
        "are the date of each series' last close in the sequence.", "",
        *md_table(["Order", "Split", "Confirmation", "Mismatched steps", "DXY last close", "SPX last close",
                   "TNX last close"], mismatched), "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {FEATURES.relative_to(ROOT)}, {NORM.relative_to(ROOT)} and {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
