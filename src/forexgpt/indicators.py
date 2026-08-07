"""Technical indicators implemented with pandas and numpy.

The project avoids TA-Lib in the core path so every indicator can be audited,
ported to Power BI/DAX, and explained in the final report.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def sma(series: pd.Series, window: int) -> pd.Series:
    """Simple moving average."""

    return series.rolling(window=window, min_periods=window).mean()


def ema(series: pd.Series, span: int) -> pd.Series:
    """Exponential moving average."""

    return series.ewm(span=span, adjust=False, min_periods=span).mean()


def wma(series: pd.Series, window: int) -> pd.Series:
    """Weighted moving average with linearly increasing weights."""

    weights = np.arange(1, window + 1, dtype=float)
    return series.rolling(window, min_periods=window).apply(
        lambda values: float(np.dot(values, weights) / weights.sum()),
        raw=True,
    )


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Relative Strength Index using Wilder-style exponential smoothing."""

    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def macd(
    close: pd.Series,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> pd.DataFrame:
    """Moving Average Convergence Divergence."""

    macd_line = ema(close, fast) - ema(close, slow)
    signal_line = ema(macd_line, signal)
    hist = macd_line - signal_line
    return pd.DataFrame(
        {
            "MACD": macd_line,
            "MACD_Signal": signal_line,
            "MACD_Hist": hist,
        }
    )


def true_range(high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    """True range for ATR and ADX calculations."""

    previous_close = close.shift(1)
    ranges = pd.concat(
        [
            high - low,
            (high - previous_close).abs(),
            (low - previous_close).abs(),
        ],
        axis=1,
    )
    return ranges.max(axis=1)


def atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """Average True Range."""

    return true_range(high, low, close).ewm(alpha=1 / period, min_periods=period, adjust=False).mean()


def adx(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 14,
) -> pd.DataFrame:
    """Average Directional Index with +DI and -DI."""

    high_diff = high.diff()
    low_diff = -low.diff()
    plus_dm = pd.Series(np.where((high_diff > low_diff) & (high_diff > 0), high_diff, 0.0), index=high.index)
    minus_dm = pd.Series(np.where((low_diff > high_diff) & (low_diff > 0), low_diff, 0.0), index=high.index)

    atr_value = atr(high, low, close, period).replace(0, np.nan)
    plus_di = 100 * plus_dm.ewm(alpha=1 / period, min_periods=period, adjust=False).mean() / atr_value
    minus_di = 100 * minus_dm.ewm(alpha=1 / period, min_periods=period, adjust=False).mean() / atr_value
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)
    adx_value = dx.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    return pd.DataFrame({"+DI_14": plus_di, "-DI_14": minus_di, "ADX_14": adx_value})


def cci(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> pd.Series:
    """Commodity Channel Index."""

    typical_price = (high + low + close) / 3
    moving_average = typical_price.rolling(period, min_periods=period).mean()
    mean_deviation = typical_price.rolling(period, min_periods=period).apply(
        lambda values: float(np.mean(np.abs(values - np.mean(values)))),
        raw=True,
    )
    return (typical_price - moving_average) / (0.015 * mean_deviation.replace(0, np.nan))


def roc(close: pd.Series, period: int = 12) -> pd.Series:
    """Rate of change."""

    return close.pct_change(periods=period)


def obv(close: pd.Series, volume: pd.Series) -> pd.Series:
    """On-Balance Volume."""

    direction = np.sign(close.diff()).fillna(0)
    return (direction * volume).cumsum()


def mfi(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    volume: pd.Series,
    period: int = 14,
) -> pd.Series:
    """Money Flow Index."""

    typical_price = (high + low + close) / 3
    raw_money_flow = typical_price * volume
    positive_flow = raw_money_flow.where(typical_price.diff() > 0, 0.0)
    negative_flow = raw_money_flow.where(typical_price.diff() < 0, 0.0)
    positive_sum = positive_flow.rolling(period, min_periods=period).sum()
    negative_sum = negative_flow.rolling(period, min_periods=period).sum()
    ratio = positive_sum / negative_sum.replace(0, np.nan)
    return 100 - (100 / (1 + ratio))


def vwap(df: pd.DataFrame) -> pd.Series:
    """Intraday VWAP reset by calendar date."""

    typical_price = (df["High"] + df["Low"] + df["Close"]) / 3
    traded_value = typical_price * df["Volume"]
    if "DateTime" in df:
        session = pd.to_datetime(df["DateTime"]).dt.date
        return traded_value.groupby(session).cumsum() / df["Volume"].groupby(session).cumsum()
    return traded_value.cumsum() / df["Volume"].cumsum()


def bollinger_bands(
    close: pd.Series,
    period: int = 20,
    num_std: float = 2.0,
) -> pd.DataFrame:
    """Bollinger Bands, percent B, and bandwidth."""

    mid = sma(close, period)
    std = close.rolling(period, min_periods=period).std(ddof=0)
    upper = mid + num_std * std
    lower = mid - num_std * std
    width = (upper - lower) / mid.replace(0, np.nan)
    pct_b = (close - lower) / (upper - lower).replace(0, np.nan)
    return pd.DataFrame(
        {
            "BB_Upper": upper,
            "BB_Mid": mid,
            "BB_Lower": lower,
            "BB_PctB": pct_b,
            "BB_Width": width,
        }
    )


def ichimoku(high: pd.Series, low: pd.Series) -> pd.DataFrame:
    """Ichimoku Cloud components."""

    tenkan = (high.rolling(9, min_periods=9).max() + low.rolling(9, min_periods=9).min()) / 2
    kijun = (high.rolling(26, min_periods=26).max() + low.rolling(26, min_periods=26).min()) / 2
    span_a = ((tenkan + kijun) / 2).shift(26)
    span_b = (
        (high.rolling(52, min_periods=52).max() + low.rolling(52, min_periods=52).min()) / 2
    ).shift(26)
    return pd.DataFrame(
        {
            "Ichimoku_Tenkan": tenkan,
            "Ichimoku_Kijun": kijun,
            "Ichimoku_SpanA": span_a,
            "Ichimoku_SpanB": span_b,
        }
    )


def fibonacci_levels(high: pd.Series, low: pd.Series, period: int = 50) -> pd.DataFrame:
    """Rolling Fibonacci retracement levels."""

    rolling_high = high.rolling(period, min_periods=period).max()
    rolling_low = low.rolling(period, min_periods=period).min()
    spread = rolling_high - rolling_low
    return pd.DataFrame(
        {
            "Fib_236": rolling_high - 0.236 * spread,
            "Fib_382": rolling_high - 0.382 * spread,
            "Fib_500": rolling_high - 0.500 * spread,
            "Fib_618": rolling_high - 0.618 * spread,
            "Fib_786": rolling_high - 0.786 * spread,
        }
    )


def pivot_points(high: pd.Series, low: pd.Series, close: pd.Series) -> pd.DataFrame:
    """Classic pivot point levels based on the previous candle."""

    pivot = ((high + low + close) / 3).shift(1)
    return pd.DataFrame(
        {
            "Pivot": pivot,
            "Pivot_R1": 2 * pivot - low.shift(1),
            "Pivot_S1": 2 * pivot - high.shift(1),
            "Pivot_R2": pivot + (high.shift(1) - low.shift(1)),
            "Pivot_S2": pivot - (high.shift(1) - low.shift(1)),
        }
    )


def donchian_channels(high: pd.Series, low: pd.Series, period: int = 20) -> pd.DataFrame:
    """Donchian channel upper, lower, and middle bands."""

    upper = high.rolling(period, min_periods=period).max()
    lower = low.rolling(period, min_periods=period).min()
    return pd.DataFrame(
        {
            "Donchian_Upper": upper,
            "Donchian_Lower": lower,
            "Donchian_Mid": (upper + lower) / 2,
        }
    )


def keltner_channels(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 20,
    multiplier: float = 2.0,
) -> pd.DataFrame:
    """Keltner channels using EMA center line and ATR bands."""

    center = ema(close, period)
    range_value = atr(high, low, close, period)
    return pd.DataFrame(
        {
            "Keltner_Upper": center + multiplier * range_value,
            "Keltner_Mid": center,
            "Keltner_Lower": center - multiplier * range_value,
        }
    )


def stochastic_oscillator(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    k_period: int = 14,
    d_period: int = 3,
) -> pd.DataFrame:
    """Stochastic %K and %D oscillator."""

    lowest_low = low.rolling(k_period, min_periods=k_period).min()
    highest_high = high.rolling(k_period, min_periods=k_period).max()
    percent_k = 100 * (close - lowest_low) / (highest_high - lowest_low).replace(0, np.nan)
    percent_d = percent_k.rolling(d_period, min_periods=d_period).mean()
    return pd.DataFrame({"Stoch_K": percent_k, "Stoch_D": percent_d})


def williams_r(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """Williams percent R."""

    highest_high = high.rolling(period, min_periods=period).max()
    lowest_low = low.rolling(period, min_periods=period).min()
    return -100 * (highest_high - close) / (highest_high - lowest_low).replace(0, np.nan)


def supertrend(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 10,
    multiplier: float = 3.0,
) -> pd.DataFrame:
    """SuperTrend band and direction."""

    atr_value = atr(high, low, close, period)
    hl2 = (high + low) / 2
    basic_upper = (hl2 + multiplier * atr_value).to_numpy(dtype=float)
    basic_lower = (hl2 - multiplier * atr_value).to_numpy(dtype=float)
    close_values = close.to_numpy(dtype=float)
    final_upper = np.full(len(close), np.nan)
    final_lower = np.full(len(close), np.nan)
    trend = np.full(len(close), np.nan)
    direction = np.zeros(len(close), dtype=float)

    for i in range(len(close)):
        if np.isnan(basic_upper[i]) or np.isnan(basic_lower[i]):
            continue
        if i == 0 or np.isnan(final_upper[i - 1]):
            final_upper[i] = basic_upper[i]
            final_lower[i] = basic_lower[i]
            trend[i] = final_lower[i]
            direction[i] = 1
            continue

        final_upper[i] = (
            basic_upper[i]
            if basic_upper[i] < final_upper[i - 1] or close_values[i - 1] > final_upper[i - 1]
            else final_upper[i - 1]
        )
        final_lower[i] = (
            basic_lower[i]
            if basic_lower[i] > final_lower[i - 1] or close_values[i - 1] < final_lower[i - 1]
            else final_lower[i - 1]
        )

        if trend[i - 1] == final_upper[i - 1]:
            trend[i] = final_lower[i] if close_values[i] > final_upper[i] else final_upper[i]
        else:
            trend[i] = final_upper[i] if close_values[i] < final_lower[i] else final_lower[i]
        direction[i] = 1 if close_values[i] >= trend[i] else -1

    return pd.DataFrame(
        {
            "SuperTrend": pd.Series(trend, index=close.index),
            "SuperTrend_Direction": pd.Series(direction, index=close.index),
        }
    )


def parabolic_sar(
    high: pd.Series,
    low: pd.Series,
    step: float = 0.02,
    max_step: float = 0.2,
) -> pd.Series:
    """Parabolic SAR approximation."""

    high_values = high.to_numpy(dtype=float)
    low_values = low.to_numpy(dtype=float)
    sar = np.full(len(high), np.nan)
    if len(high) < 2:
        return pd.Series(sar, index=high.index)

    uptrend = True
    acceleration = step
    extreme_point = high_values[0]
    sar[0] = low_values[0]

    for i in range(1, len(high)):
        previous_sar = sar[i - 1]
        sar[i] = previous_sar + acceleration * (extreme_point - previous_sar)

        if uptrend:
            sar[i] = min(sar[i], low_values[i - 1], low_values[i - 2] if i > 1 else low_values[i - 1])
            if low_values[i] < sar[i]:
                uptrend = False
                sar[i] = extreme_point
                extreme_point = low_values[i]
                acceleration = step
            elif high_values[i] > extreme_point:
                extreme_point = high_values[i]
                acceleration = min(acceleration + step, max_step)
        else:
            sar[i] = max(sar[i], high_values[i - 1], high_values[i - 2] if i > 1 else high_values[i - 1])
            if high_values[i] > sar[i]:
                uptrend = True
                sar[i] = extreme_point
                extreme_point = high_values[i]
                acceleration = step
            elif low_values[i] < extreme_point:
                extreme_point = low_values[i]
                acceleration = min(acceleration + step, max_step)

    return pd.Series(sar, index=high.index)


def add_all_indicators(price_df: pd.DataFrame) -> pd.DataFrame:
    """Add a broad technical indicator set to each currency pair independently."""

    frames: list[pd.DataFrame] = []
    for _, pair_df in price_df.groupby("PairName", sort=False):
        df = pair_df.sort_values("DateTime").copy()
        close = df["Close"]
        high = df["High"]
        low = df["Low"]
        volume = df["Volume"]

        for window in [5, 10, 20, 50, 100]:
            df[f"SMA_{window}"] = sma(close, window)
            df[f"EMA_{window}"] = ema(close, window)
        for window in [10, 20, 50]:
            df[f"WMA_{window}"] = wma(close, window)

        df["RSI_14"] = rsi(close, 14)
        df = pd.concat([df, macd(close)], axis=1)
        df["ATR_14"] = atr(high, low, close, 14)
        df = pd.concat([df, adx(high, low, close, 14)], axis=1)
        df["CCI_20"] = cci(high, low, close, 20)
        df["ROC_12"] = roc(close, 12)
        df["OBV"] = obv(close, volume)
        df["MFI_14"] = mfi(high, low, close, volume, 14)
        df["VWAP"] = vwap(df)
        df = pd.concat([df, bollinger_bands(close)], axis=1)
        df = pd.concat([df, ichimoku(high, low)], axis=1)
        df = pd.concat([df, fibonacci_levels(high, low)], axis=1)
        df = pd.concat([df, pivot_points(high, low, close)], axis=1)
        df = pd.concat([df, donchian_channels(high, low)], axis=1)
        df = pd.concat([df, keltner_channels(high, low, close)], axis=1)
        df = pd.concat([df, stochastic_oscillator(high, low, close)], axis=1)
        df["Williams_R"] = williams_r(high, low, close)
        df = pd.concat([df, supertrend(high, low, close)], axis=1)
        df["Parabolic_SAR"] = parabolic_sar(high, low)

        frames.append(df)
    return pd.concat(frames, ignore_index=True)

