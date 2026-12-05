"""
Live check on the Tickmill demo (Batch 1, task 7). Read-only.

Run from the repo root with .venv active (the Tickmill MT5 terminal installed):
    python -m live_demo.checks.live_check

1. Connect, account summary (login only as a match against .env), gold
   symbol names on the server, symbol specs, the last 5 closed M15 candles.
2. Known-window fetches: two windows requested in UTC, one in US summer and
   one in US winter time; the first and last server timestamps returned must
   equal the hand-converted window, showing get_closed_candles asks MT5 in
   server time correctly.

Writes live_demo/reports/live_check_report.md. The data check (task 3) is
live_demo/checks/data_check.py.
"""

import sys
from datetime import datetime, timedelta, timezone

from live_demo import live_params as lp
from live_demo import mt5_gateway as gw

FMT = "%Y-%m-%d %H:%M:%S"
REPORT = lp.REPORT_DIR / "live_check_report.md"
WINDOWS = [  # (label, from UTC, to UTC, expected first and last server time, expected candles)
    ("US summer (GMT+3): 15 Oct 2026", "2026-10-15 07:00:00", "2026-10-15 08:00:00",
     "2026-10-15 10:00:00", "2026-10-15 11:00:00", 5),
    ("US winter (GMT+2): 10 Nov 2026", "2026-11-10 08:00:00", "2026-11-10 09:00:00",
     "2026-11-10 10:00:00", "2026-11-10 11:00:00", 5),
]


def utc(text):
    return datetime.strptime(text, FMT).replace(tzinfo=timezone.utc)


def table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    return out + ["| " + " | ".join(str(v) for v in r) + " |" for r in rows] if rows else ["None."]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    gw.connect()
    try:
        acc, symbols, specs = gw.account_summary(), gw.find_gold_symbol(), gw.symbol_specs()
        now = datetime.now(timezone.utc)
        server_now = gw.server_now()
        last5 = gw.get_closed_candles(now - timedelta(days=4), now).tail(5)
        win_rows, win_ok = [], True
        for label, f, t, first, last, n in WINDOWS:
            got = gw.get_closed_candles(utc(f), utc(t))
            ok = len(got) == n and got.time.iloc[0] == first and got.time.iloc[-1] == last
            win_ok &= ok
            win_rows.append([label, f"{f} to {t}", f"{first} to {last} ({n})",
                             f"{got.time.iloc[0]} to {got.time.iloc[-1]} ({len(got)})" if len(got) else "nothing",
                             f"{got.time_utc.iloc[0]} to {got.time_utc.iloc[-1]}" if len(got) else "",
                             "match" if ok else "**MISMATCH**"])
    finally:
        gw.shutdown()

    print(f"account: login matches .env {acc['login_matches_env']}, server {acc['server']}, balance {acc['balance']} "
          f"{acc['currency']}, leverage 1:{acc['leverage']}")
    print(f"gold symbols: {symbols}; specs: {specs}")
    print(f"last 5 closed candles (server now {server_now:%Y-%m-%d %H:%M:%S}):\n{last5.to_string(index=False)}")
    print(f"known windows: {'all match' if win_ok else 'MISMATCH'}")

    lines = [
        "# Live demo: Live Check (Tickmill demo)", "",
        f"Written by `live_demo/checks/live_check.py`, run {now:%Y-%m-%d %H:%M} UTC (server {server_now:%Y-%m-%d %H:%M}). "
        "Read-only. The login number is never shown; only whether it matches `.env`.", "",
        "## 1. Connection, account and symbol", "",
        *table(["Item", "Value"], [
            ["Login matches .env", "yes" if acc["login_matches_env"] else "**NO**"], ["Server", acc["server"]],
            ["Balance", f"{acc['balance']:,.2f} {acc['currency']}"], ["Leverage", f"1:{acc['leverage']}"],
            ["Gold symbols on the server", ", ".join(symbols)], ["Symbol used", specs["symbol"]],
            ["Digits", specs["digits"]], ["Point", specs["point"]], ["Tick size", specs["tick_size"]],
            ["Tick value", specs["tick_value"]], ["Min lot", specs["min_lot"]], ["Lot step", specs["lot_step"]],
            ["Stops level (points)", specs["stops_level"]]]), "",
        f"Last 5 closed M15 candles at server time {server_now:%Y-%m-%d %H:%M:%S} (the candle still forming is never included):", "",
        *table(["Server time", "UTC", "Open", "High", "Low", "Close", "Tick volume"],
               [[r.time, r.time_utc, r.open, r.high, r.low, r.close, r.tickvol] for r in last5.itertuples()]), "",
        "## 2. Known-window fetches (get_closed_candles asks MT5 in server time)", "",
        "Each window is requested in UTC; `get_closed_candles` converts it to server time (New York + 7) for MT5. "
        "The expected server times were converted by hand: summer UTC + 3 hours, winter UTC + 2 hours.", "",
        *table(["Window", "Requested (UTC)", "Expected (server)", "Returned (server)", "Returned (UTC column)", "Check"],
               win_rows), "",
        f"**Result: {'PASS' if win_ok else 'FAIL'}.**", "",
    ]
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    return 0 if win_ok and acc["login_matches_env"] else 1


if __name__ == "__main__":
    sys.exit(main())
