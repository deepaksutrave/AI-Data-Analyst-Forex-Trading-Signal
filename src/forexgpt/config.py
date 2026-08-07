"""Project configuration defaults."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"


@dataclass(frozen=True)
class TradingConfig:
    """Settings used by the signal and backtest engines."""

    initial_capital: float = 100_000.0
    risk_per_trade: float = 0.01
    atr_stop_multiple: float = 1.5
    atr_take_profit_multiple: float = 3.0
    pip_size: float = 0.0001
    annualization_factor: int = 252
    min_confidence_to_trade: float = 55.0


DEFAULT_TRADING_CONFIG = TradingConfig()

