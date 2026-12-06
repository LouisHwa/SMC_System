"""
Cross-market data and order features for the live demo (Batch 2).

fetch_macro() downloads the training tickers (DX-Y.NYB, ^GSPC, ^TNX) daily from
Yahoo and gives every close its available_from time with interim step I1's
usual closes (SPX 16:00, TNX 15:00, DXY 17:00 New York; server time = New York
+ 7): SPX 23:00 and TNX 22:00 the same day, DXY 00:00 the next day. Early-close
days keep the usual time (late, never early). If Yahoo is late, its delivered
rows are used with the same as-of rule as training: only closes known at the
open of the confirmation candle count; the last close date of each series is
logged with every decision.

order_features() builds one order's inputs with the back-test's own joins
(backtest/test_features.build): X1, X2, the 20 x 3 Bi-LSTM sequence and the
static features, normalised with the frozen normalisation.json and rounded as
the model's training data was.
"""

from datetime import datetime, timedelta

import pandas as pd

from backtest.test_features import build
from data.interim.scripts.common import SERVER_SHIFT
from data.interim.scripts.i1_one_clock import USUAL_CLOSE_NY
from layer2.bilstm_features.normalise import CHANNELS
from layer2.bilstm_features.sequence import known_closes
from layer2.bilstm_features.static import atr_series
from live_demo import live_params as lp

FMT = "%Y-%m-%d %H:%M:%S"


def available_from(date, channel):
    """Server time a close is known: its usual New York close + 7 hours."""
    close_ny = datetime.strptime(f"{date} {USUAL_CLOSE_NY[channel.upper()]}", "%Y-%m-%d %H:%M")
    return (close_ny + SERVER_SHIFT.to_pytimedelta()).strftime(FMT)


def fetch_macro(start=None, end=None):
    """[(date, available_from, close)] per series (DXY, SPX, TNX), as the stored interim series.

    start and end are 'YYYY-MM-DD' (end exclusive); by default the last MACRO_LOOKBACK_DAYS days.
    """
    import yfinance as yf

    end = end or (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    start = start or (datetime.now() - timedelta(days=lp.MACRO_LOOKBACK_DAYS)).strftime("%Y-%m-%d")
    series = []
    for c in CHANNELS:
        df = yf.download(lp.YAHOO_TICKERS[c], start=start, end=end, interval="1d", auto_adjust=lp.YAHOO_AUTO_ADJUST,
                         progress=False, actions=False, threads=False)
        if df is None or df.empty:
            raise ConnectionError(f"Yahoo returned no rows for {lp.YAHOO_TICKERS[c]}")
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = [col[0] for col in df.columns]
        df = df.reset_index()
        if c == "tnx" and df["Close"].median() > 20:
            raise ValueError("^TNX came back as ten times the yield; training used the yield in percent")
        dates = df["Date"].dt.strftime("%Y-%m-%d")
        series.append([(d, available_from(d, c), float(v)) for d, v in zip(dates, df["Close"])])
    return series


def last_closes(series, confirm_time):
    """{channel: (date, close)} of the last close of each series known at the confirmation open."""
    out = {}
    for c, rows in zip(CHANNELS, series):
        last = known_closes(rows, confirm_time, 1)
        out[c] = (last[0][0], last[0][2]) if last else (None, None)
    return out


def order_features(history, m15, ob_zone, brk, order_key, series, norm):
    """One order's features as a one-row DataFrame (backtest/test_features.build), or None if history is short.

    history: the live M15 DataFrame (time, open, high, low, close, tickvol); m15: Layer 1's M15 state;
    ob_zone: the order's zone; brk: its break (dict from m15.breaks).
    """
    t = m15.time
    label = pd.DataFrame([{"order_id": order_key, "split": "live", "label": -1, "k_time": t[ob_zone.k],
                           "direction": ob_zone.direction, "origin_type": brk["type"],
                           "confirm_time": t[ob_zone.confirm]}])
    inp = {"m15": history, "index": {x: i for i, x in enumerate(history.time)}, "tickvol": list(history.tickvol),
           "atr": atr_series(history.high, history.low, history.close), "series": series,
           "zones": pd.DataFrame([{"k_time": t[ob_zone.k], "direction": ob_zone.direction,
                                   "break_time": t[ob_zone.break_index], "top": ob_zone.top, "bottom": ob_zone.bottom}]),
           "breaks": pd.DataFrame([{"break_time": t[brk["index"]], "move_start": t[brk["move_start"]]}]),
           "norm": norm}
    feat, short = build(label, inp)
    return None if short else feat
