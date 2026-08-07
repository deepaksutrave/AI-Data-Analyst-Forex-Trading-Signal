"""Streamlit dashboard for ForexGPT."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from forexgpt.cli import run_pipeline  # noqa: E402


RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


@st.cache_data(ttl="10m")
def ensure_outputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    """Load processed artifacts, generating them when necessary."""

    metrics_path = PROCESSED_DIR / "metrics.json"
    signals_path = PROCESSED_DIR / "signals.csv"
    equity_path = PROCESSED_DIR / "backtest_equity_curve.csv"
    quality_path = PROCESSED_DIR / "data_quality_report.csv"
    if not all(path.exists() for path in [metrics_path, signals_path, equity_path, quality_path]):
        run_pipeline(RAW_DIR, PROCESSED_DIR)
    signals = pd.read_csv(signals_path, parse_dates=["DateTime"])
    equity = pd.read_csv(equity_path, parse_dates=["DateTime"])
    quality = pd.read_csv(quality_path)
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    return signals, equity, quality, metrics


st.set_page_config(
    page_title="ForexGPT AI Trading Agent",
    page_icon=":material/currency_exchange:",
    layout="wide",
)

st.title("ForexGPT AI Trading Agent")
st.caption("Signal monitoring, backtesting, risk, and model diagnostics for FX research.")

signals_df, equity_df, quality_df, metrics = ensure_outputs()

with st.sidebar:
    st.header("Controls")
    pairs = sorted(signals_df["PairName"].dropna().unique())
    selected_pair = st.selectbox("Currency pair", pairs)
    view = st.segmented_control(
        "View",
        ["Signals", "Backtest", "Risk", "Data quality"],
        default="Signals",
    )
    min_confidence = st.slider("Minimum confidence", min_value=0, max_value=100, value=55)
    show_rows = st.slider("Rows", min_value=10, max_value=100, value=25, step=5)

filtered_signals = signals_df[
    (signals_df["PairName"] == selected_pair) & (signals_df["Confidence"] >= min_confidence)
].copy()
filtered_equity = equity_df[equity_df["PairName"] == selected_pair].copy()

latest = metrics.get("latest_signal", {})
bt = metrics.get("backtest_metrics", {})
trade_log = metrics.get("trade_log_metrics", {})
mc = metrics.get("monte_carlo_metrics", {})
model = metrics.get("model_metrics", {})

with st.container(horizontal=True):
    st.metric(
        "Latest signal",
        latest.get("SignalType", "n/a"),
        f"{float(latest.get('Confidence', 0)):.1f}% confidence",
        border=True,
    )
    st.metric(
        "Final equity",
        f"${float(bt.get('final_equity', 0)):,.0f}",
        f"{float(bt.get('total_return', 0)):.2%}",
        border=True,
    )
    st.metric(
        "Sharpe ratio",
        f"{float(bt.get('sharpe_ratio', 0)):.2f}",
        f"Max DD {float(bt.get('max_drawdown_pct', 0)):.2%}",
        border=True,
    )
    st.metric(
        "Trade-log win rate",
        f"{float(trade_log.get('win_rate', 0)):.1%}",
        f"PnL ${float(trade_log.get('total_pnl', 0)):,.0f}",
        border=True,
    )

if view == "Signals":
    chart_df = signals_df[signals_df["PairName"] == selected_pair][
        ["DateTime", "Close", "Confidence", "EnsembleScore"]
    ]
    with st.container(border=True):
        st.subheader("Price and confidence")
        st.line_chart(chart_df, x="DateTime", y=["Close", "Confidence"])
    with st.container(border=True):
        st.subheader("Recent signals")
        st.dataframe(
            filtered_signals.tail(show_rows),
            hide_index=True,
            column_config={
                "Confidence": st.column_config.ProgressColumn(
                    "Confidence",
                    min_value=0,
                    max_value=100,
                    format="%.1f%%",
                ),
                "Close": st.column_config.NumberColumn(format="%.5f"),
                "StopLoss": st.column_config.NumberColumn(format="%.5f"),
                "TakeProfit": st.column_config.NumberColumn(format="%.5f"),
                "SuggestedUnits": st.column_config.NumberColumn(format="#,##0"),
            },
        )

elif view == "Backtest":
    with st.container(border=True):
        st.subheader("Equity curve")
        st.line_chart(filtered_equity, x="DateTime", y=["Equity", "BenchmarkEquity"])
    with st.container(border=True):
        st.subheader("Drawdown")
        st.area_chart(filtered_equity, x="DateTime", y="DrawdownPct")

elif view == "Risk":
    risk_rows = pd.DataFrame(
        [
            {"Metric": "Monte Carlo VaR 95%", "Value": mc.get("var_95")},
            {"Metric": "Monte Carlo CVaR 95%", "Value": mc.get("cvar_95")},
            {"Metric": "Worst scenario", "Value": mc.get("worst_case")},
            {"Metric": "Loss probability", "Value": mc.get("loss_probability")},
            {"Metric": "Profit factor", "Value": trade_log.get("profit_factor")},
            {"Metric": "Kelly fraction", "Value": trade_log.get("kelly_fraction")},
        ]
    )
    with st.container(border=True):
        st.subheader("Risk metrics")
        st.dataframe(risk_rows, hide_index=True)
    with st.container(border=True):
        st.subheader("Model diagnostics")
        st.dataframe(pd.DataFrame([model]).T.reset_index().rename(columns={"index": "Metric", 0: "Value"}))

else:
    with st.container(border=True):
        st.subheader("Data quality")
        st.dataframe(quality_df, hide_index=True)
    st.info(
        "The supplied raw price data contains EUR/USD only. Multi-pair analytics are sourced from "
        "the trade log and Monte Carlo scenario files."
    )

