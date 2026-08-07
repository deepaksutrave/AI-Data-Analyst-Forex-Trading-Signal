"""Data loading and validation utilities."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

REQUIRED_PRICE_COLUMNS = {
    "DateTime",
    "PairID",
    "PairName",
    "Open",
    "High",
    "Low",
    "Close",
    "Volume",
    "Spread",
}


def load_price_data(path: str | Path) -> pd.DataFrame:
    """Load OHLCV forex price data and normalize dtypes."""

    df = pd.read_csv(path)
    missing = REQUIRED_PRICE_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Price file is missing required columns: {sorted(missing)}")

    df = df.copy()
    df["DateTime"] = pd.to_datetime(df["DateTime"], errors="coerce")
    if df["DateTime"].isna().any():
        bad_rows = int(df["DateTime"].isna().sum())
        raise ValueError(f"Price file contains {bad_rows} invalid DateTime values")

    numeric_cols = ["Open", "High", "Low", "Close", "Volume", "Spread"]
    df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors="coerce")
    if df[numeric_cols].isna().any().any():
        raise ValueError("Price file contains non-numeric OHLCV/spread values")

    df = df.sort_values(["PairID", "DateTime"]).reset_index(drop=True)
    logger.info("Loaded %s price rows from %s", len(df), path)
    return df


def load_trade_log(path: str | Path) -> pd.DataFrame:
    """Load historical trade log data."""

    df = pd.read_csv(path)
    for col in ["EntryDateTime", "ExitDateTime"]:
        if col in df:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    numeric_cols = [
        "EntryPrice",
        "ExitPrice",
        "PositionSize",
        "PnL",
        "PnL_Pips",
        "HoldingDays",
        "Commission",
    ]
    for col in numeric_cols:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    logger.info("Loaded %s trade rows from %s", len(df), path)
    return df


def load_mc_scenarios(path: str | Path) -> pd.DataFrame:
    """Load Monte Carlo stress-scenario output."""

    df = pd.read_csv(path)
    numeric_cols = [c for c in df.columns if c != "ScenarioID"]
    df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors="coerce")
    logger.info("Loaded %s Monte Carlo rows from %s", len(df), path)
    return df


def data_quality_report(price_df: pd.DataFrame) -> pd.DataFrame:
    """Return a compact data quality report for OHLCV data."""

    rows: list[dict[str, object]] = []
    for pair_name, pair_df in price_df.groupby("PairName"):
        pair_df = pair_df.sort_values("DateTime")
        gaps = pair_df["DateTime"].diff().dropna()
        expected_gap = gaps.mode().iloc[0] if not gaps.empty else pd.NaT
        missing_counts = pair_df.isna().sum().sum()
        invalid_ohlc = (
            (pair_df["High"] < pair_df[["Open", "Close", "Low"]].max(axis=1))
            | (pair_df["Low"] > pair_df[["Open", "Close", "High"]].min(axis=1))
        ).sum()
        rows.append(
            {
                "PairName": pair_name,
                "Rows": len(pair_df),
                "Start": pair_df["DateTime"].min(),
                "End": pair_df["DateTime"].max(),
                "ExpectedGap": str(expected_gap),
                "MissingValues": int(missing_counts),
                "InvalidOHLC": int(invalid_ohlc),
            }
        )
    return pd.DataFrame(rows)

