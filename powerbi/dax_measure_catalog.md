# ForexGPT Power BI DAX Library

This catalog contains 160 measures grouped by dashboard domain.

| # | Category | Measure | Description |
|---:|---|---|---|
| 1 | Signals | `Total Signals` | Total generated signal rows. |
| 2 | Signals | `Buy Signals` | Count of BUY signals. |
| 3 | Signals | `Sell Signals` | Count of SELL signals. |
| 4 | Signals | `Hold Signals` | Count of HOLD signals. |
| 5 | Signals | `Strong Buy Signals` | Count of STRONG_BUY signals. |
| 6 | Signals | `Strong Sell Signals` | Count of STRONG_SELL signals. |
| 7 | Signals | `Average Confidence` | Average signal confidence. |
| 8 | Signals | `High Confidence Signals` | Signals at or above 70 percent confidence. |
| 9 | Signals | `High Confidence Rate` | Share of signals at or above 70 percent confidence. |
| 10 | Signals | `Average Signal Score` | Average ensemble score. |
| 11 | Signals | `Signal Agreement Score` | Average absolute ensemble score as a conviction proxy. |
| 12 | Signals | `Signal Accuracy` | Share of non-hold signals matching next-bar direction. |
| 13 | Trades | `Total Trades` | Total trade count. |
| 14 | Trades | `Closed Trades` | Closed trade count. |
| 15 | Trades | `Open Trades` | Open trade count. |
| 16 | Trades | `Total PnL` | Total profit and loss. |
| 17 | Trades | `Total Commission` | Total commissions. |
| 18 | Trades | `Net PnL` | PnL after commission. |
| 19 | Trades | `Gross Profit` | Sum of winning PnL. |
| 20 | Trades | `Gross Loss` | Absolute sum of losing PnL. |
| 21 | Trades | `Winning Trades` | Count of positive-PnL trades. |
| 22 | Trades | `Losing Trades` | Count of negative-PnL trades. |
| 23 | Trades | `Win Rate` | Winning trades divided by all trades. |
| 24 | Trades | `Loss Rate` | Losing trades divided by all trades. |
| 25 | Trades | `Average PnL` | Average PnL per trade. |
| 26 | Trades | `Average Win` | Average winning trade. |
| 27 | Trades | `Average Loss` | Average losing trade. |
| 28 | Trades | `Profit Factor` | Gross profit divided by gross loss. |
| 29 | Trades | `Payoff Ratio` | Average win over absolute average loss. |
| 30 | Trades | `Expectancy` | Expected PnL per trade. |
| 31 | Trades | `Best Trade` | Best single-trade PnL. |
| 32 | Trades | `Worst Trade` | Worst single-trade PnL. |
| 33 | Trades | `Average Holding Days` | Average trade duration. |
| 34 | Trades | `Total PnL Pips` | Total pips earned. |
| 35 | Trades | `Average PnL Pips` | Average pips per trade. |
| 36 | Trades | `Long Trades` | Count of long trades. |
| 37 | Trades | `Short Trades` | Count of short trades. |
| 38 | Trades | `Long Win Rate` | Win rate for long trades. |
| 39 | Trades | `Short Win Rate` | Win rate for short trades. |
| 40 | Risk | `Cumulative PnL` | Running cumulative PnL through selected date. |
| 41 | Risk | `Running Max PnL` | Running peak cumulative PnL. |
| 42 | Risk | `Current Drawdown` | Current drawdown amount. |
| 43 | Risk | `Current Drawdown Pct` | Current drawdown percentage. |
| 44 | Risk | `Maximum Drawdown` | Worst historical drawdown. |
| 45 | Risk | `Maximum Drawdown Pct` | Worst historical drawdown percentage. |
| 46 | Risk | `Daily Return` | Daily PnL over starting capital. |
| 47 | Risk | `Annualised Return` | Annualized arithmetic daily return. |
| 48 | Risk | `Annualised Volatility` | Annualized daily-return volatility. |
| 49 | Risk | `Sharpe Ratio` | Annualized return divided by volatility. |
| 50 | Risk | `Downside Volatility` | Annualized volatility of negative returns. |
| 51 | Risk | `Sortino Ratio` | Annualized return divided by downside volatility. |
| 52 | Risk | `Calmar Ratio` | Annualized return divided by max drawdown. |
| 53 | Risk | `Recovery Factor` | Net PnL divided by max drawdown. |
| 54 | Risk | `Kelly Criterion` | Kelly fraction from win rate and payoff. |
| 55 | Risk | `Half Kelly` | Conservative half-Kelly fraction. |
| 56 | Risk | `Portfolio Exposure` | Total notional exposure. |
| 57 | Risk | `Average Risk Reward` | Average take-profit distance over stop distance. |
| 58 | Risk | `Risk Score` | Composite dashboard risk score. |
| 59 | Pair | `PnL by Pair` | PnL under the selected currency pair. |
| 60 | Pair | `Win Rate by Pair` | Win rate under the selected currency pair. |
| 61 | Pair | `Average Confidence by Pair` | Average signal confidence for selected pair. |
| 62 | Pair | `Signals by Pair` | Signal count for selected pair. |
| 63 | Pair | `Pair Volatility 20D` | 20-period market-data return volatility. |
| 64 | Pair | `Pair Range 20D` | 20-period high-low range. |
| 65 | Pair | `Best Pair PnL` | Best pair PnL in current filter context. |
| 66 | Pair | `Worst Pair PnL` | Worst pair PnL in current filter context. |
| 67 | Strategy | `Strategy PnL` | PnL by selected strategy. |
| 68 | Strategy | `Strategy Win Rate` | Win rate by selected strategy. |
| 69 | Strategy | `Strategy Profit Factor` | Profit factor by selected strategy. |
| 70 | Strategy | `Strategy Rank` | Strategy ranking by Sharpe ratio. |
| 71 | Session | `Session PnL` | PnL by selected trading session. |
| 72 | Session | `Session Win Rate` | Win rate by selected trading session. |
| 73 | Session | `Session Signal Count` | Signal count by selected trading session. |
| 74 | Session | `Overlap Premium` | Average PnL premium during London-NY overlap. |
| 75 | Monte Carlo | `MC Scenario Count` | Total Monte Carlo scenarios. |
| 76 | Monte Carlo | `MC Mean PnL` | Average scenario PnL. |
| 77 | Monte Carlo | `MC Median PnL` | Median scenario PnL. |
| 78 | Monte Carlo | `MC Best Case` | Best scenario PnL. |
| 79 | Monte Carlo | `MC Worst Case` | Worst scenario PnL. |
| 80 | Monte Carlo | `MC VaR 95` | Fifth percentile scenario PnL. |
| 81 | Monte Carlo | `MC VaR 99` | First percentile scenario PnL. |
| 82 | Monte Carlo | `MC CVaR 95` | Average loss beyond 95 percent VaR. |
| 83 | Monte Carlo | `MC CVaR 99` | Average loss beyond 99 percent VaR. |
| 84 | Monte Carlo | `MC Loss Probability` | Share of scenarios with negative PnL. |
| 85 | Technical | `Latest Close` | Latest close price. |
| 86 | Technical | `SMA 20` | 20-period simple moving average. |
| 87 | Technical | `SMA 50` | 50-period simple moving average. |
| 88 | Technical | `EMA 20 Approx` | Weighted EMA approximation for dashboards. |
| 89 | Technical | `RSI 14 Latest` | Latest RSI value. |
| 90 | Technical | `MACD Histogram Latest` | Latest MACD histogram. |
| 91 | Technical | `ATR 14 Latest` | Latest ATR value. |
| 92 | Technical | `ADX 14 Latest` | Latest ADX value. |
| 93 | Technical | `Bollinger Percent B Latest` | Latest Bollinger percent B. |
| 94 | Technical | `VWAP Latest` | Latest VWAP. |
| 95 | Technical | `Technical Trend State` | Text state based on SMA trend. |
| 96 | ML | `ML Accuracy` | Latest model accuracy. |
| 97 | ML | `ML Precision` | Latest model precision. |
| 98 | ML | `ML Recall` | Latest model recall. |
| 99 | ML | `ML F1 Score` | Latest model F1 score. |
| 100 | ML | `ML ROC AUC` | Latest model ROC AUC. |
| 101 | ML | `Average ML Probability` | Average probability of up move. |
| 102 | RL | `RL Episodes` | Total RL evaluation episodes. |
| 103 | RL | `RL Average Reward` | Average RL episode reward. |
| 104 | RL | `RL Win Rate` | RL positive-episode rate. |
| 105 | RL | `RL Average Drawdown` | Average RL max drawdown. |
| 106 | Rolling | `Rolling Return 5` | 5-period rolling return. |
| 107 | Rolling | `Rolling Volatility 5` | 5-period annualized volatility. |
| 108 | Rolling | `Rolling Sharpe 5` | 5-period Sharpe ratio. |
| 109 | Rolling | `Rolling Drawdown 5` | 5-period price drawdown. |
| 110 | Rolling | `Rolling Signal Accuracy 5` | 5-signal directional accuracy. |
| 111 | Rolling | `Rolling Return 10` | 10-period rolling return. |
| 112 | Rolling | `Rolling Volatility 10` | 10-period annualized volatility. |
| 113 | Rolling | `Rolling Sharpe 10` | 10-period Sharpe ratio. |
| 114 | Rolling | `Rolling Drawdown 10` | 10-period price drawdown. |
| 115 | Rolling | `Rolling Signal Accuracy 10` | 10-signal directional accuracy. |
| 116 | Rolling | `Rolling Return 20` | 20-period rolling return. |
| 117 | Rolling | `Rolling Volatility 20` | 20-period annualized volatility. |
| 118 | Rolling | `Rolling Sharpe 20` | 20-period Sharpe ratio. |
| 119 | Rolling | `Rolling Drawdown 20` | 20-period price drawdown. |
| 120 | Rolling | `Rolling Signal Accuracy 20` | 20-signal directional accuracy. |
| 121 | Rolling | `Rolling Return 30` | 30-period rolling return. |
| 122 | Rolling | `Rolling Volatility 30` | 30-period annualized volatility. |
| 123 | Rolling | `Rolling Sharpe 30` | 30-period Sharpe ratio. |
| 124 | Rolling | `Rolling Drawdown 30` | 30-period price drawdown. |
| 125 | Rolling | `Rolling Signal Accuracy 30` | 30-signal directional accuracy. |
| 126 | Rolling | `Rolling Return 60` | 60-period rolling return. |
| 127 | Rolling | `Rolling Volatility 60` | 60-period annualized volatility. |
| 128 | Rolling | `Rolling Sharpe 60` | 60-period Sharpe ratio. |
| 129 | Rolling | `Rolling Drawdown 60` | 60-period price drawdown. |
| 130 | Rolling | `Rolling Signal Accuracy 60` | 60-signal directional accuracy. |
| 131 | Rolling | `Rolling Return 90` | 90-period rolling return. |
| 132 | Rolling | `Rolling Volatility 90` | 90-period annualized volatility. |
| 133 | Rolling | `Rolling Sharpe 90` | 90-period Sharpe ratio. |
| 134 | Rolling | `Rolling Drawdown 90` | 90-period price drawdown. |
| 135 | Rolling | `Rolling Signal Accuracy 90` | 90-signal directional accuracy. |
| 136 | Rolling | `Rolling Return 120` | 120-period rolling return. |
| 137 | Rolling | `Rolling Volatility 120` | 120-period annualized volatility. |
| 138 | Rolling | `Rolling Sharpe 120` | 120-period Sharpe ratio. |
| 139 | Rolling | `Rolling Drawdown 120` | 120-period price drawdown. |
| 140 | Rolling | `Rolling Signal Accuracy 120` | 120-signal directional accuracy. |
| 141 | Rolling | `Rolling Return 180` | 180-period rolling return. |
| 142 | Rolling | `Rolling Volatility 180` | 180-period annualized volatility. |
| 143 | Rolling | `Rolling Sharpe 180` | 180-period Sharpe ratio. |
| 144 | Rolling | `Rolling Drawdown 180` | 180-period price drawdown. |
| 145 | Rolling | `Rolling Signal Accuracy 180` | 180-signal directional accuracy. |
| 146 | Rolling | `Rolling Return 252` | 252-period rolling return. |
| 147 | Rolling | `Rolling Volatility 252` | 252-period annualized volatility. |
| 148 | Rolling | `Rolling Sharpe 252` | 252-period Sharpe ratio. |
| 149 | Rolling | `Rolling Drawdown 252` | 252-period price drawdown. |
| 150 | Rolling | `Rolling Signal Accuracy 252` | 252-signal directional accuracy. |
| 151 | Confidence | `Confidence 50+ Signals` | Signals with confidence at least 50. |
| 152 | Confidence | `Confidence 50+ Hit Rate` | Directional hit rate for confidence at least 50. |
| 153 | Confidence | `Confidence 60+ Signals` | Signals with confidence at least 60. |
| 154 | Confidence | `Confidence 60+ Hit Rate` | Directional hit rate for confidence at least 60. |
| 155 | Confidence | `Confidence 70+ Signals` | Signals with confidence at least 70. |
| 156 | Confidence | `Confidence 70+ Hit Rate` | Directional hit rate for confidence at least 70. |
| 157 | Confidence | `Confidence 80+ Signals` | Signals with confidence at least 80. |
| 158 | Confidence | `Confidence 80+ Hit Rate` | Directional hit rate for confidence at least 80. |
| 159 | Confidence | `Confidence 90+ Signals` | Signals with confidence at least 90. |
| 160 | Confidence | `Confidence 90+ Hit Rate` | Directional hit rate for confidence at least 90. |
