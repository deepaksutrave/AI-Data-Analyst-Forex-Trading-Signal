# Power BI Data Model

## Star schema

Fact tables:

- `FactMarketData`: one row per pair per candle with OHLCV, spread, returns, and selected indicators.
- `FactSignals`: one row per generated signal with technical score, ML probability, confidence, stops, take profit, and risk-reward.
- `FactTrades`: one row per completed or open trade from the historical trade log.
- `FactMCScenarios`: one row per Monte Carlo scenario.
- `FactModelResults`: one row per model training/evaluation run.
- `FactRLEpisodes`: one row per derived reinforcement-learning evaluation episode from `data/processed/rl_episodes.csv`.

Dimension tables:

- `DimCurrencyPair`: pair metadata, base currency, quote currency, region, pip size.
- `DimDate`: calendar attributes for daily slicing.
- `DimTime`: hour/minute/session metadata and London-New York overlap flag.
- `DimStrategy`: strategy family, model/rule type, and risk level.
- `DimParameter`: model and dashboard assumptions such as starting capital and confidence thresholds.

## Relationships

- `DimCurrencyPair[PairID]` to each fact table's `PairID`.
- `DimDate[DateKey]` to `FactMarketData`, `FactSignals`, and `FactTrades`.
- `DimTime[TimeKey]` to `FactMarketData`, `FactSignals`, and `FactTrades`.
- `DimStrategy[StrategyID]` to `FactTrades[StrategyID]`.

Use single-direction filtering from dimensions to facts. Keep Monte Carlo scenarios independent unless scenario metadata dimensions are added later.

## Dashboard pages

1. Executive overview: total PnL, Sharpe, drawdown, latest signal, and loss probability.
2. Signal dashboard: signal distribution, confidence trend, accuracy by confidence band.
3. Risk dashboard: VaR, CVaR, drawdown, Kelly, exposure, and risk score.
4. Performance dashboard: equity curve, benchmark comparison, strategy ranking.
5. Currency pair dashboard: pair PnL, pair win rate, volatility, and regime state.
6. Reinforcement learning dashboard: reward, episode PnL, drawdown, and policy comparison.
7. Explainability dashboard: top model coefficients, signal drivers, and false positives.
