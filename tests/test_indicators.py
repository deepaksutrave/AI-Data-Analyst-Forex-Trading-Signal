from __future__ import annotations

import unittest

import pandas as pd

from forexgpt.indicators import add_all_indicators, ema, rsi, sma


class IndicatorTests(unittest.TestCase):
    def test_sma_and_ema_have_expected_shape(self) -> None:
        series = pd.Series([1, 2, 3, 4, 5], dtype=float)
        self.assertEqual(float(sma(series, 3).iloc[-1]), 4.0)
        self.assertEqual(len(ema(series, 3)), 5)

    def test_rsi_bounds(self) -> None:
        series = pd.Series(
            [1.0, 1.2, 1.1, 1.3, 1.0, 1.4, 1.2, 1.5, 1.1, 1.6] * 5
        )
        value = rsi(series, 14).dropna().iloc[-1]
        self.assertGreaterEqual(value, 0)
        self.assertLessEqual(value, 100)

    def test_add_all_indicators(self) -> None:
        df = pd.DataFrame(
            {
                "DateTime": pd.date_range("2024-01-01", periods=120, freq="h"),
                "PairID": 1,
                "PairName": "EUR/USD",
                "Open": [1.10 + i * 0.0001 for i in range(120)],
                "High": [1.101 + i * 0.0001 for i in range(120)],
                "Low": [1.099 + i * 0.0001 for i in range(120)],
                "Close": [1.1005 + i * 0.0001 for i in range(120)],
                "Volume": [1000 + i for i in range(120)],
                "Spread": 1.2,
            }
        )
        out = add_all_indicators(df)
        self.assertIn("RSI_14", out)
        self.assertIn("MACD_Hist", out)
        self.assertIn("SuperTrend", out)


if __name__ == "__main__":
    unittest.main()
