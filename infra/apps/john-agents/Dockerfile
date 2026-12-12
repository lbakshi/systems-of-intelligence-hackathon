# John's read-only agents (crisis monitor and R&D agent). Build context is the repo root.
# The image holds the Python environment and the start script; the agents run from a fresh clone of the repo,
# because they read the game plan and ledger and write memos and ledger rows back.
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
COPY scripts/john-agents.sh scripts/john-agents.sh
RUN useradd -u 1000 -m app && mkdir -p /work && chown -R app /app /work
USER app
ENV PYTHONUNBUFFERED=1
CMD ["/bin/bash", "/app/scripts/john-agents.sh"]
