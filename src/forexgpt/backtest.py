"""Vectorized backtesting for signal research."""

from __future__ import annotations

import pandas as pd

from forexgpt.config import DEFAULT_TRADING_CONFIG, TradingConfig
from forexgpt.risk import risk_metrics_from_returns


def run_backtest(
    price_df: pd.DataFrame,
    signals: pd.DataFrame,
    config: TradingConfig = DEFAULT_TRADING_CONFIG,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Run a simple next-bar execution backtest with spread costs."""

    merged = price_df.merge(
        signals[["DateTime", "PairName", "SignalType", "Direction", "Confidence"]],
        on=["DateTime", "PairName"],
        how="left",
    ).sort_values(["PairName", "DateTime"])

    frames: list[pd.DataFrame] = []
    for _, pair_df in merged.groupby("PairName", sort=False):
        pair = pair_df.copy()
        pair["RawReturn"] = pair["Close"].pct_change().fillna(0.0)
        confident = pair["Confidence"].fillna(0) >= config.min_confidence_to_trade
        pair["Position"] = pair["Direction"].where(confident, 0).fillna(0).astype(int)
        pair["ExecutedPosition"] = pair["Position"].shift(1).fillna(0)
        pair["Turnover"] = pair["ExecutedPosition"].diff().abs().fillna(pair["ExecutedPosition"].abs())
        pair["SpreadCost"] = pair["Turnover"] * pair["Spread"].fillna(0) * config.pip_size / pair[
            "Close"
        ].replace(0, pd.NA)
        pair["StrategyReturn"] = (
            pair["ExecutedPosition"] * pair["RawReturn"] - pair["SpreadCost"].fillna(0.0)
        )
        frames.append(pair)

    result = pd.concat(frames, ignore_index=True)
    result["Equity"] = config.initial_capital * (1 + result["StrategyReturn"]).cumprod()
    result["BenchmarkEquity"] = config.initial_capital * (1 + result["RawReturn"]).cumprod()
    result["Drawdown"] = result["Equity"] - result["Equity"].cummax()
    result["DrawdownPct"] = result["Drawdown"] / result["Equity"].cummax().replace(0, pd.NA)

    metrics = risk_metrics_from_returns(
        result["StrategyReturn"],
        initial_capital=config.initial_capital,
        annualization_factor=config.annualization_factor,
    )
    metrics["final_equity"] = float(result["Equity"].iloc[-1]) if not result.empty else config.initial_capital
    metrics["benchmark_final_equity"] = (
        float(result["BenchmarkEquity"].iloc[-1]) if not result.empty else config.initial_capital
    )
    metrics["trade_count"] = float((result["Turnover"] > 0).sum())
    return result, metrics


def signal_accuracy(price_features: pd.DataFrame, signals: pd.DataFrame) -> dict[str, float]:
    """Compare directional signals with next-bar realized returns."""

    check = price_features[["DateTime", "PairName", "FutureReturn_1"]].merge(
        signals[["DateTime", "PairName", "Direction"]],
        on=["DateTime", "PairName"],
        how="inner",
    )
    check = check[check["Direction"] != 0].dropna()
    if check.empty:
        return {"signal_rows": 0.0, "directional_accuracy": 0.0}
    realized = check["FutureReturn_1"].gt(0).astype(int).replace({0: -1})
    accuracy = (realized == check["Direction"]).mean()
    return {
        "signal_rows": float(len(check)),
        "directional_accuracy": float(accuracy),
    }

