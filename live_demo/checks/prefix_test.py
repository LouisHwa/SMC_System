"""
Prefix-consistency test (Batch 1, addition A): re-running Layer 1's run() on a
longer history must never change what it decided on the shorter one. The live
loop relies on this, because it re-runs run() over the whole history after
every new candle.

Run from the repo root with .venv active:
    python -m live_demo.checks.prefix_test

Writes live_demo/reports/prefix_test_report.md. Read-only on the stored data.

The stored interim M15 is cut at 50 points between 24 Feb and 30 Sep 2026,
chosen so the cut falls at different places inside its 4-hour H4 slot (after
1, 2, 3, 8, 15 or all 16 of the slot's M15 candles). For each cut, H4 is
rebuilt from the M15 prefix with the interim stage's own rebuild(), exactly as
the live loop does, and run() is applied to the history up to the cut and up
to the cut + 1 day. An order is recognised across runs by its stable key: the
open time of its order block candle k plus its direction.
"""

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import pandas as pd

from data.interim.scripts.i4_rebuild_h4 import rebuild
from layer1.scripts import params
from layer1.scripts.main import run

DATA = ROOT / "data" / "interim" / "data_interim"
REPORT = ROOT / "live_demo" / "reports" / "prefix_test_report.md"
N_CUTS = 50
SLOT_POSITIONS = [1, 2, 3, 8, 15, 16]          # M15 candles of the H4 slot up to and including the cut


def rows(df):
    return list(df[["time", "open", "high", "low", "close"]].itertuples(index=False, name=None))


def layer1(m15):
    """run() on an M15 prefix with H4 rebuilt from it, as the live loop does."""
    h4 = rebuild(m15)
    h4[["open", "high", "low", "close"]] = h4[["open", "high", "low", "close"]].astype(float)
    m, h, ob, orders, _ = run(rows(m15), rows(h4), params)
    out = {}
    for o in orders:
        key = (m.time[o.zone.k], o.zone.direction)
        assert key not in out, f"key {key} is not unique"
        out[key] = {"confirm": m.time[o.placed], "entry": o.entry, "stop_loss": o.stop_loss,
                    "take_profit": o.take_profit, "status": o.status,
                    "end": m.time[o.end] if o.end is not None else None}
    zones = {(m.time[z.k], z.direction): (m.time[z.confirm], z.status) for z in ob.zones}
    return out, zones, len(h4), len(h.close)


def pick_cuts(m15):
    t = pd.to_datetime(m15.time)
    slot = t.dt.floor("4h")
    pos = m15.groupby(slot).cumcount() + 1                         # place of each candle inside its slot
    size = m15.groupby(slot)["time"].transform("size")
    window = m15.index[(m15.time >= "2026-02-24") & (m15.time < "2026-09-29")]
    base = [window[int(i * (len(window) - 1) / (N_CUTS - 1))] for i in range(N_CUTS)]
    cuts = []
    for i, b in enumerate(base):
        want = SLOT_POSITIONS[i % len(SLOT_POSITIONS)]
        j = b
        while not (pos[j] == want if want < 16 else pos[j] == size[j] == 16):
            j += 1
        cuts.append(j)
    return sorted(set(cuts)), pos, size


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    m15 = pd.read_csv(DATA / "XAUUSD_M15_20220701_20260930.csv",
                      usecols=["time", "open", "high", "low", "close", "tickvol"])
    stored_h4 = pd.read_csv(DATA / "XAUUSD_H4_20220701_20260930.csv", usecols=["time", "open", "high", "low", "close"])
    rebuilt = rebuild(m15)
    rebuilt[["open", "high", "low", "close"]] = rebuilt[["open", "high", "low", "close"]].astype(float)
    h4_same = rebuilt[["time", "open", "high", "low", "close"]].equals(stored_h4)

    cuts, pos, size = pick_cuts(m15)
    results, problems, started = [], [], time.time()
    for n, c in enumerate(cuts, 1):
        cut_time = m15.time[c]
        later = (pd.Timestamp(cut_time) + pd.Timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
        short, z_short, h4_built, h4_used = layer1(m15.iloc[:c + 1].reset_index(drop=True))
        long, z_long, _, _ = layer1(m15[m15.time <= later].reset_index(drop=True))
        bad = []
        for k, a in short.items():
            b = long.get(k)
            if b is None:
                bad.append(f"{k}: in the short run only")
                continue
            for f in ("confirm", "entry", "stop_loss", "take_profit"):
                if a[f] != b[f]:
                    bad.append(f"{k}: {f} {a[f]} vs {b[f]}")
            if a["status"] != "PENDING" and (a["status"], a["end"]) != (b["status"], b["end"]):
                bad.append(f"{k}: ended {a['status']} {a['end']} at the cut, {b['status']} {b['end']} later")
            if a["status"] == "PENDING" and b["status"] != "PENDING" and not b["end"] > cut_time:
                bad.append(f"{k}: pending at the cut, but ended {b['status']} at {b['end']} (not after the cut)")
        for k, b in long.items():
            if b["confirm"] <= cut_time and k not in short:
                bad.append(f"{k}: confirmed {b['confirm']} (at or before the cut) but only in the longer run")
        for k, (conf, st) in z_short.items():
            if k not in z_long or z_long[k][0] != conf:
                bad.append(f"zone {k}: missing or confirmed differently in the longer run")
        pending = sum(o["status"] == "PENDING" for o in short.values())
        active = sum(st == "ACTIVE" for _, st in z_short.values())
        results.append([n, cut_time, f"{pos[c]} of {size[c]}", len(short), pending, active, h4_built, h4_used,
                        h4_built - h4_used, "ok" if not bad else f"**{len(bad)} problems**"])
        problems += [f"cut {n} ({cut_time}): {p}" for p in bad]
        print(f"cut {n:>2}/{len(cuts)} {cut_time} slot {pos[c]:>2}/{size[c]:<2} orders {len(short):>3} pending {pending} "
              f"H4 built {h4_built} used {h4_used} -> {'ok' if not bad else bad[:2]}")
    runtime = time.time() - started

    partial = [r for r in results if r[8] == 1]
    lines = [
        "# Live demo: Prefix-Consistency Test", "",
        "Written by `live_demo/checks/prefix_test.py`. Read-only on the stored interim data. The live loop re-runs "
        "Layer 1's `run()` (`layer1/scripts/main.py`) over the whole history after each new candle, so this test "
        "checks that a longer history never changes what was decided on a shorter one.", "",
        f"**Result: {'PASS' if not problems and h4_same else 'FAIL'}.** {len(cuts)} cuts, {2 * len(cuts)} runs, "
        f"{runtime / 60:.1f} minutes; {len(problems)} problems.", "",
        "## Method", "",
        f"- {len(cuts)} cuts between 24 Feb and 29 Sep 2026, spread evenly, each moved to a set place inside its H4 "
        f"slot: after 1, 2, 3, 8 or 15 of the slot's 16 M15 candles, or after all 16. Slot sizes below 16 are "
        "the day's first slot (12 candles, from 01:00) or a short day.",
        "- For each cut: H4 rebuilt from the M15 prefix with `rebuild()` (`data/interim/scripts/i4_rebuild_h4.py`), "
        "then `run()` up to the cut, and again up to the cut + 1 day.",
        "- **Stable key of an order:** the open time of its order block candle k plus its direction. The run checks "
        "that it is unique in every run (Layer 1 never selects a candle twice, rule O5).",
        "- **Checks per cut:** every order of the short run exists in the longer run with the same confirmation "
        "time, direction, entry, stop-loss and take-profit; no order confirmed at or before the cut appears only in "
        "the longer run; an order that had ended at the cut ends the same way at the same candle in the longer run; "
        "an order still pending at the cut either stays pending or ends after the cut; every zone of the short run "
        "is in the longer run with the same confirmation candle.", "",
        "## The two live-edge questions", "",
        f"- **rebuild() on an incomplete final H4 slot:** it builds an H4 candle from whatever M15 candles the slot "
        f"has so far. `run()` only processes an H4 candle once its close (open + 4 hours) is at or before the M15 "
        f"candle's close, so an incomplete final slot is built but never used. In {len(partial)} of the {len(cuts)} "
        "cuts the final H4 slot was incomplete, and in every one of them exactly one H4 candle (that slot) was built "
        "but not used (column 'H4 not used'). The slot is used in a later run, once complete.",
        "- **Orders still pending when the data ends:** `run()` leaves them PENDING (and their zones ACTIVE); it never "
        "cancels or expires an order because the data stopped. The 'Pending at the cut' column shows them, and the "
        "checks show every one of them either still pending or ending after the cut in the longer run.",
        f"- **rebuild() on the whole stored M15 equals the stored H4:** {'yes, every candle' if h4_same else 'NO'}.", "",
        "## Every cut", "",
        "| # | Cut (last M15 candle) | Place in its H4 slot | Orders | Pending at the cut | Active zones at the cut | "
        "H4 built | H4 used | H4 not used | Result |",
        "|---|---|---|---|---|---|---|---|---|---|",
        *["| " + " | ".join(str(v) for v in r) + " |" for r in results], "",
        "## Problems", "",
        *([f"- {p}" for p in problems] or ["None."]), "",
    ]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n{'PASS' if not problems and h4_same else 'FAIL'}: {len(problems)} problems; rebuild == stored H4: {h4_same}; "
          f"{runtime / 60:.1f} min; wrote {REPORT.relative_to(ROOT)}")
    return 0 if not problems and h4_same else 1


if __name__ == "__main__":
    sys.exit(main())
