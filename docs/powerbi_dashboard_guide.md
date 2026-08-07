# Power BI Dashboard Guide

## Files to import

The generated Power BI Project is available at `powerbi/ForexGPT.pbip`. Open that file in Power BI Desktop first. It already contains the CSV-backed semantic model, relationships, 160 measures, and six starter report pages. Use the manual import steps below if you prefer to rebuild or extend the model from scratch.

Import these generated files from `data/processed`:

- `engineered_features.csv`
- `signals.csv`
- `backtest_equity_curve.csv`
- `data_quality_report.csv`
- `feature_importance.csv`

Import these raw files from `data/raw`:

- `trade_log.csv`
- `mc_scenarios.csv`

## Model setup

1. Create the star schema described in `powerbi/data_model.md`.
2. Map `signals.csv` to `FactSignals`.
3. Map `engineered_features.csv` to `FactMarketData`.
4. Map `trade_log.csv` to `FactTrades`.
5. Map `mc_scenarios.csv` to `FactMCScenarios`.
6. Create `DimDate`, `DimTime`, `DimCurrencyPair`, and `DimStrategy`.
7. Paste measures from `powerbi/forexgpt_measures.dax`.

## Suggested pages

Executive dashboard:

- KPI cards: latest signal, total PnL, Sharpe, max drawdown, VaR 95.
- Line chart: equity and benchmark equity.
- Bar chart: PnL by strategy.

Signal dashboard:

- Signal distribution.
- Confidence trend.
- Signal accuracy by confidence band.
- Latest signal table.

Risk dashboard:

- Monte Carlo PnL histogram.
- VaR and CVaR cards.
- Drawdown curve.
- Kelly and exposure cards.

Performance dashboard:

- Strategy rank.
- Profit factor by strategy.
- Win rate by pair.
- Holding period distribution.

Currency pair dashboard:

- Pair PnL.
- Pair volatility.
- Pair win rate.
- Session performance.

RL dashboard:

- Episode reward.
- Episode PnL.
- RL drawdown.
- Policy comparison.

Explainability dashboard:

- Top feature coefficients.
- ML probability trend.
- False positive signal table.
- Confidence versus realized return scatter plot.
