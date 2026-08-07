"""Generate the Power BI DAX measure library.

The assignment asks for 120+ DAX measures. Keeping them generated from a
single catalog makes naming, descriptions, and categories consistent.
"""

from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POWERBI_DIR = ROOT / "powerbi"


def measure(name: str, category: str, description: str, expression: str) -> dict[str, str]:
    return {
        "name": name,
        "category": category,
        "description": description,
        "expression": expression.strip(),
    }


MEASURES: list[dict[str, str]] = [
    measure("Total Signals", "Signals", "Total generated signal rows.", "COUNTROWS(FactSignals)"),
    measure(
        "Buy Signals",
        "Signals",
        "Count of BUY signals.",
        'CALCULATE([Total Signals], FactSignals[SignalType] = "BUY")',
    ),
    measure(
        "Sell Signals",
        "Signals",
        "Count of SELL signals.",
        'CALCULATE([Total Signals], FactSignals[SignalType] = "SELL")',
    ),
    measure(
        "Hold Signals",
        "Signals",
        "Count of HOLD signals.",
        'CALCULATE([Total Signals], FactSignals[SignalType] = "HOLD")',
    ),
    measure(
        "Strong Buy Signals",
        "Signals",
        "Count of STRONG_BUY signals.",
        'CALCULATE([Total Signals], FactSignals[SignalType] = "STRONG_BUY")',
    ),
    measure(
        "Strong Sell Signals",
        "Signals",
        "Count of STRONG_SELL signals.",
        'CALCULATE([Total Signals], FactSignals[SignalType] = "STRONG_SELL")',
    ),
    measure("Average Confidence", "Signals", "Average signal confidence.", "AVERAGE(FactSignals[Confidence])"),
    measure(
        "High Confidence Signals",
        "Signals",
        "Signals at or above 70 percent confidence.",
        "CALCULATE([Total Signals], FactSignals[Confidence] >= 70)",
    ),
    measure(
        "High Confidence Rate",
        "Signals",
        "Share of signals at or above 70 percent confidence.",
        "DIVIDE([High Confidence Signals], [Total Signals], 0)",
    ),
    measure("Average Signal Score", "Signals", "Average ensemble score.", "AVERAGE(FactSignals[EnsembleScore])"),
    measure(
        "Signal Agreement Score",
        "Signals",
        "Average absolute ensemble score as a conviction proxy.",
        "AVERAGEX(FactSignals, ABS(FactSignals[EnsembleScore]))",
    ),
    measure(
        "Signal Accuracy",
        "Signals",
        "Share of non-hold signals matching next-bar direction.",
        """
VAR SignalRows = FILTER(FactSignals, FactSignals[Direction] <> 0)
RETURN DIVIDE(
    COUNTROWS(FILTER(SignalRows, SIGN(FactSignals[FutureReturn]) = FactSignals[Direction])),
    COUNTROWS(SignalRows),
    0
)
""",
    ),
    measure("Total Trades", "Trades", "Total trade count.", "COUNTROWS(FactTrades)"),
    measure("Closed Trades", "Trades", "Closed trade count.", 'CALCULATE([Total Trades], FactTrades[IsOpen] = FALSE())'),
    measure("Open Trades", "Trades", "Open trade count.", 'CALCULATE([Total Trades], FactTrades[IsOpen] = TRUE())'),
    measure("Total PnL", "Trades", "Total profit and loss.", "SUM(FactTrades[PnL])"),
    measure("Total Commission", "Trades", "Total commissions.", "SUM(FactTrades[Commission])"),
    measure("Net PnL", "Trades", "PnL after commission.", "[Total PnL] - [Total Commission]"),
    measure("Gross Profit", "Trades", "Sum of winning PnL.", "SUMX(FILTER(FactTrades, FactTrades[PnL] > 0), FactTrades[PnL])"),
    measure("Gross Loss", "Trades", "Absolute sum of losing PnL.", "ABS(SUMX(FILTER(FactTrades, FactTrades[PnL] < 0), FactTrades[PnL]))"),
    measure("Winning Trades", "Trades", "Count of positive-PnL trades.", "COUNTROWS(FILTER(FactTrades, FactTrades[PnL] > 0))"),
    measure("Losing Trades", "Trades", "Count of negative-PnL trades.", "COUNTROWS(FILTER(FactTrades, FactTrades[PnL] < 0))"),
    measure("Win Rate", "Trades", "Winning trades divided by all trades.", "DIVIDE([Winning Trades], [Total Trades], 0)"),
    measure("Loss Rate", "Trades", "Losing trades divided by all trades.", "DIVIDE([Losing Trades], [Total Trades], 0)"),
    measure("Average PnL", "Trades", "Average PnL per trade.", "AVERAGE(FactTrades[PnL])"),
    measure("Average Win", "Trades", "Average winning trade.", "AVERAGEX(FILTER(FactTrades, FactTrades[PnL] > 0), FactTrades[PnL])"),
    measure("Average Loss", "Trades", "Average losing trade.", "AVERAGEX(FILTER(FactTrades, FactTrades[PnL] < 0), FactTrades[PnL])"),
    measure("Profit Factor", "Trades", "Gross profit divided by gross loss.", "DIVIDE([Gross Profit], [Gross Loss], 0)"),
    measure("Payoff Ratio", "Trades", "Average win over absolute average loss.", "DIVIDE([Average Win], ABS([Average Loss]), 0)"),
    measure("Expectancy", "Trades", "Expected PnL per trade.", "([Win Rate] * [Average Win]) - ([Loss Rate] * ABS([Average Loss]))"),
    measure("Best Trade", "Trades", "Best single-trade PnL.", "MAX(FactTrades[PnL])"),
    measure("Worst Trade", "Trades", "Worst single-trade PnL.", "MIN(FactTrades[PnL])"),
    measure("Average Holding Days", "Trades", "Average trade duration.", "AVERAGE(FactTrades[HoldingDays])"),
    measure("Total PnL Pips", "Trades", "Total pips earned.", "SUM(FactTrades[PnL_Pips])"),
    measure("Average PnL Pips", "Trades", "Average pips per trade.", "AVERAGE(FactTrades[PnL_Pips])"),
    measure("Long Trades", "Trades", "Count of long trades.", 'CALCULATE([Total Trades], FactTrades[Direction] = "LONG")'),
    measure("Short Trades", "Trades", "Count of short trades.", 'CALCULATE([Total Trades], FactTrades[Direction] = "SHORT")'),
    measure("Long Win Rate", "Trades", "Win rate for long trades.", 'DIVIDE(CALCULATE([Winning Trades], FactTrades[Direction] = "LONG"), [Long Trades], 0)'),
    measure("Short Win Rate", "Trades", "Win rate for short trades.", 'DIVIDE(CALCULATE([Winning Trades], FactTrades[Direction] = "SHORT"), [Short Trades], 0)'),
    measure(
        "Cumulative PnL",
        "Risk",
        "Running cumulative PnL through selected date.",
        """
CALCULATE(
    [Total PnL],
    FILTER(ALL(DimDate[Date]), DimDate[Date] <= MAX(DimDate[Date]))
)
""",
    ),
    measure(
        "Running Max PnL",
        "Risk",
        "Running peak cumulative PnL.",
        """
MAXX(
    FILTER(ALL(DimDate[Date]), DimDate[Date] <= MAX(DimDate[Date])),
    [Cumulative PnL]
)
""",
    ),
    measure("Current Drawdown", "Risk", "Current drawdown amount.", "[Cumulative PnL] - [Running Max PnL]"),
    measure("Current Drawdown Pct", "Risk", "Current drawdown percentage.", "DIVIDE([Current Drawdown], [Running Max PnL], 0)"),
    measure("Maximum Drawdown", "Risk", "Worst historical drawdown.", "MINX(ALL(DimDate[Date]), [Current Drawdown])"),
    measure("Maximum Drawdown Pct", "Risk", "Worst historical drawdown percentage.", "MINX(ALL(DimDate[Date]), [Current Drawdown Pct])"),
    measure("Daily Return", "Risk", "Daily PnL over starting capital.", "DIVIDE([Total PnL], SELECTEDVALUE(DimParameter[StartingCapital], 100000), 0)"),
    measure("Annualised Return", "Risk", "Annualized arithmetic daily return.", "AVERAGEX(VALUES(DimDate[Date]), [Daily Return]) * 252"),
    measure("Annualised Volatility", "Risk", "Annualized daily-return volatility.", "STDEVX.P(VALUES(DimDate[Date]), [Daily Return]) * SQRT(252)"),
    measure("Sharpe Ratio", "Risk", "Annualized return divided by volatility.", "DIVIDE([Annualised Return], [Annualised Volatility], 0)"),
    measure("Downside Volatility", "Risk", "Annualized volatility of negative returns.", "STDEVX.P(FILTER(VALUES(DimDate[Date]), [Daily Return] < 0), [Daily Return]) * SQRT(252)"),
    measure("Sortino Ratio", "Risk", "Annualized return divided by downside volatility.", "DIVIDE([Annualised Return], [Downside Volatility], 0)"),
    measure("Calmar Ratio", "Risk", "Annualized return divided by max drawdown.", "DIVIDE([Annualised Return], ABS([Maximum Drawdown Pct]), 0)"),
    measure("Recovery Factor", "Risk", "Net PnL divided by max drawdown.", "DIVIDE([Net PnL], ABS([Maximum Drawdown]), 0)"),
    measure("Kelly Criterion", "Risk", "Kelly fraction from win rate and payoff.", "[Win Rate] - DIVIDE([Loss Rate], [Payoff Ratio], 0)"),
    measure("Half Kelly", "Risk", "Conservative half-Kelly fraction.", "[Kelly Criterion] * 0.5"),
    measure("Portfolio Exposure", "Risk", "Total notional exposure.", "SUMX(FactTrades, FactTrades[PositionSize] * FactTrades[EntryPrice])"),
    measure("Average Risk Reward", "Risk", "Average take-profit distance over stop distance.", "AVERAGE(FactSignals[RiskReward])"),
    measure("Risk Score", "Risk", "Composite dashboard risk score.", "100 * (0.4 * ABS([Maximum Drawdown Pct]) + 0.3 * [Loss Rate] + 0.3 * DIVIDE(ABS([MC VaR 95]), SELECTEDVALUE(DimParameter[StartingCapital], 100000), 0))"),
    measure("PnL by Pair", "Pair", "PnL under the selected currency pair.", "CALCULATE([Total PnL], ALLEXCEPT(DimCurrencyPair, DimCurrencyPair[PairName]))"),
    measure("Win Rate by Pair", "Pair", "Win rate under the selected currency pair.", "CALCULATE([Win Rate], ALLEXCEPT(DimCurrencyPair, DimCurrencyPair[PairName]))"),
    measure("Average Confidence by Pair", "Pair", "Average signal confidence for selected pair.", "CALCULATE([Average Confidence], ALLEXCEPT(DimCurrencyPair, DimCurrencyPair[PairName]))"),
    measure("Signals by Pair", "Pair", "Signal count for selected pair.", "CALCULATE([Total Signals], ALLEXCEPT(DimCurrencyPair, DimCurrencyPair[PairName]))"),
    measure("Pair Volatility 20D", "Pair", "20-period market-data return volatility.", "STDEVX.P(TOPN(20, FactMarketData, FactMarketData[DateTimeKey], DESC), FactMarketData[Return1]) * SQRT(252)"),
    measure("Pair Range 20D", "Pair", "20-period high-low range.", "MAXX(TOPN(20, FactMarketData, FactMarketData[DateTimeKey], DESC), FactMarketData[High]) - MINX(TOPN(20, FactMarketData, FactMarketData[DateTimeKey], DESC), FactMarketData[Low])"),
    measure("Best Pair PnL", "Pair", "Best pair PnL in current filter context.", "MAXX(VALUES(DimCurrencyPair[PairName]), [PnL by Pair])"),
    measure("Worst Pair PnL", "Pair", "Worst pair PnL in current filter context.", "MINX(VALUES(DimCurrencyPair[PairName]), [PnL by Pair])"),
    measure("Strategy PnL", "Strategy", "PnL by selected strategy.", "CALCULATE([Total PnL], ALLEXCEPT(DimStrategy, DimStrategy[StrategyName]))"),
    measure("Strategy Win Rate", "Strategy", "Win rate by selected strategy.", "CALCULATE([Win Rate], ALLEXCEPT(DimStrategy, DimStrategy[StrategyName]))"),
    measure("Strategy Profit Factor", "Strategy", "Profit factor by selected strategy.", "CALCULATE([Profit Factor], ALLEXCEPT(DimStrategy, DimStrategy[StrategyName]))"),
    measure("Strategy Rank", "Strategy", "Strategy ranking by Sharpe ratio.", "RANKX(ALL(DimStrategy[StrategyName]), [Sharpe Ratio], , DESC, Dense)"),
    measure("Session PnL", "Session", "PnL by selected trading session.", "CALCULATE([Total PnL], ALLEXCEPT(DimTime, DimTime[Session]))"),
    measure("Session Win Rate", "Session", "Win rate by selected trading session.", "CALCULATE([Win Rate], ALLEXCEPT(DimTime, DimTime[Session]))"),
    measure("Session Signal Count", "Session", "Signal count by selected trading session.", "CALCULATE([Total Signals], ALLEXCEPT(DimTime, DimTime[Session]))"),
    measure("Overlap Premium", "Session", "Average PnL premium during London-NY overlap.", 'CALCULATE([Average PnL], DimTime[IsOverlap] = TRUE()) - CALCULATE([Average PnL], DimTime[IsOverlap] = FALSE())'),
    measure("MC Scenario Count", "Monte Carlo", "Total Monte Carlo scenarios.", "COUNTROWS(FactMCScenarios)"),
    measure("MC Mean PnL", "Monte Carlo", "Average scenario PnL.", "AVERAGE(FactMCScenarios[PortfolioPnL])"),
    measure("MC Median PnL", "Monte Carlo", "Median scenario PnL.", "MEDIAN(FactMCScenarios[PortfolioPnL])"),
    measure("MC Best Case", "Monte Carlo", "Best scenario PnL.", "MAX(FactMCScenarios[PortfolioPnL])"),
    measure("MC Worst Case", "Monte Carlo", "Worst scenario PnL.", "MIN(FactMCScenarios[PortfolioPnL])"),
    measure("MC VaR 95", "Monte Carlo", "Fifth percentile scenario PnL.", "PERCENTILEX.INC(FactMCScenarios, FactMCScenarios[PortfolioPnL], 0.05)"),
    measure("MC VaR 99", "Monte Carlo", "First percentile scenario PnL.", "PERCENTILEX.INC(FactMCScenarios, FactMCScenarios[PortfolioPnL], 0.01)"),
    measure("MC CVaR 95", "Monte Carlo", "Average loss beyond 95 percent VaR.", "AVERAGEX(FILTER(FactMCScenarios, FactMCScenarios[PortfolioPnL] <= [MC VaR 95]), FactMCScenarios[PortfolioPnL])"),
    measure("MC CVaR 99", "Monte Carlo", "Average loss beyond 99 percent VaR.", "AVERAGEX(FILTER(FactMCScenarios, FactMCScenarios[PortfolioPnL] <= [MC VaR 99]), FactMCScenarios[PortfolioPnL])"),
    measure("MC Loss Probability", "Monte Carlo", "Share of scenarios with negative PnL.", "DIVIDE(COUNTROWS(FILTER(FactMCScenarios, FactMCScenarios[PortfolioPnL] < 0)), [MC Scenario Count], 0)"),
    measure("Latest Close", "Technical", "Latest close price.", "MAX(FactMarketData[Close])"),
    measure("SMA 20", "Technical", "20-period simple moving average.", "AVERAGEX(TOPN(20, FactMarketData, FactMarketData[DateTimeKey], DESC), FactMarketData[Close])"),
    measure("SMA 50", "Technical", "50-period simple moving average.", "AVERAGEX(TOPN(50, FactMarketData, FactMarketData[DateTimeKey], DESC), FactMarketData[Close])"),
    measure("EMA 20 Approx", "Technical", "Weighted EMA approximation for dashboards.", "AVERAGEX(TOPN(60, FactMarketData, FactMarketData[DateTimeKey], DESC), FactMarketData[EMA_20])"),
    measure("RSI 14 Latest", "Technical", "Latest RSI value.", "MAX(FactMarketData[RSI_14])"),
    measure("MACD Histogram Latest", "Technical", "Latest MACD histogram.", "MAX(FactMarketData[MACD_Hist])"),
    measure("ATR 14 Latest", "Technical", "Latest ATR value.", "MAX(FactMarketData[ATR_14])"),
    measure("ADX 14 Latest", "Technical", "Latest ADX value.", "MAX(FactMarketData[ADX_14])"),
    measure("Bollinger Percent B Latest", "Technical", "Latest Bollinger percent B.", "MAX(FactMarketData[BB_PctB])"),
    measure("VWAP Latest", "Technical", "Latest VWAP.", "MAX(FactMarketData[VWAP])"),
    measure("Technical Trend State", "Technical", "Text state based on SMA trend.", 'IF([Latest Close] > [SMA 50], "BULLISH", "BEARISH")'),
    measure("ML Accuracy", "ML", "Latest model accuracy.", "AVERAGE(FactModelResults[Accuracy])"),
    measure("ML Precision", "ML", "Latest model precision.", "AVERAGE(FactModelResults[Precision])"),
    measure("ML Recall", "ML", "Latest model recall.", "AVERAGE(FactModelResults[Recall])"),
    measure("ML F1 Score", "ML", "Latest model F1 score.", "AVERAGE(FactModelResults[F1])"),
    measure("ML ROC AUC", "ML", "Latest model ROC AUC.", "AVERAGE(FactModelResults[RocAuc])"),
    measure("Average ML Probability", "ML", "Average probability of up move.", "AVERAGE(FactSignals[ML_ProbUp])"),
    measure("RL Episodes", "RL", "Total RL evaluation episodes.", "COUNTROWS(FactRLEpisodes)"),
    measure("RL Average Reward", "RL", "Average RL episode reward.", "AVERAGE(FactRLEpisodes[EpisodeReward])"),
    measure("RL Win Rate", "RL", "RL positive-episode rate.", "DIVIDE(COUNTROWS(FILTER(FactRLEpisodes, FactRLEpisodes[EpisodePnL] > 0)), [RL Episodes], 0)"),
    measure("RL Average Drawdown", "RL", "Average RL max drawdown.", "AVERAGE(FactRLEpisodes[MaxDrawdown])"),
]


for window in [5, 10, 20, 30, 60, 90, 120, 180, 252]:
    MEASURES.extend(
        [
            measure(
                f"Rolling Return {window}",
                "Rolling",
                f"{window}-period rolling return.",
                f"""
VAR WindowData = TOPN({window}, FactMarketData, FactMarketData[DateTimeKey], DESC)
VAR FirstClose = MINX(WindowData, FactMarketData[Close])
VAR LastClose = MAXX(WindowData, FactMarketData[Close])
RETURN DIVIDE(LastClose - FirstClose, FirstClose, 0)
""",
            ),
            measure(
                f"Rolling Volatility {window}",
                "Rolling",
                f"{window}-period annualized volatility.",
                f"STDEVX.P(TOPN({window}, FactMarketData, FactMarketData[DateTimeKey], DESC), FactMarketData[Return1]) * SQRT(252)",
            ),
            measure(
                f"Rolling Sharpe {window}",
                "Rolling",
                f"{window}-period Sharpe ratio.",
                f"""
VAR WindowData = TOPN({window}, FactMarketData, FactMarketData[DateTimeKey], DESC)
VAR AvgRet = AVERAGEX(WindowData, FactMarketData[Return1])
VAR VolRet = STDEVX.P(WindowData, FactMarketData[Return1])
RETURN DIVIDE(AvgRet, VolRet, 0) * SQRT(252)
""",
            ),
            measure(
                f"Rolling Drawdown {window}",
                "Rolling",
                f"{window}-period price drawdown.",
                f"""
VAR WindowData = TOPN({window}, FactMarketData, FactMarketData[DateTimeKey], DESC)
VAR PeakClose = MAXX(WindowData, FactMarketData[Close])
VAR LastClose = MAXX(TOPN(1, WindowData, FactMarketData[DateTimeKey], DESC), FactMarketData[Close])
RETURN DIVIDE(LastClose - PeakClose, PeakClose, 0)
""",
            ),
            measure(
                f"Rolling Signal Accuracy {window}",
                "Rolling",
                f"{window}-signal directional accuracy.",
                f"""
VAR WindowSignals = TOPN({window}, FILTER(FactSignals, FactSignals[Direction] <> 0), FactSignals[DateTimeKey], DESC)
RETURN DIVIDE(
    COUNTROWS(FILTER(WindowSignals, SIGN(FactSignals[FutureReturn]) = FactSignals[Direction])),
    COUNTROWS(WindowSignals),
    0
)
""",
            ),
        ]
    )


for level, threshold in [("50", 50), ("60", 60), ("70", 70), ("80", 80), ("90", 90)]:
    MEASURES.extend(
        [
            measure(
                f"Confidence {level}+ Signals",
                "Confidence",
                f"Signals with confidence at least {level}.",
                f"CALCULATE([Total Signals], FactSignals[Confidence] >= {threshold})",
            ),
            measure(
                f"Confidence {level}+ Hit Rate",
                "Confidence",
                f"Directional hit rate for confidence at least {level}.",
                f"""
VAR RowsToScore = FILTER(FactSignals, FactSignals[Confidence] >= {threshold} && FactSignals[Direction] <> 0)
RETURN DIVIDE(
    COUNTROWS(FILTER(RowsToScore, SIGN(FactSignals[FutureReturn]) = FactSignals[Direction])),
    COUNTROWS(RowsToScore),
    0
)
""",
            ),
        ]
    )


def render_dax() -> str:
    lines = [
        "-- ForexGPT AI Trading Agent - Power BI DAX Measure Library",
        f"-- Measure count: {len(MEASURES)}",
        "-- Generated by tools/build_powerbi_assets.py",
        "",
    ]
    for item in MEASURES:
        lines.extend(
            [
                f"-- Category: {item['category']}",
                f"-- Description: {item['description']}",
                f"{item['name']} =",
                item["expression"],
                "",
            ]
        )
    return "\n".join(lines)


def render_markdown() -> str:
    lines = [
        "# ForexGPT Power BI DAX Library",
        "",
        f"This catalog contains {len(MEASURES)} measures grouped by dashboard domain.",
        "",
        "| # | Category | Measure | Description |",
        "|---:|---|---|---|",
    ]
    for idx, item in enumerate(MEASURES, start=1):
        lines.append(f"| {idx} | {item['category']} | `{item['name']}` | {item['description']} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    POWERBI_DIR.mkdir(parents=True, exist_ok=True)
    (POWERBI_DIR / "forexgpt_measures.dax").write_text(render_dax(), encoding="utf-8")
    (POWERBI_DIR / "dax_measure_catalog.md").write_text(render_markdown(), encoding="utf-8")
    print(f"Wrote {len(MEASURES)} DAX measures")


if __name__ == "__main__":
    main()

