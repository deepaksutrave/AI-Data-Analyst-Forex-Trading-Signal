"""Command-line runner for the ForexGPT research pipeline."""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from forexgpt.backtest import run_backtest, signal_accuracy
from forexgpt.config import PROCESSED_DATA_DIR, RAW_DATA_DIR
from forexgpt.data import data_quality_report, load_mc_scenarios, load_price_data, load_trade_log
from forexgpt.features import engineer_features
from forexgpt.ml import attach_ml_probabilities, train_logistic_baseline
from forexgpt.risk import monte_carlo_metrics, trade_log_metrics
from forexgpt.signals import generate_signals, latest_signal

logger = logging.getLogger("forexgpt")


def _json_default(value: Any) -> Any:
    if isinstance(value, (np.integer, np.floating)):
        return float(value)
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


def run_pipeline(raw_dir: Path, output_dir: Path) -> dict[str, Any]:
    """Run ingestion, features, ML, signals, backtest, and risk summaries."""

    output_dir.mkdir(parents=True, exist_ok=True)
    prices = load_price_data(raw_dir / "forex_price_data.csv")
    trades = load_trade_log(raw_dir / "trade_log.csv")
    scenarios = load_mc_scenarios(raw_dir / "mc_scenarios.csv")

    quality = data_quality_report(prices)
    features = engineer_features(prices)
    model, model_metrics, importance = train_logistic_baseline(features)
    features = attach_ml_probabilities(features, model)
    signals = generate_signals(features)
    equity_curve, backtest_metrics = run_backtest(prices, signals)
    accuracy = signal_accuracy(features, signals)
    trade_metrics = trade_log_metrics(trades)
    mc_metrics = monte_carlo_metrics(scenarios)

    features.to_csv(output_dir / "engineered_features.csv", index=False)
    signals.to_csv(output_dir / "signals.csv", index=False)
    equity_curve.to_csv(output_dir / "backtest_equity_curve.csv", index=False)
    importance.head(40).to_csv(output_dir / "feature_importance.csv", index=False)
    quality.to_csv(output_dir / "data_quality_report.csv", index=False)

    summary = {
        "latest_signal": latest_signal(signals),
        "model_metrics": model_metrics,
        "signal_accuracy": accuracy,
        "backtest_metrics": backtest_metrics,
        "trade_log_metrics": trade_metrics,
        "monte_carlo_metrics": mc_metrics,
        "rows": {
            "prices": len(prices),
            "features": len(features),
            "signals": len(signals),
            "trades": len(trades),
            "scenarios": len(scenarios),
        },
    }
    (output_dir / "metrics.json").write_text(
        json.dumps(summary, indent=2, default=_json_default),
        encoding="utf-8",
    )
    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run ForexGPT analytics pipeline")
    parser.add_argument("--raw-dir", type=Path, default=RAW_DATA_DIR)
    parser.add_argument("--output-dir", type=Path, default=PROCESSED_DATA_DIR)
    parser.add_argument("--log-level", default="INFO")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO))
    summary = run_pipeline(args.raw_dir, args.output_dir)
    print(json.dumps(summary["latest_signal"], indent=2, default=_json_default))


if __name__ == "__main__":
    main()

