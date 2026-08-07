# Model Card

## Model

Name: `numpy_logistic_baseline`

Purpose: Predict whether the next EUR/USD hourly close return is positive.

## Inputs

The model uses 225 engineered numeric features from OHLCV, spread, technical indicators, rolling statistics, lags, session flags, and interaction terms.

## Output

The model returns `ML_ProbUp`, the probability that the next candle return is positive. The signal engine converts this into `ML_Score = (ML_ProbUp - 0.5) * 2`.

## Training method

- Chronological split: first 72 percent for train, last 28 percent for test.
- Optimization: gradient descent logistic regression.
- Regularization: L2 penalty.
- Scaling: train-set mean and standard deviation.
- Missing values: train-set medians.

## Metrics

| Metric | Value |
|---|---:|
| Feature count | 225 |
| Train rows | 287 |
| Test rows | 112 |
| Train accuracy | 74.22% |
| Test accuracy | 52.68% |
| Test precision | 51.40% |
| Test recall | 98.21% |
| Test F1 | 67.48% |

## Limitations

- Only 500 hourly EUR/USD rows are available for raw candle modeling.
- No cross-pair raw candle features can be trained from the supplied price file.
- The baseline is intentionally lightweight so the project runs without scikit-learn.
- Results are research-grade and not production trading advice.

## Recommended next models

- Random Forest with TimeSeriesSplit.
- XGBoost with early stopping.
- Calibrated logistic regression.
- LSTM or GRU sequence model after adding more history.
- PPO and DQN policies using `forexgpt.rl_env`.

