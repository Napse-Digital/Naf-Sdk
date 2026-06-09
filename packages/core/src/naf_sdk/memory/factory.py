"""Environment-driven construction of NAF Memory stores.

Responsibility: keep core dependency-light by reading backend endpoints from
``os.environ`` (mirroring ``apps/api/config.py:Settings`` names) and building the
relational source-of-truth store with a deterministic in-memory fallback.

The vector/cache/graph adapters live in ``naf_connectors`` and are composed
there to avoid a ``naf_sdk`` -> ``naf_connectors`` import cycle. This module only
owns the Postgres/in-memory ``MemoryStore`` plus the shared ``MemorySettings``.
"""

from __future__ import annotations

import logging
import os
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from naf_sdk.contracts import (
    AgentScope,
    MemoryItem,
    MemoryItemKind,
    MemoryScope,
    TrustLevel,
)
from naf_sdk.memory.store import InMemoryMemoryStore, MemoryStore, PostgresMemoryStore

logger = logging.getLogger(__name__)

_TRUTHY = {"1", "true", "yes", "on"}

_SEED_SOURCES = (
    ".napse/context/product.md",
    ".napse/context/architecture.md",
    ".napse/memory/LEARNINGS.md",
    "docs/prompts/NAF_SDK_MASTER_PROMPT.md",
)


def _clean(value: str | None) -> str | None:
    cleaned = (value or "").strip()
    return cleaned or None


def _positive_int(value: str | None, *, default: int) -> int:
    cleaned = (value or "").strip()
    if not cleaned:
        return default
    try:
        parsed = int(cleaned)
    except ValueError:
        return default
    return parsed if parsed > 0 else default


@dataclass(frozen=True)
class MemorySettings:
    """Backend endpoints for NAF Memory, mirroring the NAF_* env used by the API."""

    database_url: str | None = None
    redis_url: str | None = None
    qdrant_url: str | None = None
    qdrant_collection: str = "naf_memory"
    neo4j_url: str | None = None
    enable_remote: bool = True
    embeddings_url: str | None = None
    embeddings_model: str = "text-embedding-3-small"
    embeddings_api_key: str | None = None
    embedding_dim: int = 256

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> MemorySettings:
        """Read NAF_* memory endpoints from the process environment (or a mapping)."""

        env = environ if environ is not None else os.environ
        enable_remote = env.get("NAF_MEMORY_ENABLE_REMOTE", "true").strip().casefold()
        return cls(
            database_url=_clean(env.get("NAF_DATABASE_URL")),
            redis_url=_clean(env.get("NAF_REDIS_URL")),
            qdrant_url=_clean(env.get("NAF_QDRANT_URL")),
            qdrant_collection=_clean(env.get("NAF_QDRANT_COLLECTION")) or "naf_memory",
            neo4j_url=_clean(env.get("NAF_NEO4J_URL")),
            enable_remote=enable_remote in _TRUTHY,
            embeddings_url=_clean(env.get("NAF_EMBEDDINGS_URL")),
            embeddings_model=_clean(env.get("NAF_EMBEDDINGS_MODEL")) or "text-embedding-3-small",
            embeddings_api_key=_clean(env.get("NAF_EMBEDDINGS_API_KEY")),
            embedding_dim=_positive_int(env.get("NAF_EMBEDDING_DIM"), default=256),
        )


def seed_memory_items(root: str | Path) -> tuple[MemoryItem, ...]:
    """Seed memory items from durable repo context for local/fallback retrieval."""

    root_path = Path(root).resolve()
    items: list[MemoryItem] = []
    for index, relative in enumerate(_SEED_SOURCES):
        path = root_path / relative
        if not path.exists():
            continue
        content = path.read_text(encoding="utf-8")
        items.append(
            MemoryItem(
                id=f"seed_{index}_{path.stem}",
                tenant_id="napse",
                repo_id="naf-sdk",
                scope=MemoryScope.SYSTEM,
                kind=MemoryItemKind.DOC,
                title=path.stem,
                content=content[:2000],
                summary=content[:500],
                source="local-cache",
                source_path=relative,
                metadata={"original_length": len(content)},
                agent_scope=AgentScope.SHARED,
                trust_level=TrustLevel.TRUSTED_INTERNAL,
            )
        )
    return tuple(items)


def build_memory_store(
    settings: MemorySettings | None = None,
    *,
    seed_items: Iterable[MemoryItem] = (),
    seed_root: str | Path | None = None,
    probe: bool = True,
) -> MemoryStore:
    """Build the source-of-truth ``MemoryStore`` with an in-memory fallback.

    With ``database_url`` configured and remote enabled, returns a
    ``PostgresMemoryStore``. When ``probe`` is set (default), connectivity is
    verified via ``ensure_schema`` and any failure falls back to the deterministic
    in-memory store. The in-memory fallback is seeded from ``seed_items`` and/or
    the durable repo context under ``seed_root``.
    """

    settings = settings or MemorySettings.from_env()
    if settings.enable_remote and settings.database_url:
        store = PostgresMemoryStore(settings.database_url)
        if not probe:
            return store
        try:
            store.ensure_schema()
        except Exception as exc:
            logger.warning(
                "Postgres memory store unavailable (%s); falling back to in-memory store",
                exc,
            )
        else:
            return store

    fallback_items: list[MemoryItem] = list(seed_items)
    if seed_root is not None:
        fallback_items.extend(seed_memory_items(seed_root))
    return InMemoryMemoryStore(fallback_items)
