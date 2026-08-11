"""Wire the layers together and report."""
from layer1.structure import run_structure, state_by_bar
from layer1.zones import identify_order_block, update_zone
from labeling.triple_barrier import label_signal


def build_zones(candles, params):
    breaks, sh, sl = run_structure(candles, params)
    states = state_by_bar(candles, breaks)
    zones, seen = [], set()

    for (bi, btype, bias, level, swing_idx) in breaks:
        pool = sl if bias == "BULLISH" else sh
        origins = [s for s in pool if s < bi]
        if not origins:
            continue
        z = identify_order_block(candles, origins[-1], bias, params)
        if z is None or z.origin in seen:
            continue
        seen.add(z.origin)
        z.break_type = btype
        z.created = bi                 # only tradable once the break confirms
        zones.append(z)

    for z in zones:
        for i in range(z.created + 1, len(candles)):
            update_zone(z, candles[i], states[i])
            if z.status != "ACTIVE":
                break
    return zones, breaks, sh, sl


def evaluate(zones, candles, params, label=""):
    filled = [z for z in zones if z.status == "MITIGATED"]
    results = [(z, *label_signal(z, candles, z.ended, params)) for z in filled]
    wins = sum(r[1] for r in results)
    n = len(results)

    print(f"\n{label}")
    print(f"  zones created    : {len(zones)}")
    print(f"  filled           : {n}")
    print(f"  never touched    : {len(zones) - n}")
    if n:
        wr = wins / n
        rr = params["rr_ratio"]
        exp_r = wr * rr - (1 - wr)
        be = 1 / (1 + rr)
        print(f"  wins / losses    : {wins} / {n - wins}")
        print(f"  win rate         : {wr:.1%}  (breakeven {be:.1%})")
        print(f"  expectancy       : {exp_r:+.2f} R per trade")
        print(f"  total            : {exp_r * n:+.1f} R")
    return results