# ForexGPT AI Trading Agent

ForexGPT is a portfolio-ready FX signal research platform built around the provided assignment brief and CSV files. It includes a working Python pipeline, technical indicators implemented from scratch, 100+ engineered features, a lightweight ML baseline, ensemble signal generation, risk analytics, next-bar backtesting, FastAPI and Streamlit entry points, SQL schema, R prototype, and a 160-measure Power BI DAX library.

## What is included

- Python package in `src/forexgpt`
- Raw source data copied into `data/raw`
- Generated outputs in `data/processed`
- Streamlit dashboard in `streamlit_app/app.py`
- FastAPI service in `src/forexgpt/api.py`
- PostgreSQL star schema in `sql/schema.sql`
- Power BI model guide and DAX measures in `powerbi`
- Openable Power BI Project (`powerbi/ForexGPT.pbip`) with linked report and semantic model folders
- R prototype in `r/forexgpt_r_pipeline.R`
- Documentation in `docs`
- Unit/smoke tests in `tests`
- Dockerfile and GitHub Actions workflow

## Important data note

The supplied `forex_price_data.csv` contains one raw price series: EUR/USD hourly candles from 2023-01-01 00:00:00 to 2023-01-21 19:00:00. The supplied `trade_log.csv` and `mc_scenarios.csv` contain multi-pair trade and risk data. The project therefore generates live technical/ML signals for EUR/USD and uses the trade log plus Monte Carlo scenarios for multi-pair dashboard and risk analytics.

## Quick start

From the project root:

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[app,ml,rl,dev]"
python -m forexgpt.cli
```

Minimal run with only pandas/numpy already available:

```powershell
$env:PYTHONPATH="src"
python -m forexgpt.cli --raw-dir data/raw --output-dir data/processed
```

## Run the apps

FastAPI:

```powershell
uvicorn forexgpt.api:app --reload --port 8000
```

Streamlit:

```powershell
streamlit run streamlit_app/app.py
```

## Open the Power BI Project

Open `powerbi/ForexGPT.pbip` with Power BI Desktop. Enable the Power BI Project (`.pbip`) preview feature under `File > Options and settings > Options > Preview features` if required by your Desktop version. The project includes the semantic model, CSV-backed import partitions, 160 DAX measures, and five starter report pages. If the project is moved, update the `ProjectRoot` value in `powerbi/ForexGPT.SemanticModel/model.bim`.

## Latest generated results

The included pipeline generated these headline metrics from the supplied data:

- Latest EUR/USD signal: `HOLD` at 2023-01-21 19:00:00 with 43.67 percent confidence.
- Model baseline: 225 engineered features, train accuracy 74.22 percent, test accuracy 52.68 percent.
- Non-hold signal directional accuracy: 61.89 percent across 286 signal rows.
- Backtest final equity: $101,861.99 from $100,000, Sharpe 0.98, max drawdown -0.91 percent.
- Trade log: 150 trades, total PnL $1,915, win rate 56.0 percent, profit factor 1.03.
- Monte Carlo: 1,000 scenarios, VaR 95 -$165,865.70, CVaR 95 -$198,183.87.

## Main commands

Generate all processed data:

```powershell
python -m forexgpt.cli --raw-dir data/raw --output-dir data/processed
```

Run tests without pytest:

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests
```

Regenerate Power BI assets:

```powershell
python tools/build_powerbi_assets.py
```

## Project structure

```text
forexgpt_ai_trading_agent/
  data/
    raw/
    processed/
  docs/
  powerbi/
  r/
  sql/
  src/forexgpt/
  streamlit_app/
  tests/
  tools/
```

## Submission mapping

- Main report: `docs/final_report.md`
- Python codebase: `src/forexgpt`
- R codebase: `r/forexgpt_r_pipeline.R`
- Power BI dashboard assets: `powerbi/data_model.md`, `powerbi/forexgpt_measures.dax`
- Excel validation concept: `docs/excel_validation_plan.md`
- Presentation: `docs/presentation_outline.md`

The project does not create a PBIX file or recorded demo video because those require Power BI Desktop and screen recording outside this runtime. The data model, DAX measures, and dashboard guide are ready to import into Power BI.
