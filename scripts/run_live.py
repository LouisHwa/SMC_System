"""
Live prototype runner.

    python scripts/run_live.py              dry run, sends nothing
    python scripts/run_live.py --live       actually places orders on the demo
    python scripts/run_live.py --once       one cycle then exit

Acts on completed candles only. Refuses to run on a non-demo account.
Stop it with Ctrl+C.
"""
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import MetaTrader5 as mt5

from layer1.candles import from_dataframe
from layer1.params import PARAMS
from layer1.structure import h4_bias_series
from backtest.runner import build_zones
from execution.broker import Broker

SYMBOL = "XAUUSD"
LOOKBACK_M15 = 1500          # enough history for stable structure
LOOKBACK_H4 = 400
LIVE = "--live" in sys.argv
ONCE = "--once" in sys.argv


def fetch(symbol, timeframe, count):
    import pandas as pd
    rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
    if rates is None or len(rates) == 0:
        raise RuntimeError(f"no data: {mt5.last_error()}")
    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df = df.rename(columns={"tick_volume": "tickvol"})
    return df[["time", "open", "high", "low", "close", "tickvol", "spread"]]


def seconds_to_next_m15():
    now = datetime.now(timezone.utc)
    mins = 15 - (now.minute % 15)
    return mins * 60 - now.second + 5      # 5s buffer past the close


def cycle(broker):
    m15_df = fetch(SYMBOL, mt5.TIMEFRAME_M15, LOOKBACK_M15)
    h4_df = fetch(SYMBOL, mt5.TIMEFRAME_H4, LOOKBACK_H4)

    # drop the still-forming candle on both timeframes
    m15_df = m15_df.iloc[:-1].reset_index(drop=True)
    h4_df = h4_df.iloc[:-1].reset_index(drop=True)

    m15, m15_times = from_dataframe(m15_df)
    h4, h4_times = from_dataframe(h4_df)

    zones, breaks, sh, sl = build_zones(m15, PARAMS)
    bias, _ = h4_bias_series(h4, h4_times, m15_times, PARAMS)

    last_bar = len(m15) - 1
    current_bias = bias[last_bar]
    recency = broker.ex["act_recency_bars"]

    fresh = [z for z in zones
             if z.status == "ACTIVE"
             and last_bar - z.created <= recency
             and bias[z.created] == z.bias]

    print(f"[{m15_times[last_bar]}] bars={len(m15)} bias={current_bias} "
          f"zones={len(zones)} actionable={len(fresh)}")

    for z in fresh:
        ticket = broker.submit_order(z, last_bar)
        tag = "DRY" if broker.ex["dry_run"] else f"ticket {ticket}"
        print(f"   -> {z.bias} zone @ {m15_times[z.origin]}  "
              f"entry {z.entry:.2f} sl {z.sl:.2f} tp {z.tp:.2f}  {tag}")

    broker.manage_orders(last_bar, current_bias)

    gated_out = [z for z in zones
                 if z.status == "ACTIVE"
                 and last_bar - z.created <= recency
                 and bias[z.created] != z.bias]
    for z in gated_out:
        broker.audit("gated_out", z, detail=f"H4 bias {bias[z.created]}")


def main():
    broker = Broker(SYMBOL, PARAMS, {"dry_run": not LIVE})
    acc = broker.connect()
    print("=" * 62)
    print(f"connected {acc.login} on {acc.server}   equity {acc.equity}")
    print(f"mode: {'LIVE ORDERS' if LIVE else 'DRY RUN, nothing will be sent'}")
    print("=" * 62)

    try:
        while True:
            try:
                cycle(broker)
            except Exception as e:
                broker.audit("cycle_error", detail=str(e))
                print("cycle error:", e)
            if ONCE:
                break
            wait = seconds_to_next_m15()
            print(f"   sleeping {wait}s until the next M15 close")
            time.sleep(wait)
    except KeyboardInterrupt:
        print("\nstopped by user")
    finally:
        print("register:", dict(broker.summary()))
        broker.disconnect()


if __name__ == "__main__":
    main()