FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-cache
COPY ground/ ground/
COPY agents/ agents/
COPY ops/ ops/
COPY astro/ astro/
COPY data/catalog.json data/catalog.json
COPY scripts/ledger.py scripts/ledger.py
COPY AGENTS.md ./
COPY missions/ missions/
ENV PYTHONUNBUFFERED=1 AGENT_DATA_DIR=/data AGENT_MODE=paused BANJO_DB=/tmp/ground.db PATH=/app/.venv/bin:$PATH
EXPOSE 8080
CMD ["python", "-m", "agents.main"]
