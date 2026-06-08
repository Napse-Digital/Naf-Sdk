"""Read-only memory surfaces over NAF Memory.

Responsibility: expose memory search plus context-pack/episode/validation read
models without mutating active memory. Search uses the env-configured
``MemoryStore`` (Postgres source of truth, in-memory fallback); the read models
list governed ``.napse`` artifacts produced by the coding-agent runtime.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from naf_sdk.contracts import AgentScope, MemoryItemKind, MemoryStatus
from naf_sdk.memory import (
    MemorySearchFilters,
    MemorySearchOptions,
    MemorySettings,
    MemoryStore,
    build_memory_store,
)

router = APIRouter(prefix="/v1/memory", tags=["memory"])


def get_memory_store() -> MemoryStore:
    """Build the env-configured memory store (overridable in tests)."""

    return build_memory_store(MemorySettings.from_env())


def get_napse_root() -> Path:
    """Resolve the operational .napse root for read-model artifacts."""

    return Path(os.environ.get("NAF_NAPSE_ROOT", ".")).resolve()


def _read_json_artifacts(directory: Path) -> list[dict[str, object]]:
    if not directory.exists():
        return []
    artifacts: list[dict[str, object]] = []
    for path in sorted(directory.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if isinstance(payload, dict):
            payload.setdefault("artifact", path.name)
            artifacts.append(payload)
    return artifacts


@router.get("/search", operation_id="search_memory")
async def search_memory(
    store: Annotated[MemoryStore, Depends(get_memory_store)],
    q: str = "",
    tenant_id: str | None = None,
    repo_id: str | None = None,
    kind: MemoryItemKind | None = None,
    agent_scope: AgentScope | None = None,
    status: MemoryStatus | None = None,
    limit: int = Query(default=10, ge=1, le=200),
) -> dict[str, object]:
    """Search active memory; Postgres is source of truth with in-memory fallback."""

    filters = MemorySearchFilters(
        tenant_id=tenant_id,
        repo_id=repo_id,
        kind=kind,
        agent_scope=agent_scope,
        status=status,
    )
    results = store.search(q, filters=filters, options=MemorySearchOptions(limit=limit))
    return {"items": [item.model_dump(mode="json") for item in results]}


@router.get("/context-packs", operation_id="list_memory_context_packs")
async def list_memory_context_packs(
    root: Annotated[Path, Depends(get_napse_root)],
) -> dict[str, object]:
    """List governed context packs emitted by the coding-agent runtime."""

    return {"context_packs": _read_json_artifacts(root / ".napse/context/context-packs")}


@router.get("/episodes", operation_id="list_memory_episodes")
async def list_memory_episodes(
    root: Annotated[Path, Depends(get_napse_root)],
) -> dict[str, object]:
    """List summarized memory episodes from completed coordinator runs."""

    return {"episodes": _read_json_artifacts(root / ".napse/memory/episodes")}


@router.get("/validation-reports", operation_id="list_memory_validation_reports")
async def list_memory_validation_reports(
    root: Annotated[Path, Depends(get_napse_root)],
) -> dict[str, object]:
    """List active-memory validation reports (completed missions/tasks removed)."""

    return {"validation_reports": _read_json_artifacts(root / ".napse/memory/validation")}
