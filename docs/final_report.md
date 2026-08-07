# ForexGPT AI Trading Agent - Final Report

## 1. Executive summary

ForexGPT is an AI-assisted FX signal platform for the Meridian FX Capital simulation described in the supplied project brief. The platform combines technical analysis, engineered market features, machine learning, reinforcement-learning environment design, risk management, backtesting, Power BI analytics, SQL modeling, API delivery, and Streamlit monitoring.

The working implementation uses the supplied CSV files:

- `forex_price_data.csv`: 500 EUR/USD hourly candles.
- `trade_log.csv`: 150 historical trades across EUR/USD, USD/JPY, GBP/USD, AUD/USD, and USD/INR.
- `mc_scenarios.csv`: 1,000 Monte Carlo portfolio PnL scenarios.

Because the raw candle data contains only EUR/USD, live signal generation is implemented for EUR/USD. Multi-pair performance and tail-risk analysis use the supplied trade log and Monte Carlo scenarios.

## 2. Business problem

FX desks need repeatable signal generation that blends price action, volatility, risk constraints, and model confidence. Manual signal generation is difficult to scale across market sessions, currency pairs, and regimes. ForexGPT addresses this by separating the workflow into:

1. Data ingestion and quality checks.
2. Technical indicator calculation.
3. Feature engineering.
4. ML directional modeling.
5. Ensemble signal scoring.
6. Risk management and position sizing.
7. Backtesting and validation.
8. Dashboard and API delivery.

## 3. Data overview

Price data:

- Rows: 500
- Pair: EUR/USD
- Frequency: hourly
- Date range: 2023-01-01 00:00:00 to 2023-01-21 19:00:00
- Columns: DateTime, PairID, PairName, Open, High, Low, Close, Volume, Spread

Trade log:

- Rows: 150
- Pairs: AUD/USD, EUR/USD, GBP/USD, USD/INR, USD/JPY
- Strategies: Composite, MACD_Trend, MA_Cross, ML_RF, ML_XGB, RL_PPO, RSI_Reversal

Monte Carlo scenarios:

- Rows: 1,000
- Risk drivers: parallel shift, volatility shock, correlation shock
- Outputs: EUR/USD PnL, USD/JPY PnL, GBP/USD PnL, portfolio PnL

## 4. Technical indicators

The Python module `forexgpt.indicators` implements the indicator layer from scratch. This improves auditability versus relying on black-box TA packages.

Implemented indicators include:

- SMA, EMA, WMA
- RSI
- MACD
- ATR and True Range
- ADX, +DI, -DI
- CCI
- ROC
- OBV
- MFI
- VWAP
- Bollinger Bands
- Ichimoku components
- Fibonacci retracement levels
- Pivot points
- Donchian channels
- Keltner channels
- Stochastic oscillator
- Williams %R
- SuperTrend
- Parabolic SAR

Example formulas:

- SMA = average close over the last N observations.
- EMA = alpha * current close + (1 - alpha) * previous EMA, where alpha = 2 / (N + 1).
- RSI = 100 - 100 / (1 + RS), where RS is average gain divided by average loss.
- ATR = smoothed average of true range.
- Bollinger %B = (close - lower band) / (upper band - lower band).

## 5. Feature engineering

The feature pipeline generates 225 model-ready features from the EUR/USD candle data. The feature categories are:

- Return features: 1, 2, 3, 5, 10, 20, and 50-period returns.
- Momentum features: price momentum over multiple horizons.
- Volatility features: rolling standard deviation, skew, and kurtosis.
- Rolling statistics: mean, min, max, range, and z-score.
- Volume features: rolling volume averages and volume ratios.
- Lag features: lagged close, return, RSI, MACD histogram, ATR, and Bollinger %B.
- Session features: London, New York, Tokyo, and London-New York overlap flags.
- Calendar features: hour, day of week, month, month-start, and month-end.
- Interaction features: trend-volatility, momentum-volatility, RSI-MACD, and spread-volatility interactions.
- Target features: next-bar return and directional target.

## 6. Machine learning model

The runtime available for this build has pandas and numpy but not scikit-learn. To keep the project runnable, the core package includes a dependency-light logistic classifier implemented with numpy gradient descent.

Baseline model results:

- Feature count: 225
- Train rows: 287
- Test rows: 112
- Train accuracy: 74.22 percent
- Test accuracy: 52.68 percent
- Test precision: 51.40 percent
- Test recall: 98.21 percent
- Test F1: 67.48 percent

Interpretation: the baseline has useful recall but weak holdout precision. This is normal for a small 500-row single-pair sample. In a production extension, the model layer should be expanded with TimeSeriesSplit validation, Random Forest, XGBoost, LightGBM, CatBoost, calibrated probabilities, SHAP explanations, and walk-forward model selection.

## 7. Signal engine

The ensemble signal engine combines:

- Technical score: trend, momentum, volatility, oscillator, and VWAP votes.
- ML score: probability of next candle being positive, normalized to -1 to +1.
- Confidence score: absolute ensemble conviction, ADX trend strength, model/technical agreement, and spread penalty.

Signal labels:

- STRONG_BUY
- BUY
- HOLD
- SELL
- STRONG_SELL

Latest generated signal:

- DateTime: 2023-01-21 19:00:00
- Pair: EUR/USD
- Close: 1.10895
- Signal: HOLD
- Technical score: -0.5403
- ML probability up: 72.86 percent
- Ensemble score: -0.1912
- Confidence: 43.67 percent
- Stop loss: 1.10685
- Take profit: 1.11315
- Risk-reward ratio: 2.0

## 8. Risk management

Implemented risk metrics include:

- Stop loss and take profit from ATR multiples.
- Suggested units from fixed fractional risk.
- Total return.
- Annualized return.
- Annualized volatility.
- Sharpe ratio.
- Sortino ratio.
- Calmar ratio.
- Maximum drawdown.
- VaR and CVaR.
- Profit factor.
- Payoff ratio.
- Expectancy.
- Kelly criterion.
- Monte Carlo VaR and CVaR.

Trade log summary:

- Total trades: 150
- Total PnL: $1,915
- Average PnL: $12.77
- Win rate: 56.0 percent
- Profit factor: 1.03
- Kelly fraction: 1.53 percent

Monte Carlo summary:

- Scenario count: 1,000
- Mean PnL: $4,871.34
- Worst case: -$269,801.36
- Best case: $375,103.83
- VaR 95: -$165,865.70
- CVaR 95: -$198,183.87
- Loss probability: 49.5 percent

## 9. Backtesting

The backtester uses next-bar execution to reduce lookahead bias. It applies the signal generated at one candle to the return of the following candle and subtracts spread-based transaction costs when positions change.

Backtest results:

- Initial capital: $100,000
- Final equity: $101,861.99
- Total return: 1.86 percent
- Annualized return: 0.94 percent
- Annualized volatility: 0.95 percent
- Sharpe ratio: 0.98
- Sortino ratio: 1.19
- Maximum drawdown: -0.91 percent
- Trade count proxy: 156 position changes
- Benchmark final equity: $102,629.24

Interpretation: the signal strategy was profitable on the supplied EUR/USD sample, but it underperformed buy-and-hold over this short window. That result should be treated as a validation sample, not as evidence of production alpha.

## 10. Reinforcement learning design

The `forexgpt.rl_env` module defines a custom FX trading environment. If Gymnasium is installed, it behaves like a standard `gym.Env`; otherwise it can still run as a plain Python simulator.

State space:

- Rolling feature window.
- Current position.
- Balance relative to starting capital.
- Equity peak.
- Current drawdown.

Action space:

- 0 = HOLD or FLAT
- 1 = BUY or LONG
- 2 = SELL or SHORT

Reward:

- PnL return scaled to pips.
- Transaction cost penalty.
- Drawdown penalty.

Production training roadmap:

- PPO for stable policy optimization.
- DQN for discrete action comparison.
- A2C for actor-critic baseline.
- SAC only after extending action space to continuous position sizing.

## 11. Power BI architecture

Power BI assets are included in:

- `powerbi/data_model.md`
- `powerbi/forexgpt_measures.dax`
- `powerbi/dax_measure_catalog.md`

The DAX file contains 160 measures across:

- Signals
- Trades
- Risk
- Pair analytics
- Strategy analytics
- Session analytics
- Monte Carlo
- Technical analysis
- ML
- RL
- Rolling windows
- Confidence bands

Dashboard pages planned:

1. Executive overview.
2. Signal dashboard.
3. Risk dashboard.
4. Performance dashboard.
5. Currency pair dashboard.
6. Reinforcement learning dashboard.
7. Explainability dashboard.

## 12. SQL database

The SQL schema implements a star model with:

- `dim_currency_pair`
- `dim_date`
- `dim_time`
- `dim_strategy`
- `dim_parameter`
- `fact_market_data`
- `fact_signals`
- `fact_trades`
- `fact_mc_scenarios`
- `fact_model_results`
- `fact_rl_episodes`

Indexes are included for pair/time filtering, signal filtering, trade strategy analysis, and Monte Carlo tail queries.

## 13. API and dashboard

FastAPI endpoints:

- `/health`
- `/signal`
- `/predict`
- `/backtest`
- `/metrics`
- `/model`
- `/dashboard`

Streamlit views:

- Signals
- Backtest
- Risk
- Data quality

## 14. Submission status

Completed in this project bundle:

- Python codebase with working signal pipeline.
- Technical indicators from scratch.
- Feature engineering with 225 features.
- ML baseline with metrics.
- RL environment scaffold.
- Backtesting framework.
- Risk management framework.
- Monte Carlo risk summary.
- Streamlit dashboard source.
- FastAPI API source.
- SQL star schema.
- R prototype.
- 160 DAX measures.
- Dashboard model guide.
- Documentation and presentation outline.

Not completed inside this runtime:

- Native PBIX file, because Power BI Desktop is not available here.
- Recorded 10-minute demo video.
- Full 30-page formatted PDF report.
- TensorFlow/PyTorch deep learning training, because the local runtime does not include those heavy libraries.

## 15. Recommendations

Before final submission:

1. Import processed CSVs into Power BI Desktop and apply the DAX library.
2. Add more raw candle data for all five currency pairs.
3. Train scikit-learn and XGBoost models after installing full requirements.
4. Train PPO/DQN with Gymnasium and Stable Baselines3.
5. Convert this Markdown report into a formatted PDF.
6. Record a 10-minute demo showing pipeline run, dashboard, and API endpoints.

