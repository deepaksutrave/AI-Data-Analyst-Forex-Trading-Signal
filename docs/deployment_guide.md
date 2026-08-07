# Deployment Guide

## Local development

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install --upgrade pip
pip install -e ".[app,ml,rl,dev]"
python -m forexgpt.cli
```

## FastAPI

```powershell
uvicorn forexgpt.api:app --reload --port 8000
```

Endpoints:

- `GET /health`
- `POST /signal`
- `POST /predict`
- `POST /backtest`
- `GET /metrics`
- `GET /model`
- `GET /dashboard`

## Streamlit

```powershell
streamlit run streamlit_app/app.py
```

## Docker

Build:

```powershell
docker build -t forexgpt-ai-trading-agent .
```

Run API:

```powershell
docker run --rm -p 8000:8000 forexgpt-ai-trading-agent
```

Run Streamlit:

```powershell
docker run --rm -p 8501:8501 forexgpt-ai-trading-agent streamlit run streamlit_app/app.py --server.address 0.0.0.0
```

## Azure deployment outline

1. Push the repository to GitHub.
2. Build and push a Docker image to Azure Container Registry.
3. Deploy FastAPI to Azure Container Apps.
4. Store secrets in Azure Key Vault.
5. Schedule model retraining with Azure ML or GitHub Actions.
6. Refresh Power BI datasets from Azure SQL or blob-hosted CSVs.
7. Monitor API health, latency, and signal distribution drift.

