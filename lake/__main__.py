"""Run the collector and the query API in one process: `uv run python -m lake`.

One process on purpose: DuckDB allows a single writer process per file, so the
collector thread and the API threads share one instance (deploy with exactly 1 replica).
"""
from __future__ import annotations

import logging
import os
import signal
import threading

from ground.config import _load_dotenv

_load_dotenv()

from . import settings  # noqa: E402  (after .env is loaded)
from .api import serve  # noqa: E402
from .collector import Collector  # noqa: E402
from .store import open_private, open_public  # noqa: E402


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    pub, priv = open_public(settings.PUBLIC_DB), open_private(settings.PRIVATE_DB)
    col = Collector(pub, priv)
    threading.Thread(target=col.run, name="collector", daemon=True).start()
    agent = None
    if os.environ.get("BANJOBERG_AGENT") == "1":
        from agents.banjoberg import Banjoberg
        agent = Banjoberg(pub, priv)
        threading.Thread(target=agent.run, name="banjoberg", daemon=True).start()
    srv = serve(pub, priv, col, agent=agent)

    def shutdown(*_):
        col.stop.set()
        if agent:
            agent.stop.set()
        threading.Thread(target=srv.shutdown, daemon=True).start()

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)
    logging.info("Banjo Data Lake on :%s  db=%s  public_url=%s", settings.PORT, settings.PUBLIC_DB, settings.PUBLIC_URL)
    srv.serve_forever()
    pub.checkpoint(); priv.checkpoint()


if __name__ == "__main__":
    main()
