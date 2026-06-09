"""Integration fixtures: gate tests on the Docker Compose stores being reachable.

Without the services up (`infra/compose`), `pytest -m integration` skips instead
of failing — so the suite is safe to run locally without Docker and still runs in
CI's integration job where the stores are started.
"""

from __future__ import annotations

import socket

import pytest

_TARGETS = {
    "postgres": ("127.0.0.1", 5432),
    "redis": ("127.0.0.1", 6379),
    "qdrant": ("127.0.0.1", 6333),
    "neo4j": ("127.0.0.1", 7687),
}


def _reachable(host: str, port: int, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


@pytest.fixture(scope="session")
def services_up() -> bool:
    """Skip the test unless all four memory stores accept TCP connections."""

    down = [name for name, (host, port) in _TARGETS.items() if not _reachable(host, port)]
    if down:
        pytest.skip(f"integration services not reachable: {', '.join(sorted(down))}")
    return True
