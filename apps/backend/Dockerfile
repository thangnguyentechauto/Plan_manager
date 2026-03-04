FROM python:3.12-slim AS base
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libpq-dev curl && rm -rf /var/lib/apt/lists/*

# ── Development stage ──────────────────────
FROM base AS development
COPY pyproject.toml .
RUN pip install -e ".[dev]"
COPY . .
EXPOSE 3001
CMD ["uvicorn", "app.main:socket_app", "--host", "0.0.0.0", "--port", "3001", "--reload"]

# ── Builder stage ──────────────────────────
FROM base AS builder
COPY pyproject.toml .
RUN pip install --prefix=/install .
COPY . .

# ── Production stage ───────────────────────
FROM python:3.12-slim AS production
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends libpq5 curl && rm -rf /var/lib/apt/lists/*
COPY --from=builder /install /usr/local
COPY . .

HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD curl -f http://localhost:3001/api/health || exit 1

EXPOSE 3001
CMD ["uvicorn", "app.main:socket_app", "--host", "0.0.0.0", "--port", "3001", "--workers", "4"]
