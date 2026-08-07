FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt pyproject.toml README.md /app/
COPY src /app/src
COPY streamlit_app /app/streamlit_app
COPY data /app/data

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir -e .

EXPOSE 8000 8501

CMD ["uvicorn", "forexgpt.api:app", "--host", "0.0.0.0", "--port", "8000"]

