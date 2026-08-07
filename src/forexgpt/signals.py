"""Signal generation and ensemble scoring."""

from __future__ import annotations

import numpy as np
import pandas as pd

from forexgpt.config import DEFAULT_TRADING_CONFIG, TradingConfig
from forexgpt.risk import position_size, stop_take_profit


def _vote(condition: pd.Series, positive: float, negative: float = 0.0) -> pd.Series:
    return pd.Series(np.where(condition.fillna(False), positive, negative), index=condition.index)


def add_technical_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Build normalized technical-analysis voting scores."""

    out = df.copy()
    score = pd.Series(0.0, index=out.index)

    score += _vote(out["EMA_10"] > out["EMA_50"], 0.18, -0.18)
    score += _vote(out["Close"] > out["VWAP"], 0.08, -0.08)
    score += _vote(out["MACD_Hist"] > 0, 0.14, -0.14)
    score += _vote(out["+DI_14"] > out["-DI_14"], 0.10, -0.10)
    score += _vote(out["SuperTrend_Direction"] > 0, 0.12, -0.12)
    score += pd.Series(
        np.select(
            [out["RSI_14"] < 30, out["RSI_14"] > 70],
            [0.14, -0.14],
            default=0.0,
        ),
        index=out.index,
    )
    score += pd.Series(
        np.select(
            [out["BB_PctB"] < 0.15, out["BB_PctB"] > 0.85],
            [0.08, -0.08],
            default=0.0,
        ),
        index=out.index,
    )
    score += pd.Series(
        np.select(
            [out["Stoch_K"] < 20, out["Stoch_K"] > 80],
            [0.06, -0.06],
            default=0.0,
        ),
        index=out.index,
    )
    score += pd.Series(
        np.select(
            [out["Williams_R"] < -80, out["Williams_R"] > -20],
            [0.05, -0.05],
            default=0.0,
        ),
        index=out.index,
    )

    trend_strength = (out["ADX_14"].fillna(0) / 50).clip(0, 1)
    score = (score * (0.75 + 0.25 * trend_strength)).clip(-1, 1)
    out["TechnicalScore"] = score
    return out


def signal_label(score: float, confidence: float) -> str:
    """Convert ensemble score and confidence into a trading signal."""

    if confidence < 35:
        return "HOLD"
    if score >= 0.65:
        return "STRONG_BUY"
    if score >= 0.20:
        return "BUY"
    if score <= -0.65:
        return "STRONG_SELL"
    if score <= -0.20:
        return "SELL"
    return "HOLD"


def generate_signals(
    feature_df: pd.DataFrame,
    config: TradingConfig = DEFAULT_TRADING_CONFIG,
) -> pd.DataFrame:
    """Generate ensemble signals, confidence scores, stops, and sizing."""

    scored = add_technical_scores(feature_df)
    ml_score = (
        scored["ML_Score"].fillna(0.0)
        if "ML_Score" in scored
        else pd.Series(0.0, index=scored.index)
    )
    if "ML_ProbUp" not in scored:
        scored["ML_ProbUp"] = 0.5
    scored["ML_Score"] = ml_score
    scored["EnsembleScore"] = (0.65 * scored["TechnicalScore"] + 0.35 * ml_score).clip(-1, 1)

    agreement_bonus = np.where(
        np.sign(scored["TechnicalScore"].fillna(0)) == np.sign(ml_score),
        12,
        0,
    )
    spread_denom = scored["SpreadPct"].quantile(0.90)
    if pd.isna(spread_denom) or spread_denom == 0:
        spread_denom = 1.0
    scored["Confidence"] = (
        35
        + 50 * scored["EnsembleScore"].abs()
        + 10 * (scored["ADX_14"].fillna(0) / 50).clip(0, 1)
        + agreement_bonus
        - 8 * (scored["SpreadPct"].fillna(0) / spread_denom).clip(0, 1)
    ).clip(0, 100)
    scored["SignalType"] = [
        signal_label(float(score), float(confidence))
        for score, confidence in zip(scored["EnsembleScore"], scored["Confidence"], strict=False)
    ]
    direction_map = {"STRONG_BUY": 1, "BUY": 1, "HOLD": 0, "SELL": -1, "STRONG_SELL": -1}
    scored["Direction"] = scored["SignalType"].map(direction_map).fillna(0).astype(int)

    stops: list[float] = []
    take_profits: list[float] = []
    risk_rewards: list[float] = []
    sizes: list[float] = []
    for row in scored.itertuples(index=False):
        direction = int(getattr(row, "Direction"))
        stop, take_profit, rr = stop_take_profit(
            close=float(getattr(row, "Close")),
            atr_value=float(getattr(row, "ATR_14")) if pd.notna(getattr(row, "ATR_14")) else np.nan,
            direction=direction if direction else 1,
            config=config,
        )
        size = 0.0 if direction == 0 else position_size(
            equity=config.initial_capital,
            close=float(getattr(row, "Close")),
            stop_loss=stop,
            config=config,
        )
        stops.append(stop)
        take_profits.append(take_profit)
        risk_rewards.append(rr)
        sizes.append(size)

    scored["StopLoss"] = stops
    scored["TakeProfit"] = take_profits
    scored["RiskReward"] = risk_rewards
    scored["SuggestedUnits"] = sizes

    columns = [
        "DateTime",
        "PairID",
        "PairName",
        "Close",
        "TechnicalScore",
        "ML_ProbUp",
        "ML_Score",
        "EnsembleScore",
        "Confidence",
        "SignalType",
        "Direction",
        "StopLoss",
        "TakeProfit",
        "RiskReward",
        "SuggestedUnits",
    ]
    return scored[[col for col in columns if col in scored.columns]].copy()


def latest_signal(signals: pd.DataFrame) -> dict[str, object]:
    """Return the most recent signal row as a dictionary."""

    if signals.empty:
        return {}
    row = signals.sort_values("DateTime").iloc[-1]
    return row.to_dict()
