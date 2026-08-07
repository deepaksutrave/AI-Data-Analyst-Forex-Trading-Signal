# Data Dictionary

## Raw price data

| Column | Type | Description |
|---|---|---|
| `DateTime` | datetime | Candle timestamp. |
| `PairID` | integer | Currency pair identifier. |
| `PairName` | text | Currency pair such as EUR/USD. |
| `Open` | decimal | Candle open price. |
| `High` | decimal | Candle high price. |
| `Low` | decimal | Candle low price. |
| `Close` | decimal | Candle close price. |
| `Volume` | numeric | Candle volume proxy. |
| `Spread` | decimal | Spread in pips. |

## Signal output

| Column | Type | Description |
|---|---|---|
| `TechnicalScore` | decimal | Rule-based score from -1 to +1. |
| `ML_ProbUp` | decimal | Probability next return is positive. |
| `ML_Score` | decimal | ML probability mapped to -1 to +1. |
| `EnsembleScore` | decimal | Weighted technical and ML score. |
| `Confidence` | decimal | Signal confidence from 0 to 100. |
| `SignalType` | text | STRONG_BUY, BUY, HOLD, SELL, or STRONG_SELL. |
| `Direction` | integer | 1 long, 0 flat, -1 short. |
| `StopLoss` | decimal | ATR-based stop loss. |
| `TakeProfit` | decimal | ATR-based take profit. |
| `RiskReward` | decimal | Take-profit distance divided by stop distance. |
| `SuggestedUnits` | decimal | Fixed-fractional position-size estimate. |

## Trade log

| Column | Type | Description |
|---|---|---|
| `TradeID` | integer | Trade identifier. |
| `PairName` | text | Traded currency pair. |
| `StrategyName` | text | Strategy that generated the trade. |
| `SignalType` | text | Signal class. |
| `Direction` | text | LONG or SHORT. |
| `EntryPrice` | decimal | Trade entry price. |
| `ExitPrice` | decimal | Trade exit price. |
| `PositionSize` | decimal | Units traded. |
| `PnL` | decimal | Profit and loss. |
| `PnL_Pips` | decimal | Profit and loss in pips. |
| `HoldingDays` | decimal | Holding period in days. |
| `Commission` | decimal | Trade commission. |
| `IsOpen` | boolean | Open-trade flag. |

## Monte Carlo scenarios

| Column | Type | Description |
|---|---|---|
| `ScenarioID` | integer | Scenario identifier. |
| `ParallelShift` | decimal | Yield/market parallel shift driver. |
| `VolShock` | decimal | Volatility shock driver. |
| `CorrShock` | decimal | Correlation shock driver. |
| `EURUSD_PnL` | decimal | EUR/USD scenario PnL. |
| `USDJPY_PnL` | decimal | USD/JPY scenario PnL. |
| `GBPUSD_PnL` | decimal | GBP/USD scenario PnL. |
| `PortfolioPnL` | decimal | Total portfolio scenario PnL. |

