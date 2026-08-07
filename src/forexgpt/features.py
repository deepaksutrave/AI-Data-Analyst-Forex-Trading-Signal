"""Feature engineering pipeline for FX signal modeling."""

from __future__ import annotations

import numpy as np
import pandas as pd

from forexgpt.indicators import add_all_indicators


BASE_EXCLUDE_COLUMNS = {
    "DateTime",
    "PairName",
    "PairID",
    "TargetUp",
    "TargetSignal",
    "FutureReturn_1",
    "Session",
}


def add_calendar_session_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add hour, day, month, and trading-session flags."""

    out = df.copy()
    dt = pd.to_datetime(out["DateTime"])
    out["Hour"] = dt.dt.hour
    out["DayOfWeek"] = dt.dt.dayofweek
    out["DayOfMonth"] = dt.dt.day
    out["Month"] = dt.dt.month
    out["IsMonthStart"] = dt.dt.is_month_start.astype(int)
    out["IsMonthEnd"] = dt.dt.is_month_end.astype(int)
    out["IsLondonSession"] = ((out["Hour"] >= 8) & (out["Hour"] <= 16)).astype(int)
    out["IsNewYorkSession"] = ((out["Hour"] >= 13) & (out["Hour"] <= 21)).astype(int)
    out["IsTokyoSession"] = ((out["Hour"] >= 0) & (out["Hour"] <= 8)).astype(int)
    out["IsLondonNewYorkOverlap"] = ((out["Hour"] >= 13) & (out["Hour"] <= 16)).astype(int)
    out["Session"] = np.select(
        [
            out["IsLondonNewYorkOverlap"].eq(1),
            out["IsLondonSession"].eq(1),
            out["IsNewYorkSession"].eq(1),
            out["IsTokyoSession"].eq(1),
        ],
        ["London-NY Overlap", "London", "New York", "Tokyo"],
        default="Sydney/Other",
    )
    return out


def engineer_features(price_df: pd.DataFrame) -> pd.DataFrame:
    """Build technical, statistical, lag, calendar, and target features."""

    df = add_all_indicators(price_df)
    df = add_calendar_session_features(df)
    frames: list[pd.DataFrame] = []

    for _, pair_df in df.groupby("PairName", sort=False):
        pair = pair_df.sort_values("DateTime").copy()
        close = pair["Close"]
        high = pair["High"]
        low = pair["Low"]
        open_ = pair["Open"]
        volume = pair["Volume"]

        pair["Return_1"] = close.pct_change()
        pair["LogReturn_1"] = np.log(close / close.shift(1))
        pair["CandleBody"] = (close - open_) / open_.replace(0, np.nan)
        pair["HighLowRange"] = (high - low) / close.replace(0, np.nan)
        pair["UpperWick"] = (high - np.maximum(open_, close)) / close.replace(0, np.nan)
        pair["LowerWick"] = (np.minimum(open_, close) - low) / close.replace(0, np.nan)
        pair["CloseLocation"] = (close - low) / (high - low).replace(0, np.nan)
        pair["SpreadPct"] = pair["Spread"] * 0.0001 / close.replace(0, np.nan)

        for period in [2, 3, 5, 10, 20, 50]:
            pair[f"Return_{period}"] = close.pct_change(period)
            pair[f"Momentum_{period}"] = close - close.shift(period)
            pair[f"VolumeChange_{period}"] = volume.pct_change(period)

        for window in [5, 10, 20, 50, 100]:
            returns = pair["Return_1"]
            rolling_mean = close.rolling(window, min_periods=window).mean()
            rolling_std = close.rolling(window, min_periods=window).std(ddof=0)
            pair[f"RollingMean_{window}"] = rolling_mean
            pair[f"RollingStd_{window}"] = rolling_std
            pair[f"RollingMin_{window}"] = close.rolling(window, min_periods=window).min()
            pair[f"RollingMax_{window}"] = close.rolling(window, min_periods=window).max()
            pair[f"RollingRange_{window}"] = (
                pair[f"RollingMax_{window}"] - pair[f"RollingMin_{window}"]
            )
            pair[f"ZScore_{window}"] = (close - rolling_mean) / rolling_std.replace(0, np.nan)
            pair[f"Volatility_{window}"] = returns.rolling(window, min_periods=window).std(ddof=0)
            pair[f"Skew_{window}"] = returns.rolling(window, min_periods=window).skew()
            pair[f"Kurtosis_{window}"] = returns.rolling(window, min_periods=window).kurt()
            pair[f"VolumeSMA_{window}"] = volume.rolling(window, min_periods=window).mean()
            pair[f"VolumeRatio_{window}"] = volume / pair[f"VolumeSMA_{window}"].replace(0, np.nan)

        extra_features: dict[str, pd.Series | np.ndarray] = {}
        for lag in range(1, 11):
            for col in ["Close", "Return_1", "RSI_14", "MACD_Hist", "ATR_14", "BB_PctB"]:
                if col in pair:
                    extra_features[f"{col}_Lag{lag}"] = pair[col].shift(lag)

        ema_above = (pair["EMA_10"] > pair["EMA_50"]).astype(int)
        close_above_vwap = (pair["Close"] > pair["VWAP"]).astype(int)
        close_above_bb_mid = (pair["Close"] > pair["BB_Mid"]).astype(int)
        macd_positive = (pair["MACD_Hist"] > 0).astype(int)
        adx_trend = (pair["ADX_14"] > 25).astype(int)
        rsi_overbought = (pair["RSI_14"] > 70).astype(int)
        rsi_oversold = (pair["RSI_14"] < 30).astype(int)
        future_return = close.shift(-1) / close - 1
        threshold = pair["Return_1"].rolling(50, min_periods=20).std(ddof=0).fillna(0) * 0.25
        extra_features.update(
            {
                "EMA10_Above_EMA50": ema_above,
                "Close_Above_VWAP": close_above_vwap,
                "Close_Above_BB_Mid": close_above_bb_mid,
                "MACD_Positive": macd_positive,
                "ADX_Trend": adx_trend,
                "RSI_Overbought": rsi_overbought,
                "RSI_Oversold": rsi_oversold,
                "TrendVolInteraction": ema_above * pair["Volatility_20"],
                "MomentumVolInteraction": pair["Return_5"] * pair["Volatility_20"],
                "RSI_MACD_Interaction": pair["RSI_14"] * pair["MACD_Hist"],
                "SpreadVolInteraction": pair["SpreadPct"] * pair["Volatility_20"],
                "FutureReturn_1": future_return,
                "TargetUp": np.where(future_return.isna(), np.nan, future_return > 0),
                "TargetSignal": np.select(
                    [future_return > threshold, future_return < -threshold],
                    [1, -1],
                    default=0,
                ),
            }
        )
        pair = pd.concat([pair, pd.DataFrame(extra_features, index=pair.index)], axis=1)
        frames.append(pair)

    return pd.concat(frames, ignore_index=True)


def select_feature_columns(df: pd.DataFrame) -> list[str]:
    """Return numeric feature columns that are suitable for modeling."""

    columns: list[str] = []
    for col in df.columns:
        if col in BASE_EXCLUDE_COLUMNS:
            continue
        if pd.api.types.is_numeric_dtype(df[col]):
            columns.append(col)
    return columns


def model_matrix(
    feature_df: pd.DataFrame,
    target_col: str = "TargetUp",
) -> tuple[pd.DataFrame, pd.Series, list[str]]:
    """Return cleaned X, y, and feature names for supervised learning."""

    columns = select_feature_columns(feature_df)
    clean = feature_df[columns + [target_col]].replace([np.inf, -np.inf], np.nan).dropna()
    if clean.empty:
        raise ValueError("No complete modeling rows are available after feature engineering")
    x = clean[columns].astype(float)
    y = clean[target_col].astype(int)
    return x, y, columns
