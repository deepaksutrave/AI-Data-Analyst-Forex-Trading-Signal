"""FastAPI entry point for ForexGPT."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from pydantic import BaseModel

from forexgpt.backtest import run_backtest
from forexgpt.config import RAW_DATA_DIR
from forexgpt.data import load_price_data
from forexgpt.features import engineer_features
from forexgpt.ml import attach_ml_probabilities, train_logistic_baseline
from forexgpt.signals import generate_signals, latest_signal

try:  # pragma: no cover - optional runtime dependency
    from fastapi import FastAPI, HTTPException
except Exception:  # pragma: no cover - optional runtime dependency
    FastAPI = None
    HTTPException = RuntimeError


class SignalRequest(BaseModel):
    """Request body for file-backed prediction endpoints."""

    price_path: str | None = None


def _build_signal_pipeline(price_path: str | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    path = Path(price_path) if price_path else RAW_DATA_DIR / "forex_price_data.csv"
    prices = load_price_data(path)
    features = engineer_features(prices)
    try:
        model, _, _ = train_logistic_baseline(features)
        features = attach_ml_probabilities(features, model)
    except ValueError:
        features["ML_ProbUp"] = 0.5
        features["ML_Score"] = 0.0
    return prices, generate_signals(features)


def create_app():
    """Create the FastAPI app."""

    if FastAPI is None:
        raise RuntimeError("FastAPI is not installed. Run `pip install -r requirements.txt` first.")

    app = FastAPI(
        title="ForexGPT AI Trading Agent",
        version="0.1.0",
        description="AI-assisted FX signal generation, risk, and backtesting API.",
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "forexgpt"}

    @app.post("/signal")
    def signal(request: SignalRequest) -> dict[str, object]:
        try:
            _, signals = _build_signal_pipeline(request.price_path)
            return latest_signal(signals)
        except Exception as exc:  # pragma: no cover - API boundary
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/predict")
    def predict(request: SignalRequest) -> list[dict[str, object]]:
        try:
            _, signals = _build_signal_pipeline(request.price_path)
            return signals.tail(25).to_dict(orient="records")
        except Exception as exc:  # pragma: no cover - API boundary
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/backtest")
    def backtest(request: SignalRequest) -> dict[str, object]:
        try:
            prices, signals = _build_signal_pipeline(request.price_path)
            _, metrics = run_backtest(prices, signals)
            return metrics
        except Exception as exc:  # pragma: no cover - API boundary
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/metrics")
    def metrics() -> dict[str, str]:
        return {
            "message": "Run /backtest for performance metrics or inspect data/processed/metrics.json."
        }

    @app.get("/model")
    def model() -> dict[str, str]:
        return {"baseline": "numpy logistic classifier", "optional": "scikit-learn, xgboost, shap"}

    @app.get("/dashboard")
    def dashboard() -> dict[str, str]:
        return {"streamlit": "streamlit run streamlit_app/app.py"}

    return app


app = create_app() if FastAPI is not None else None

