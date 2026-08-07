# Architecture

```mermaid
flowchart LR
    A["Raw CSV data"] --> B["Data validation"]
    B --> C["Technical indicators"]
    C --> D["Feature engineering"]
    D --> E["ML baseline"]
    D --> F["Technical signal engine"]
    E --> G["Ensemble signal engine"]
    F --> G
    G --> H["Risk management"]
    G --> I["Backtesting"]
    H --> J["Processed CSV and JSON outputs"]
    I --> J
    J --> K["Streamlit dashboard"]
    J --> L["FastAPI service"]
    J --> M["Power BI model"]
    J --> N["SQL warehouse"]
```

## Module map

- `forexgpt.data`: ingestion, dtype normalization, data quality.
- `forexgpt.indicators`: technical indicators implemented from scratch.
- `forexgpt.features`: 100+ feature engineering pipeline.
- `forexgpt.ml`: dependency-light logistic baseline.
- `forexgpt.signals`: technical and ML ensemble signal scoring.
- `forexgpt.risk`: performance, drawdown, VaR, CVaR, Kelly, position sizing.
- `forexgpt.backtest`: next-bar signal backtesting with spread costs.
- `forexgpt.rl_env`: custom FX reinforcement-learning environment.
- `forexgpt.api`: FastAPI delivery layer.
- `forexgpt.cli`: reproducible batch pipeline.

## Production upgrade path

```mermaid
flowchart TB
    A["Current MVP"] --> B["Add multi-pair candle history"]
    B --> C["Walk-forward model registry"]
    C --> D["RL training jobs"]
    D --> E["MLflow tracking"]
    E --> F["Containerized API"]
    F --> G["Azure deployment"]
    G --> H["Power BI refresh pipeline"]
```

