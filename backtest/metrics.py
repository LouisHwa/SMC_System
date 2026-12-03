"""
Table 1 measures of one configuration at one spread (Chapter 5).

Win rate: share of trades with label 1. Profit factor: gross profit / gross
loss (None without a losing trade). Expectancy: mean R multiple per trade.
Total return: final balance / START_BALANCE - 1. Maximum drawdown: largest
(peak - value) / peak on the equity curve, the starting balance being the first
peak. Sharpe: mean / population std of the per-trade % returns (P&L / balance
at the fill = R multiple x RISK_PCT), x sqrt(trades per year), risk-free 0;
None with fewer than 2 trades or a std of 0. Years: TEST_START to TEST_END,
both days included, / 365.
"""

from datetime import date

from layer1.scripts import params


def test_years():
    days = (date.fromisoformat(params.TEST_END) - date.fromisoformat(params.TEST_START)).days + 1
    return days / 365


def win_rate(rows):
    return sum(r["label"] for r in rows) / len(rows) if rows else None


def profit_factor(rows):
    gross_profit = sum(r["pnl"] for r in rows if r["pnl"] > 0)
    gross_loss = -sum(r["pnl"] for r in rows if r["pnl"] < 0)
    return gross_profit / gross_loss if gross_loss > 0 else None


def expectancy(rows):
    return sum(r["r_multiple"] for r in rows) / len(rows) if rows else None


def total_return(equity, start=params.START_BALANCE):
    return equity[-1][1] / start - 1


def max_drawdown(equity):
    peak, worst = equity[0][1], 0.0
    for _, value in equity:
        peak = max(peak, value)
        worst = max(worst, (peak - value) / peak)
    return worst


def sharpe(returns, years):
    """returns: per-trade returns (fractions). Population std."""
    n = len(returns)
    if n < 2:
        return None
    mean = sum(returns) / n
    std = (sum((x - mean) ** 2 for x in returns) / n) ** 0.5
    return None if std == 0 else mean / std * (n / years) ** 0.5


def table1(rows, equity, years):
    returns = [r["r_multiple"] * params.RISK_PCT for r in rows]
    return {"trades": len(rows), "wins": sum(r["label"] for r in rows), "win_rate": win_rate(rows),
            "profit_factor": profit_factor(rows), "expectancy": expectancy(rows),
            "total_return": total_return(equity), "max_drawdown": max_drawdown(equity),
            "sharpe": sharpe(returns, years), "final_balance": equity[-1][1]}
