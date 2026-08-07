from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
START = pd.Timestamp("2023-01-01 00:00:00")
ROWS_PER_PAIR = 100


def normalize_external(path: Path, pair_id: int, pair_name: str) -> pd.DataFrame:
    source = pd.read_csv(path)
    source["DateTime"] = pd.to_datetime(source["time"], utc=True).dt.tz_localize(None)
    source = source.loc[source["DateTime"] >= START].sort_values("DateTime").head(ROWS_PER_PAIR).copy()
    if len(source) < ROWS_PER_PAIR:
        raise ValueError(f"{path.name} contains only {len(source)} rows after {START}")
    out = pd.DataFrame(
        {
            "DateTime": source["DateTime"],
            "PairID": pair_id,
            "PairName": pair_name,
            "Open": source["open"].astype(float),
            "High": source["high"].astype(float),
            "Low": source["low"].astype(float),
            "Close": source["close"].astype(float),
            "Volume": source["volume"].astype(float),
            "Spread": 1.0,
        }
    )
    return out.reset_index(drop=True)


def ema(values: pd.Series, span: int) -> pd.Series:
    result = pd.Series(index=values.index, dtype=float)
    alpha = 2 / (span + 1)
    for index, value in values.items():
        if pd.isna(value):
            result.loc[index] = np.nan
        elif index == values.index[0]:
            result.loc[index] = value
        else:
            result.loc[index] = alpha * value + (1 - alpha) * result.loc[values.index[values.index.get_loc(index) - 1]]
    return result


def reference_indicators(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    close = out["Close"]
    high = out["High"]
    low = out["Low"]
    previous_close = close.shift(1)
    out["Return_1"] = close.pct_change().fillna(0.0)
    delta = close.pct_change()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    out["SMA20"] = close.rolling(20, min_periods=20).mean()
    out["EMA20"] = ema(close, 20)
    average_gain = gain.rolling(14, min_periods=14).apply(lambda window: window[window > 0].mean(), raw=False)
    average_loss = loss.rolling(14, min_periods=14).apply(lambda window: window[window > 0].mean(), raw=False)
    rsi = 100 - 100 / (1 + average_gain / average_loss.replace(0, np.nan))
    valid_rsi_window = average_gain.notna() & average_loss.notna()
    out["RSI14"] = rsi.where(valid_rsi_window).mask(valid_rsi_window & rsi.isna(), 50.0)
    ema12 = ema(close, 12)
    ema26 = ema(close, 26)
    out["MACD"] = ema12 - ema26
    out["MACDSignal"] = ema(out["MACD"], 9)
    out["MACDHist"] = out["MACD"] - out["MACDSignal"]
    true_range = pd.concat(
        [high - low, (high - previous_close).abs(), (low - previous_close).abs()], axis=1
    ).max(axis=1)
    out["ATR14"] = true_range.rolling(14, min_periods=14).mean()
    out["BB_Mid"] = out["SMA20"]
    bb_std = close.rolling(20, min_periods=20).std(ddof=0)
    out["BB_Upper"] = out["BB_Mid"] + 2 * bb_std
    out["BB_Lower"] = out["BB_Mid"] - 2 * bb_std

    score = pd.Series(0.0, index=out.index)
    score += np.where(out["EMA20"].notna(), np.where(close > out["EMA20"], 0.2, -0.2), 0.0)
    score += np.where(out["RSI14"].notna(), np.where(out["RSI14"] < 30, 0.2, np.where(out["RSI14"] > 70, -0.2, 0.0)), 0.0)
    score += np.where(
        out["MACDSignal"].notna() & (out["MACDSignal"] != 0),
        np.where(out["MACD"] > out["MACDSignal"], 0.2, -0.2),
        0.0,
    )
    score += np.where(
        out["BB_Lower"].notna(),
        np.where(close < out["BB_Lower"], 0.2, np.where(close > out["BB_Upper"], -0.2, 0.0)),
        0.0,
    )
    out["ManualSignalScore"] = score
    out["PythonManualSignal"] = np.select(
        [score >= 0.35, score <= -0.35], ["BUY", "SELL"], default="HOLD"
    )
    return out


def main() -> None:
    eur = pd.read_csv(RAW_DIR / "forex_price_data.csv", parse_dates=["DateTime"]).head(ROWS_PER_PAIR).copy()
    eur["PairName"] = "EUR/USD"
    eur["PairID"] = 1
    eur = eur[["DateTime", "PairID", "PairName", "Open", "High", "Low", "Close", "Volume", "Spread"]]
    aud = normalize_external(RAW_DIR / "AUD_USD_H1_10y_20260709.csv", 2, "AUD/USD")
    gbp = normalize_external(RAW_DIR / "GBP_USD_H1_10y_20260709.csv", 3, "GBP/USD")
    prices = pd.concat([eur, aud, gbp], ignore_index=True)
    prices = prices.sort_values(["PairID", "DateTime"]).reset_index(drop=True)
    references = pd.concat(
        [reference_indicators(prices.loc[prices["PairID"] == pair_id].copy()) for pair_id in [1, 2, 3]],
        ignore_index=True,
    )
    references = references.sort_values(["PairID", "DateTime"]).reset_index(drop=True)

    aud.to_csv(RAW_DIR / "aud_usd_price_data.csv", index=False)
    gbp.to_csv(RAW_DIR / "gbp_usd_price_data.csv", index=False)
    prices.to_csv(PROCESSED_DIR / "validation_3pair_prices.csv", index=False)
    references.to_csv(PROCESSED_DIR / "validation_3pair_reference.csv", index=False)

    quality = []
    for pair_name, pair_df in prices.groupby("PairName"):
        quality.append(
            {
                "PairName": pair_name,
                "Rows": len(pair_df),
                "Start": pair_df["DateTime"].min().isoformat(sep=" "),
                "End": pair_df["DateTime"].max().isoformat(sep=" "),
                "Source": "Provided EUR/USD or Hugging Face OANDA H1 dataset",
                "SpreadAssumption": "Provided spread for EUR/USD; 1.0 validation assumption for AUD/USD and GBP/USD",
            }
        )
    pd.DataFrame(quality).to_csv(PROCESSED_DIR / "validation_3pair_quality.csv", index=False)
    (PROCESSED_DIR / "validation_3pair_metrics.json").write_text(
        json.dumps(
            {
                "pairs": ["EUR/USD", "AUD/USD", "GBP/USD"],
                "rows_per_pair": ROWS_PER_PAIR,
                "total_rows": len(prices),
                "source": "Hugging Face keeprich/oanda-trading-data for AUD/USD and GBP/USD; supplied file for EUR/USD",
                "spread_assumption": "1.0 for external pairs because the source contains OHLCV but no spread column",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Wrote {len(prices)} three-pair validation rows")
    print(quality)


if __name__ == "__main__":
    main()
