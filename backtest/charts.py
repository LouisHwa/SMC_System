"""
The four back-test charts (Chapter 5), written to backtest/charts/.

equity_curves.png: balance of A, B and C after each closed trade, 8 points.
drawdown.png: drawdown from the running peak, A, B and C, 8 points.
order_strip.png: the test orders in time order, one row per configuration;
filled = accepted, hollow = rejected; green = win, red = loss at 8 points.
spread_check.png: Sharpe and maximum drawdown of A, B and C at each spread
(two panels).
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from layer1.scripts import params

CONFIGS = ["A", "B", "C"]
NAMES = {"A": "A: Layer 1 alone", "B": "B: Baseline B", "C": "C: Bi-LSTM"}
COLOURS = {"A": "#4C72B0", "B": "#DD8452", "C": "#55A868"}


def _curve(equity):
    times = [pd.Timestamp(params.TEST_START)] + [pd.Timestamp(t) for t, _ in equity[1:]]
    return times, [v for _, v in equity]


def equity_curves(equities, path):
    fig, ax = plt.subplots(figsize=(10, 5))
    for c in CONFIGS:
        t, v = _curve(equities[c])
        ax.step(t, v, where="post", color=COLOURS[c], label=f"{NAMES[c]} ({len(v) - 1} trades)")
    ax.axhline(params.START_BALANCE, color="grey", linewidth=0.8, linestyle=":")
    ax.set_title(f"Equity after each closed trade, test split, spread {params.SPREADS[0]} points")
    ax.set_ylabel("Balance (USD)")
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def drawdown(equities, path):
    fig, ax = plt.subplots(figsize=(10, 4))
    for c in CONFIGS:
        t, v = _curve(equities[c])
        peak, dd = v[0], []
        for x in v:
            peak = max(peak, x)
            dd.append(-(peak - x) / peak * 100)
        ax.step(t, dd, where="post", color=COLOURS[c], label=NAMES[c])
    ax.set_title(f"Drawdown from the running peak, test split, spread {params.SPREADS[0]} points")
    ax.set_ylabel("Drawdown (%)")
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def order_strip(decisions, labels, path):
    """decisions: DataFrame with order_id, confirm_time, decision_a/b/c; labels: {order_id: label at 8 points}."""
    fig, ax = plt.subplots(figsize=(11, 3))
    t = pd.to_datetime(decisions.confirm_time)
    colour = ["#2CA02C" if labels[o] == 1 else "#D62728" for o in decisions.order_id]
    for y, c in enumerate(reversed(CONFIGS)):
        acc = (decisions[f"decision_{c.lower()}"] == "ACCEPT").to_numpy()
        ax.scatter(t[acc], [y] * acc.sum(), c=[k for k, a in zip(colour, acc) if a], s=60, edgecolors="black")
        ax.scatter(t[~acc], [y] * (~acc).sum(), facecolors="none", edgecolors=[k for k, a in zip(colour, acc) if not a], s=60)
    ax.set_yticks(range(len(CONFIGS)))
    ax.set_yticklabels([NAMES[c] for c in reversed(CONFIGS)])
    ax.set_title(f"Test orders by confirmation time: filled = accepted, hollow = rejected; "
                 f"green = win, red = loss ({params.SPREADS[0]} points)")
    ax.set_ylim(-0.6, len(CONFIGS) - 0.4)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def spread_check(table, path):
    """table: {(config, spread): Table 1 measures}. Two panels: Sharpe and maximum drawdown."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    width = 0.25
    for ax, key, title in ((axes[0], "sharpe", "Sharpe"), (axes[1], "max_drawdown", "Maximum drawdown (%)")):
        for i, c in enumerate(CONFIGS):
            xs = [j + (i - 1) * width for j in range(len(params.SPREADS))]
            vals = [table[(c, s)][key] for s in params.SPREADS]
            shown = [0 if v is None else (v * 100 if key == "max_drawdown" else v) for v in vals]
            bars = ax.bar(xs, shown, width, color=COLOURS[c], label=NAMES[c])
            for b, v in zip(bars, vals):
                if v is None:
                    ax.annotate("n/a", (b.get_x() + b.get_width() / 2, 0), ha="center", va="bottom", fontsize=8)
        ax.set_xticks(range(len(params.SPREADS)))
        ax.set_xticklabels([f"{s} points" for s in params.SPREADS])
        ax.axhline(0, color="grey", linewidth=0.8)
        ax.set_title(title)
    handles, names = axes[0].get_legend_handles_labels()
    fig.legend(handles, names, loc="lower center", ncol=3, fontsize=9)
    fig.suptitle("Spread check, test split")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)
