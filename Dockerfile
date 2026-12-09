# Unified ADK Web UI container for Cloud Run (private IAM, scale-to-zero, OTel)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt "google-adk[otel]==2.16.0"

COPY labs ./labs
COPY app ./app

RUN useradd --create-home --shell /usr/sbin/nologin appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8080

CMD ["sh", "-c", "exec adk web --host 0.0.0.0 --port ${PORT} --no-reload --no_use_local_storage --otel_to_cloud --max_llm_calls 25 app/agents"]
