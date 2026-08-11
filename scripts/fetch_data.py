"""
Fetch M15 and H4 candles for XAUUSD.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.mt5_client import connect, disconnect, symbol_report, fetch

SYMBOL = "XAUUSD"
START = (2026, 5, 1)
END = (2026, 8, 1)

acc = connect()
print(f"connected: {acc.login} on {acc.server}")

info = symbol_report(SYMBOL)

print("\nFETCHING")
m15 = fetch(SYMBOL, "M15", START, END)
h4 = fetch(SYMBOL, "H4", START, END)

print("\nM15")
print(f"  bars   : {len(m15)}")
print(f"  from   : {m15.time.iloc[0]}")
print(f"  to     : {m15.time.iloc[-1]}")
print(f"  median range : {(m15.high - m15.low).median():.2f} USD")
print(f"  median spread: {m15.spread.median():.0f} points")

print("\nH4  (real, straight from Tickmill)")
print(f"  bars   : {len(h4)}")
print(f"  from   : {h4.time.iloc[0]}")
print(f"  to     : {h4.time.iloc[-1]}")
print(f"  median range : {(h4.high - h4.low).median():.2f} USD")

print("\nALIGNMENT CHECK")
print(f"  M15 bars / 16      = {len(m15)/16:.1f}")
print(f"  actual H4 bars     = {len(h4)}")
print(f"  H4 bar start hours = {sorted(h4.time.dt.hour.unique())}")

disconnect()
print("\nJob Finish")