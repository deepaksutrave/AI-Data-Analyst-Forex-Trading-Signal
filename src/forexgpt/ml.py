"""Lightweight ML baseline for directional FX classification.

The production roadmap supports scikit-learn, XGBoost, LightGBM, CatBoost,
LSTM, and transformers. This module intentionally keeps a no-extra-dependency
logistic baseline so the repository can be smoke-tested in minimal runtimes.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from forexgpt.features import model_matrix


@dataclass
class LogisticSignalModel:
    """Small serializable logistic classifier."""

    feature_columns: list[str]
    medians: dict[str, float]
    means: dict[str, float]
    stds: dict[str, float]
    weights: list[float]
    bias: float

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        """Predict probability that the next return is positive."""

        x = prepare_features_for_model(df, self)
        logits = x @ np.asarray(self.weights, dtype=float) + self.bias
        return 1 / (1 + np.exp(-np.clip(logits, -40, 40)))


def _sigmoid(values: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-np.clip(values, -40, 40)))


def _classification_metrics(y_true: np.ndarray, probabilities: np.ndarray) -> dict[str, float]:
    preds = (probabilities >= 0.5).astype(int)
    tp = float(((preds == 1) & (y_true == 1)).sum())
    tn = float(((preds == 0) & (y_true == 0)).sum())
    fp = float(((preds == 1) & (y_true == 0)).sum())
    fn = float(((preds == 0) & (y_true == 1)).sum())
    accuracy = (tp + tn) / max(tp + tn + fp + fn, 1.0)
    precision = tp / max(tp + fp, 1.0)
    recall = tp / max(tp + fn, 1.0)
    f1 = 2 * precision * recall / max(precision + recall, 1e-12)
    return {
        "accuracy": float(accuracy),
        "precision": float(precision),
        "recall": float(recall),
        "f1": float(f1),
        "true_positives": tp,
        "true_negatives": tn,
        "false_positives": fp,
        "false_negatives": fn,
    }


def train_logistic_baseline(
    feature_df: pd.DataFrame,
    target_col: str = "TargetUp",
    train_fraction: float = 0.72,
    learning_rate: float = 0.04,
    epochs: int = 900,
    l2: float = 0.01,
) -> tuple[LogisticSignalModel, dict[str, float], pd.DataFrame]:
    """Train a walk-forward logistic classifier from engineered features."""

    x_df, y_series, columns = model_matrix(feature_df, target_col=target_col)
    if len(x_df) < 40:
        raise ValueError("At least 40 complete feature rows are required to train the baseline model")

    split_index = max(20, min(int(len(x_df) * train_fraction), len(x_df) - 10))
    x_train = x_df.iloc[:split_index].copy()
    y_train = y_series.iloc[:split_index].to_numpy(dtype=float)
    x_test = x_df.iloc[split_index:].copy()
    y_test = y_series.iloc[split_index:].to_numpy(dtype=int)

    medians = x_train.median().fillna(0.0)
    x_train = x_train.fillna(medians)
    x_test = x_test.fillna(medians)
    means = x_train.mean()
    stds = x_train.std(ddof=0).replace(0, 1.0)
    x_train_np = ((x_train - means) / stds).to_numpy(dtype=float)
    x_test_np = ((x_test - means) / stds).to_numpy(dtype=float)

    weights = np.zeros(x_train_np.shape[1], dtype=float)
    bias = 0.0
    n = len(x_train_np)
    for _ in range(epochs):
        probabilities = _sigmoid(x_train_np @ weights + bias)
        error = probabilities - y_train
        gradient_w = (x_train_np.T @ error) / n + l2 * weights
        gradient_b = error.mean()
        weights -= learning_rate * gradient_w
        bias -= learning_rate * gradient_b

    train_prob = _sigmoid(x_train_np @ weights + bias)
    test_prob = _sigmoid(x_test_np @ weights + bias)
    train_metrics = _classification_metrics(y_train.astype(int), train_prob)
    test_metrics = _classification_metrics(y_test, test_prob)
    metrics = {
        **{f"train_{key}": value for key, value in train_metrics.items()},
        **{f"test_{key}": value for key, value in test_metrics.items()},
        "train_rows": float(len(x_train_np)),
        "test_rows": float(len(x_test_np)),
        "feature_count": float(len(columns)),
    }

    importance = pd.DataFrame(
        {
            "Feature": columns,
            "Coefficient": weights,
            "AbsCoefficient": np.abs(weights),
        }
    ).sort_values("AbsCoefficient", ascending=False)

    model = LogisticSignalModel(
        feature_columns=columns,
        medians=medians.to_dict(),
        means=means.to_dict(),
        stds=stds.to_dict(),
        weights=weights.tolist(),
        bias=float(bias),
    )
    return model, metrics, importance


def prepare_features_for_model(df: pd.DataFrame, model: LogisticSignalModel) -> np.ndarray:
    """Prepare arbitrary engineered rows for model prediction."""

    x = df.reindex(columns=model.feature_columns).copy()
    for col in model.feature_columns:
        x[col] = pd.to_numeric(x[col], errors="coerce").fillna(model.medians.get(col, 0.0))
        x[col] = (x[col] - model.means.get(col, 0.0)) / max(model.stds.get(col, 1.0), 1e-12)
    return x.to_numpy(dtype=float)


def attach_ml_probabilities(feature_df: pd.DataFrame, model: LogisticSignalModel) -> pd.DataFrame:
    """Attach ML probability and ML directional score to engineered features."""

    out = feature_df.copy()
    out["ML_ProbUp"] = model.predict_proba(out)
    out["ML_Score"] = (out["ML_ProbUp"] - 0.5) * 2
    return out

