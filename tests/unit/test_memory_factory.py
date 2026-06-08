"""Behavior tests for env-driven NAF Memory store construction."""

import pytest
from naf_sdk.memory.factory import MemorySettings, build_memory_store, seed_memory_items
from naf_sdk.memory.store import InMemoryMemoryStore, PostgresMemoryStore

pytestmark = pytest.mark.unit


def test_settings_from_env_reads_naf_prefixed_endpoints():
    settings = MemorySettings.from_env(
        {
            "NAF_DATABASE_URL": "postgresql://db",
            "NAF_REDIS_URL": "redis://cache",
            "NAF_QDRANT_URL": "http://qdrant",
            "NAF_QDRANT_COLLECTION": "mem",
            "NAF_NEO4J_URL": "bolt://graph",
        }
    )

    assert settings.database_url == "postgresql://db"
    assert settings.redis_url == "redis://cache"
    assert settings.qdrant_url == "http://qdrant"
    assert settings.qdrant_collection == "mem"
    assert settings.neo4j_url == "bolt://graph"
    assert settings.enable_remote is True


def test_settings_from_env_blank_values_become_none_and_remote_toggles_off():
    settings = MemorySettings.from_env(
        {"NAF_DATABASE_URL": "   ", "NAF_MEMORY_ENABLE_REMOTE": "false"}
    )

    assert settings.database_url is None
    assert settings.qdrant_collection == "naf_memory"
    assert settings.enable_remote is False


def test_build_memory_store_without_database_returns_in_memory():
    assert isinstance(build_memory_store(MemorySettings()), InMemoryMemoryStore)


def test_build_memory_store_with_dsn_and_no_probe_returns_postgres():
    store = build_memory_store(MemorySettings(database_url="postgresql://db"), probe=False)

    assert isinstance(store, PostgresMemoryStore)


def test_build_memory_store_returns_postgres_when_probe_succeeds(monkeypatch):
    monkeypatch.setattr(PostgresMemoryStore, "ensure_schema", lambda self: None)

    store = build_memory_store(MemorySettings(database_url="postgresql://db"), probe=True)

    assert isinstance(store, PostgresMemoryStore)


def test_build_memory_store_falls_back_when_probe_fails(monkeypatch):
    def _boom(self: PostgresMemoryStore) -> None:
        raise RuntimeError("unreachable")

    monkeypatch.setattr(PostgresMemoryStore, "ensure_schema", _boom)

    store = build_memory_store(MemorySettings(database_url="postgresql://db"), probe=True)

    assert isinstance(store, InMemoryMemoryStore)


def test_build_memory_store_skips_remote_when_disabled():
    settings = MemorySettings(database_url="postgresql://db", enable_remote=False)

    assert isinstance(build_memory_store(settings), InMemoryMemoryStore)


def test_seed_memory_items_reads_durable_repo_context(tmp_path):
    (tmp_path / ".napse/context").mkdir(parents=True)
    (tmp_path / ".napse/context/product.md").write_text("produto napse", encoding="utf-8")

    items = seed_memory_items(tmp_path)

    assert [item.source_path for item in items] == [".napse/context/product.md"]
    assert items[0].source == "local-cache"
