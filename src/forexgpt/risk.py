"""Risk and performance analytics."""

from __future__ import annotations

import math
from dataclasses import asdict

import numpy as np
import pandas as pd

from forexgpt.config import TradingConfig


def _safe_float(value: float | int | np.floating | np.integer | None) -> float:
    if value is None or pd.isna(value):
        return 0.0
    return float(value)


def max_drawdown(equity: pd.Series) -> tuple[float, float]:
    """Return max drawdown amount and percentage from an equity curve."""

    if equity.empty:
        return 0.0, 0.0
    running_max = equity.cummax()
    drawdown = equity - running_max
    drawdown_pct = drawdown / running_max.replace(0, np.nan)
    return _safe_float(drawdown.min()), _safe_float(drawdown_pct.min())


def risk_metrics_from_returns(
    returns: pd.Series,
    initial_capital: float = 100_000.0,
    annualization_factor: int = 252,
) -> dict[str, float]:
    """Calculate common institutional risk metrics from a return series."""

    returns = returns.replace([np.inf, -np.inf], np.nan).dropna()
    if returns.empty:
        return {
            "total_return": 0.0,
            "annualized_return": 0.0,
            "annualized_volatility": 0.0,
            "sharpe_ratio": 0.0,
            "sortino_ratio": 0.0,
            "calmar_ratio": 0.0,
            "max_drawdown": 0.0,
            "max_drawdown_pct": 0.0,
            "var_95": 0.0,
            "cvar_95": 0.0,
        }

    equity = initial_capital * (1 + returns).cumprod()
    total_return = equity.iloc[-1] / initial_capital - 1
    mean_return = returns.mean()
    volatility = returns.std(ddof=0)
    downside = returns.where(returns < 0).dropna().std(ddof=0)
    annualized_return = (1 + mean_return) ** annualization_factor - 1
    annualized_vol = volatility * math.sqrt(annualization_factor)
    sharpe = mean_return / volatility * math.sqrt(annualization_factor) if volatility else 0.0
    sortino = mean_return / downside * math.sqrt(annualization_factor) if downside else 0.0
    max_dd, max_dd_pct = max_drawdown(equity)
    calmar = annualized_return / abs(max_dd_pct) if max_dd_pct else 0.0
    var_95 = returns.quantile(0.05)
    cvar_95 = returns[returns <= var_95].mean() if (returns <= var_95).any() else var_95
    return {
        "total_return": _safe_float(total_return),
        "annualized_return": _safe_float(annualized_return),
        "annualized_volatility": _safe_float(annualized_vol),
        "sharpe_ratio": _safe_float(sharpe),
        "sortino_ratio": _safe_float(sortino),
        "calmar_ratio": _safe_float(calmar),
        "max_drawdown": _safe_float(max_dd),
        "max_drawdown_pct": _safe_float(max_dd_pct),
        "var_95": _safe_float(var_95),
        "cvar_95": _safe_float(cvar_95),
    }


def trade_log_metrics(trades: pd.DataFrame) -> dict[str, float]:
    """Summarize a closed-trade log."""

    if trades.empty or "PnL" not in trades:
        return {}
    pnl = trades["PnL"].astype(float)
    wins = pnl[pnl > 0]
    losses = pnl[pnl < 0]
    gross_profit = wins.sum()
    gross_loss = abs(losses.sum())
    win_rate = len(wins) / len(pnl) if len(pnl) else 0.0
    expectancy = pnl.mean()
    profit_factor = gross_profit / gross_loss if gross_loss else float("inf")
    payoff_ratio = wins.mean() / abs(losses.mean()) if len(wins) and len(losses) else 0.0
    kelly = win_rate - (1 - win_rate) / payoff_ratio if payoff_ratio else 0.0
    equity = pnl.cumsum()
    max_dd, max_dd_pct = max_drawdown(equity + max(1.0, abs(equity.min()) + 1.0))
    return {
        "total_trades": float(len(pnl)),
        "total_pnl": _safe_float(pnl.sum()),
        "average_pnl": _safe_float(pnl.mean()),
        "win_rate": _safe_float(win_rate),
        "gross_profit": _safe_float(gross_profit),
        "gross_loss": _safe_float(gross_loss),
        "profit_factor": _safe_float(profit_factor),
        "expectancy": _safe_float(expectancy),
        "payoff_ratio": _safe_float(payoff_ratio),
        "kelly_fraction": _safe_float(kelly),
        "max_drawdown": _safe_float(max_dd),
        "max_drawdown_pct": _safe_float(max_dd_pct),
    }


def monte_carlo_metrics(mc: pd.DataFrame, pnl_col: str = "PortfolioPnL") -> dict[str, float]:
    """Summarize Monte Carlo scenario P&L."""

    pnl = mc[pnl_col].astype(float).replace([np.inf, -np.inf], np.nan).dropna()
    var_95 = pnl.quantile(0.05)
    var_99 = pnl.quantile(0.01)
    cvar_95 = pnl[pnl <= var_95].mean()
    cvar_99 = pnl[pnl <= var_99].mean()
    return {
        "scenario_count": float(len(pnl)),
        "mean_pnl": _safe_float(pnl.mean()),
        "median_pnl": _safe_float(pnl.median()),
        "best_case": _safe_float(pnl.max()),
        "worst_case": _safe_float(pnl.min()),
        "var_95": _safe_float(var_95),
        "var_99": _safe_float(var_99),
        "cvar_95": _safe_float(cvar_95),
        "cvar_99": _safe_float(cvar_99),
        "loss_probability": _safe_float((pnl < 0).mean()),
    }


def stop_take_profit(
    close: float,
    atr_value: float,
    direction: int,
    config: TradingConfig,
) -> tuple[float, float, float]:
    """Return stop loss, take profit, and risk-reward ratio."""

    atr_value = atr_value if atr_value and not math.isnan(atr_value) else close * 0.002
    stop_distance = config.atr_stop_multiple * atr_value
    take_profit_distance = config.atr_take_profit_multiple * atr_value
    if direction >= 0:
        stop = close - stop_distance
        take_profit = close + take_profit_distance
    else:
        stop = close + stop_distance
        take_profit = close - take_profit_distance
    risk_reward = take_profit_distance / stop_distance if stop_distance else 0.0
    return float(stop), float(take_profit), float(risk_reward)


def position_size(
    equity: float,
    close: float,
    stop_loss: float,
    config: TradingConfig,
) -> float:
    """Position size from fixed fractional risk."""

    risk_budget = equity * config.risk_per_trade
    per_unit_risk = abs(close - stop_loss)
    return float(risk_budget / per_unit_risk) if per_unit_risk else 0.0


def config_as_dict(config: TradingConfig) -> dict[str, float]:
    """Serialize trading config for reports."""

    return asdict(config)

