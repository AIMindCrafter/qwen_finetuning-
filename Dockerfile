# ─────────────────────────────────────────────────────────────────────────────
# Stage 1: backend — FastAPI inference service
# ─────────────────────────────────────────────────────────────────────────────
FROM python:3.11-slim AS backend

WORKDIR /workspace

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential curl && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ /workspace/app/

EXPOSE 8000
ENV PYTHONUNBUFFERED=1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]


# ─────────────────────────────────────────────────────────────────────────────
# Stage 2: frontend — Streamlit UI
# ─────────────────────────────────────────────────────────────────────────────
FROM python:3.11-slim AS frontend

WORKDIR /workspace

RUN pip install --no-cache-dir streamlit requests Pillow python-dotenv

COPY app/ /workspace/app/

EXPOSE 8501
ENV PYTHONUNBUFFERED=1
CMD ["streamlit", "run", "app/ui.py", "--server.port=8501", "--server.address=0.0.0.0"]
