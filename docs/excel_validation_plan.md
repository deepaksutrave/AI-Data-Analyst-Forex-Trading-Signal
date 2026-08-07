# Excel Validation Workbook Plan

The assignment asks for an Excel validation workbook with manual signal calculations for three pairs. The supplied raw candle file contains EUR/USD only, so AUD/USD and GBP/USD are sourced from the Hugging Face `keeprich/oanda-trading-data` hourly OANDA-derived dataset. The generated workbook uses real pair-specific rows and does not duplicate or rename EUR/USD data.

Recommended workbook tabs:

1. `Cover`: model purpose, source files, date range, and status checks.
2. `Raw_EURUSD`, `Raw_AUDUSD`, and `Raw_GBPUSD`: 100 real hourly rows per pair.
3. `Python_Reference`: Python-generated indicators and manual signals for all 300 rows.
4. `Signal_Validation`: manual SMA, EMA, RSI, MACD, ATR, Bollinger Band, and signal formulas with row-level checks.
5. `Risk_Check`: win rate, profit factor, Kelly, VaR, CVaR, Sharpe, and row-count checks.

Manual formulas:

- SMA 20: `=AVERAGE(CloseRangeLast20)`
- EMA 20: `=Alpha*Close+(1-Alpha)*PriorEMA`, where `Alpha=2/(20+1)`
- RSI 14: `=100-(100/(1+AverageGain/AverageLoss))`
- ATR 14: `=AVERAGE(TrueRangeLast14)`
- Bollinger upper: `=SMA20+2*STDEV.P(CloseRangeLast20)`
- Bollinger lower: `=SMA20-2*STDEV.P(CloseRangeLast20)`
- Profit factor: `=GrossProfit/ABS(GrossLoss)`
- Kelly: `=WinRate-(LossRate/PayoffRatio)`

Validation checks:

- Every Python manual signal equals the Excel manual signal for the same row across all 300 validation rows.
- Every indicator comparison is within the formula tolerance across all 300 rows.
- Python win rate equals Excel win rate within 0.1 percentage points.
- Python VaR/CVaR equals Excel percentile/tail average within rounding tolerance.
- No formula errors in visible calculation tabs.
