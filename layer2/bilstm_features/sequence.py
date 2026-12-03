"""
Bi-LSTM cross-market sequence of one order (Section 3.4.3, option B).

Each series (DXY, SPX, TNX) uses its own daily closes from the interim
cross-market data (after I5), each with its available_from time (I1). Only the
closes with available_from at or before the open of the confirmation candle
are kept, the same as-of rule as I6, so nothing after it can be used. The last
n_days + 1 of them give n_days steps of change, oldest first: DXY and SPX in
percent, (today / yesterday - 1) x 100; TNX in yield points, today - yesterday.
The three series keep their own trading dates; mismatched_steps counts the
steps where those dates differ.
"""


def pct(before, after):
    return (after / before - 1) * 100


def known_closes(rows, confirm_open, n):
    """rows: [(date, available_from, close)] in time order. The last n rows known at confirm_open, or None."""
    known = [r for r in rows if r[1] <= confirm_open]   # as-of: available at or before the open
    return known[-n:] if len(known) >= n else None


def build_sequence(series, confirm_open, n_days):
    """series: [dxy_rows, spx_rows, tnx_rows]; confirm_open: open time of the confirmation candle.

    Returns (dates, steps): the n_days + 1 close dates of each series, oldest first, and
    n_days steps of (DXY %, SPX %, TNX points). None when any series has fewer closes.
    """
    picked = [known_closes(rows, confirm_open, n_days + 1) for rows in series]
    if any(p is None for p in picked):
        return None
    dates = [[r[0] for r in p] for p in picked]
    dxy, spx, tnx = ([r[2] for r in p] for p in picked)
    steps = [(pct(dxy[i], dxy[i + 1]), pct(spx[i], spx[i + 1]), tnx[i + 1] - tnx[i]) for i in range(n_days)]
    return dates, steps


def mismatched_steps(dates):
    """Steps whose start and end dates are not the same for all three series."""
    return sum(len({(d[i], d[i + 1]) for d in dates}) > 1 for i in range(len(dates[0]) - 1))
