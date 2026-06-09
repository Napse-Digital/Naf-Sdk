"""MemoryStore interfaces and local/Postgres implementations for NAF Memory."""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol, cast

import psycopg
from psycopg import sql

from naf_sdk.contracts import (
    AgentScope,
    MemoryItem,
    MemoryItemKind,
    MemoryStatus,
    TrustLevel,
)

FINAL_LIFECYCLE_STATUSES = {"done", "completed", "merged", "closed", "archived"}


def _query(sql: str) -> Any:
    """Cast dynamic adapter SQL for psycopg's strict query typing."""

    return cast(Any, sql)


@dataclass(frozen=True)
class MemorySearchFilters:
    tenant_id: str | None = None
    repo_id: str | None = None
    kind: MemoryItemKind | None = None
    agent_scope: AgentScope | None = None
    module: str | None = None
    source_path: str | None = None
    trust_level: TrustLevel | None = None
    status: MemoryStatus | None = None


@dataclass(frozen=True)
class MemorySearchOptions:
    limit: int = 10
    include_stale: bool = False
    include_quarantined: bool = False
    include_completed_operational: bool = False


@dataclass(frozen=True)
class MemoryManifest:
    source_hashes: Mapping[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class MemoryValidationReport:
    deleted_ids: tuple[str, ...]
    stale_ids: tuple[str, ...] = ()
    quarantined_ids: tuple[str, ...] = ()


class MemoryStore(Protocol):
    """Active memory interface used by CLI, worker and graph nodes."""

    def upsert(self, items: Iterable[MemoryItem]) -> tuple[MemoryItem, ...]: ...

    def search(
        self,
        query: str,
        filters: MemorySearchFilters | None = None,
        options: MemorySearchOptions | None = None,
    ) -> tuple[MemoryItem, ...]: ...

    def delete(self, ids: Iterable[str]) -> None: ...

    def mark_stale(self, ids: Iterable[str]) -> None: ...

    def get_by_id(self, item_id: str) -> MemoryItem | None: ...

    def list_by_source(self, source_path: str) -> tuple[MemoryItem, ...]: ...

    def changed_only(self, manifest: MemoryManifest) -> tuple[MemoryItem, ...]: ...


def is_completed_operational_item(item: MemoryItem) -> bool:
    """Return true when a mission/task must not be kept in active retrieval."""

    if item.kind not in {MemoryItemKind.MISSION, MemoryItemKind.TASK}:
        return False
    lifecycle_status = str(item.metadata.get("lifecycle_status", "")).casefold()
    return lifecycle_status in FINAL_LIFECYCLE_STATUSES


def _matches_filters(item: MemoryItem, filters: MemorySearchFilters) -> bool:
    checks = (
        filters.tenant_id is None or item.tenant_id == filters.tenant_id,
        filters.repo_id is None or item.repo_id == filters.repo_id,
        filters.kind is None or item.kind == filters.kind,
        filters.agent_scope is None or item.agent_scope in {filters.agent_scope, AgentScope.SHARED},
        filters.module is None or item.module == filters.module,
        filters.source_path is None or item.source_path == filters.source_path,
        filters.trust_level is None or item.trust_level == filters.trust_level,
        filters.status is None or item.status == filters.status,
    )
    return all(checks)


def _retrievable(item: MemoryItem, options: MemorySearchOptions) -> bool:
    if is_completed_operational_item(item) and not options.include_completed_operational:
        return False
    if item.status == MemoryStatus.QUARANTINED and not options.include_quarantined:
        return False
    if item.status in {MemoryStatus.STALE, MemoryStatus.DEPRECATED} and not options.include_stale:
        return False
    return True


class InMemoryMemoryStore:
    """Deterministic local memory store and fallback for unavailable services."""

    def __init__(self, items: Iterable[MemoryItem] = ()) -> None:
        self._items: dict[str, MemoryItem] = {item.id: item for item in items}

    def upsert(self, items: Iterable[MemoryItem]) -> tuple[MemoryItem, ...]:
        saved = tuple(items)
        for item in saved:
            self._items[item.id] = item
        return saved

    def search(
        self,
        query: str,
        filters: MemorySearchFilters | None = None,
        options: MemorySearchOptions | None = None,
    ) -> tuple[MemoryItem, ...]:
        filters = filters or MemorySearchFilters()
        options = options or MemorySearchOptions()
        terms = [term for term in query.casefold().split() if term]
        matches: list[tuple[int, MemoryItem]] = []
        for item in self._items.values():
            if not _matches_filters(item, filters) or not _retrievable(item, options):
                continue
            haystack = " ".join((item.title, item.summary, item.content, item.source)).casefold()
            score = sum(1 for term in terms if term in haystack) if terms else 1
            if score:
                matches.append((score, item))
        matches.sort(key=lambda pair: (-pair[0], pair[1].id))
        return tuple(item for _, item in matches[: options.limit])

    def delete(self, ids: Iterable[str]) -> None:
        for item_id in ids:
            self._items.pop(item_id, None)

    def mark_stale(self, ids: Iterable[str]) -> None:
        for item_id in ids:
            item = self._items.get(item_id)
            if item is not None:
                self._items[item_id] = item.model_copy(update={"status": MemoryStatus.STALE})

    def get_by_id(self, item_id: str) -> MemoryItem | None:
        return self._items.get(item_id)

    def list_by_source(self, source_path: str) -> tuple[MemoryItem, ...]:
        return tuple(item for item in self._items.values() if item.source_path == source_path)

    def changed_only(self, manifest: MemoryManifest) -> tuple[MemoryItem, ...]:
        changed = []
        for item in self._items.values():
            if item.source_path is None:
                changed.append(item)
                continue
            if manifest.source_hashes.get(item.source_path) != item.source_hash:
                changed.append(item)
        return tuple(changed)


class PostgresMemoryStore:
    """Postgres source-of-truth MemoryItem store.

    The adapter is intentionally thin: it stores the canonical Pydantic payload
    as JSONB and exposes the same MemoryStore interface as the local fallback.
    """

    def __init__(
        self,
        dsn: str,
        table_name: str = "naf_memory_items",
        tenant_id: str | None = None,
        role: str | None = None,
    ) -> None:
        self.dsn = dsn
        self.table_name = table_name
        self.tenant_id = tenant_id
        self.role = role

    def _connect(self):
        connection = psycopg.connect(self.dsn)
        if self.role is not None:
            # Row Level Security is bypassed by superusers; run under a restricted
            # role so the tenant policy is actually enforced in production.
            connection.execute(sql.SQL("SET ROLE {}").format(sql.Identifier(self.role)))
        if self.tenant_id is not None:
            # Defense-in-depth: scope the session so Row Level Security limits
            # every query to this tenant, beyond the explicit tenant filters.
            connection.execute(
                _query("SELECT set_config('app.tenant_id', %s, false)"),
                (self.tenant_id,),
            )
        return connection

    def ensure_schema(self) -> None:
        with self._connect() as connection:
            connection.execute(
                _query(
                    f"""
                CREATE TABLE IF NOT EXISTS {self.table_name} (
                    id TEXT PRIMARY KEY,
                    tenant_id TEXT NOT NULL,
                    repo_id TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    status TEXT NOT NULL,
                    agent_scope TEXT NOT NULL,
                    source_path TEXT,
                    source_hash TEXT,
                    payload JSONB NOT NULL,
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
                )
                """
                )
            )

    def upsert(self, items: Iterable[MemoryItem]) -> tuple[MemoryItem, ...]:
        self.ensure_schema()
        saved = tuple(items)
        with self._connect() as connection:
            for item in saved:
                payload = json.loads(item.model_dump_json())
                connection.execute(
                    _query(
                        f"""
                    INSERT INTO {self.table_name}
                      (id, tenant_id, repo_id, kind, status, agent_scope, source_path,
                       source_hash, payload, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, now())
                    ON CONFLICT (id) DO UPDATE SET
                      tenant_id = EXCLUDED.tenant_id,
                      repo_id = EXCLUDED.repo_id,
                      kind = EXCLUDED.kind,
                      status = EXCLUDED.status,
                      agent_scope = EXCLUDED.agent_scope,
                      source_path = EXCLUDED.source_path,
                      source_hash = EXCLUDED.source_hash,
                      payload = EXCLUDED.payload,
                      updated_at = now()
                    """,
                    ),
                    (
                        item.id,
                        item.tenant_id,
                        item.repo_id,
                        item.kind.value,
                        item.status.value,
                        item.agent_scope.value,
                        item.source_path,
                        item.source_hash,
                        json.dumps(payload),
                    ),
                )
        return saved

    def _rows_to_items(self, rows: Sequence[tuple[object]]) -> tuple[MemoryItem, ...]:
        return tuple(MemoryItem.model_validate(row[0]) for row in rows)

    def search(
        self,
        query: str,
        filters: MemorySearchFilters | None = None,
        options: MemorySearchOptions | None = None,
    ) -> tuple[MemoryItem, ...]:
        self.ensure_schema()
        filters = filters or MemorySearchFilters()
        options = options or MemorySearchOptions()
        where = ["(payload->>'content' ILIKE %s OR payload->>'title' ILIKE %s)"]
        params: list[object] = [f"%{query}%", f"%{query}%"]
        for column, value in (
            ("tenant_id", filters.tenant_id),
            ("repo_id", filters.repo_id),
            ("kind", filters.kind.value if filters.kind else None),
            ("status", filters.status.value if filters.status else None),
            ("agent_scope", filters.agent_scope.value if filters.agent_scope else None),
            ("source_path", filters.source_path),
        ):
            if value is not None:
                where.append(f"{column} = %s")
                params.append(value)
        if not options.include_quarantined:
            where.append("status <> 'quarantined'")
        if not options.include_stale:
            where.append("status NOT IN ('stale', 'deprecated')")
        params.append(options.limit)
        sql = f"SELECT payload FROM {self.table_name} WHERE {' AND '.join(where)} LIMIT %s"
        with self._connect() as connection:
            rows = connection.execute(_query(sql), params).fetchall()
        return self._rows_to_items(rows)

    def delete(self, ids: Iterable[str]) -> None:
        ids_tuple = tuple(ids)
        if not ids_tuple:
            return
        self.ensure_schema()
        with self._connect() as connection:
            connection.execute(
                _query(f"DELETE FROM {self.table_name} WHERE id = ANY(%s)"),
                (list(ids_tuple),),
            )

    def mark_stale(self, ids: Iterable[str]) -> None:
        ids_tuple = tuple(ids)
        if not ids_tuple:
            return
        self.ensure_schema()
        with self._connect() as connection:
            connection.execute(
                _query(
                    f"""
                UPDATE {self.table_name}
                SET status = 'stale', payload = jsonb_set(payload, '{{status}}', '"stale"')
                WHERE id = ANY(%s)
                """,
                ),
                (list(ids_tuple),),
            )

    def get_by_id(self, item_id: str) -> MemoryItem | None:
        self.ensure_schema()
        with self._connect() as connection:
            row = connection.execute(
                _query(f"SELECT payload FROM {self.table_name} WHERE id = %s"),
                (item_id,),
            ).fetchone()
        return MemoryItem.model_validate(row[0]) if row else None

    def list_by_source(self, source_path: str) -> tuple[MemoryItem, ...]:
        self.ensure_schema()
        with self._connect() as connection:
            rows = connection.execute(
                _query(f"SELECT payload FROM {self.table_name} WHERE source_path = %s"),
                (source_path,),
            ).fetchall()
        return self._rows_to_items(rows)

    def changed_only(self, manifest: MemoryManifest) -> tuple[MemoryItem, ...]:
        self.ensure_schema()
        with self._connect() as connection:
            rows = connection.execute(_query(f"SELECT payload FROM {self.table_name}")).fetchall()
        items = self._rows_to_items(rows)
        return tuple(
            item
            for item in items
            if item.source_path is None
            or manifest.source_hashes.get(item.source_path) != item.source_hash
        )


def validate_active_memory_cache(store: MemoryStore) -> MemoryValidationReport:
    """Delete completed mission/task records from active retrievable memory."""

    candidates = store.search(
        "",
        options=MemorySearchOptions(
            limit=10_000,
            include_stale=True,
            include_quarantined=True,
            include_completed_operational=True,
        ),
    )
    delete_ids = tuple(item.id for item in candidates if is_completed_operational_item(item))
    store.delete(delete_ids)
    return MemoryValidationReport(deleted_ids=delete_ids)
