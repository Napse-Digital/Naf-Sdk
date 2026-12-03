"""MemorySkill: tenant-scoped long-term memory and LangGraph checkpoints."""

from __future__ import annotations

import copy
import hashlib
from collections.abc import Mapping
from typing import Literal, cast

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import (
    BaseCheckpointSaver,
    ChannelVersions,
    Checkpoint,
    CheckpointMetadata,
)
from pydantic import Field, model_validator

from naf_sdk.contracts import (
    AgentScope,
    MemoryItem,
    MemoryItemKind,
    MemoryScope,
    MemoryStatus,
    TrustLevel,
)
from naf_sdk.memory.embeddings import EmbeddingProvider
from naf_sdk.memory.search import VectorMemoryStore, hybrid_search
from naf_sdk.memory.services import GraphMemoryAdapter
from naf_sdk.memory.store import MemorySearchFilters, MemorySearchOptions, MemoryStore
from naf_sdk.skills.context import SkillExecutionContext
from naf_sdk.skills.contracts import Skill, SkillInput, SkillMetadata, SkillOutput


class MemorySkillInput(SkillInput):
    """Typed command for durable memory or short-term graph checkpoints."""

    action: Literal["remember", "recall", "checkpoint_save", "checkpoint_load"]
    memory_key: str | None = Field(default=None, min_length=1, max_length=200)
    content: str | None = Field(default=None, min_length=1)
    source: str | None = Field(default=None, min_length=1)
    title: str = ""
    summary: str = ""
    kind: MemoryItemKind = MemoryItemKind.EPISODE
    repo_id: str = "default"
    agent_scope: AgentScope = AgentScope.SHARED
    tags: tuple[str, ...] = ()
    metadata: dict[str, object] = Field(default_factory=dict)
    query: str | None = Field(default=None, min_length=1)
    purpose: Literal["context", "codegen", "decision"] = "context"
    limit: int = Field(default=10, ge=1, le=50)
    checkpoint: dict[str, object] | None = None
    checkpoint_id: str | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def validate_action_fields(self) -> MemorySkillInput:
        if self.action == "remember" and not all((self.memory_key, self.content, self.source)):
            raise ValueError("remember requires memory_key, content and source.")
        if self.action == "recall" and not self.query:
            raise ValueError("recall requires query.")
        if self.action == "checkpoint_save" and self.checkpoint is None:
            raise ValueError("checkpoint_save requires a LangGraph checkpoint.")
        if self.action != "checkpoint_save" and self.checkpoint is not None:
            raise ValueError("checkpoint is only valid for checkpoint_save.")
        if self.action != "checkpoint_load" and self.checkpoint_id is not None:
            raise ValueError("checkpoint_id is only valid for checkpoint_load.")
        return self


class MemorySkillOutput(SkillOutput):
    """Detached memory results or an opaque reference to a resumable checkpoint."""

    memory_item: MemoryItem | None = None
    memory_items: tuple[MemoryItem, ...] = ()
    checkpoint_found: bool = False
    checkpoint_ref: dict[str, str] | None = None


def _memory_id(tenant_id: str, memory_key: str) -> str:
    """Create a stable, tenant-namespaced idempotency key for a MemoryItem."""

    digest = hashlib.sha256(f"{tenant_id}\0{memory_key}".encode()).hexdigest()
    return f"mem_{digest[:40]}"


def _checkpoint_thread_id(context: SkillExecutionContext) -> str:
    """Hide tenant/session identifiers while keeping checkpoint threads stable."""

    session_id = context.session_id or context.run_id
    digest = hashlib.sha256(f"{context.tenant_id}\0{session_id}".encode()).hexdigest()
    return f"naf_{digest}"


def _checkpoint_config(
    context: SkillExecutionContext,
    checkpoint_id: str | None = None,
) -> RunnableConfig:
    configurable: dict[str, str] = {
        "thread_id": _checkpoint_thread_id(context),
        "checkpoint_ns": "naf-memory-skill",
    }
    if checkpoint_id is not None:
        configurable["checkpoint_id"] = checkpoint_id
    return {"configurable": configurable}


def _validate_checkpoint(value: Mapping[str, object]) -> Checkpoint:
    """Validate the LangGraph checkpoint envelope without changing channel values."""

    required = (
        "v",
        "id",
        "ts",
        "channel_values",
        "channel_versions",
        "versions_seen",
        "pending_sends",
    )
    missing = tuple(key for key in required if key not in value)
    if missing:
        raise ValueError(f"LangGraph checkpoint is missing required fields: {', '.join(missing)}.")
    if type(value["v"]) is not int or value["v"] < 1:
        raise ValueError("LangGraph checkpoint version must be a positive integer.")
    if not isinstance(value["id"], str) or not value["id"]:
        raise ValueError("LangGraph checkpoint id must be a non-empty string.")
    if not isinstance(value["ts"], str) or not value["ts"]:
        raise ValueError("LangGraph checkpoint timestamp must be a non-empty string.")
    for key in ("channel_values", "channel_versions", "versions_seen"):
        if not isinstance(value[key], Mapping):
            raise ValueError(f"LangGraph checkpoint {key} must be a mapping.")
    if not isinstance(value["pending_sends"], list):
        raise ValueError("LangGraph checkpoint pending_sends must be a list.")
    return cast(Checkpoint, copy.deepcopy(dict(value)))


class MemorySkill(Skill[MemorySkillInput, MemorySkillOutput]):
    """Use the canonical NAF Memory store and an injected LangGraph checkpointer.

    Long-term MemoryItems are always tenant-owned and written as generated
    candidates; promotion to trusted/decision/codegen memory remains a governed
    policy operation. Short-term graph state is stored through the injected
    LangGraph BaseCheckpointSaver. Production composition must inject a
    PostgreSQL-backed saver (for example PostgresSaver); no in-memory fallback
    or Redis checkpoint path is created here.
    """

    input_schema = MemorySkillInput
    output_schema = MemorySkillOutput

    def __init__(
        self,
        memory_store: MemoryStore,
        checkpointer: BaseCheckpointSaver,
        *,
        embedder: EmbeddingProvider | None = None,
        vector_store: VectorMemoryStore | None = None,
        graph_store: GraphMemoryAdapter | None = None,
    ) -> None:
        if memory_store is None or checkpointer is None:
            raise TypeError(
                "MemorySkill requires an existing MemoryStore and an explicit checkpointer."
            )
        if (embedder is None) != (vector_store is None):
            raise ValueError("embedder and vector_store must be injected together.")
        super().__init__(
            SkillMetadata(
                id="memory",
                version="1.0.0",
                name="Memory",
                description=(
                    "Manages tenant-scoped long-term memory and resumable graph checkpoints."
                ),
                capabilities=("memory.remember", "memory.recall", "memory.checkpoint"),
            )
        )
        self._memory_store = memory_store
        self._checkpointer = checkpointer
        self._embedder = embedder
        self._vector_store = vector_store
        self._graph_store = graph_store

    async def execute(
        self,
        context: SkillExecutionContext,
        payload: MemorySkillInput,
    ) -> MemorySkillOutput:
        if payload.action == "remember":
            return self._remember(context, payload)
        if payload.action == "recall":
            return self._recall(context, payload)
        if payload.action == "checkpoint_save":
            return await self._save_checkpoint(context, payload)
        return await self._load_checkpoint(context, payload)

    def _remember(
        self,
        context: SkillExecutionContext,
        payload: MemorySkillInput,
    ) -> MemorySkillOutput:
        if payload.memory_key is None or payload.content is None or payload.source is None:
            raise ValueError("remember requires memory_key, content and source.")
        item = MemoryItem(
            id=_memory_id(context.tenant_id, payload.memory_key),
            tenant_id=context.tenant_id,
            repo_id=payload.repo_id,
            kind=payload.kind,
            title=payload.title or payload.memory_key,
            scope=MemoryScope.TENANT,
            content=payload.content,
            summary=payload.summary,
            source=payload.source,
            agent_scope=payload.agent_scope,
            trust_level=TrustLevel.GENERATED_CANDIDATE,
            status=MemoryStatus.ACTIVE,
            tags=payload.tags,
            allowed_for_codegen=False,
            allowed_for_decision=False,
            metadata=copy.deepcopy(payload.metadata),
        )
        saved = self._memory_store.upsert((item,))[0]
        if self._embedder is not None and self._vector_store is not None:
            embedding = self._embedder.embed([saved.content])[0]
            self._vector_store.upsert((saved,), {saved.id: embedding})
        return MemorySkillOutput(memory_item=saved)

    def _recall(
        self,
        context: SkillExecutionContext,
        payload: MemorySkillInput,
    ) -> MemorySkillOutput:
        if payload.query is None:
            raise ValueError("recall requires query.")
        items = hybrid_search(
            payload.query,
            store=self._memory_store,
            embedder=self._embedder,
            vector=self._vector_store,
            graph=self._graph_store,
            filters=MemorySearchFilters(
                tenant_id=context.tenant_id,
                agent_scope=payload.agent_scope,
            ),
            options=MemorySearchOptions(
                limit=payload.limit,
                include_stale=False,
                include_quarantined=False,
            ),
        )
        tenant_items = tuple(
            item
            for item in items
            if item.tenant_id == context.tenant_id and item.scope == MemoryScope.TENANT
        )
        if payload.purpose == "codegen":
            tenant_items = tuple(item for item in tenant_items if item.allowed_for_codegen)
        elif payload.purpose == "decision":
            tenant_items = tuple(item for item in tenant_items if item.allowed_for_decision)
        return MemorySkillOutput(memory_items=tenant_items[: payload.limit])

    async def _save_checkpoint(
        self,
        context: SkillExecutionContext,
        payload: MemorySkillInput,
    ) -> MemorySkillOutput:
        if payload.checkpoint is None:
            raise ValueError("checkpoint_save requires a LangGraph checkpoint.")
        checkpoint = _validate_checkpoint(payload.checkpoint)
        channel_versions = cast(ChannelVersions, checkpoint["channel_versions"])
        metadata: CheckpointMetadata = {
            "source": "update",
            "step": 0,
            "writes": {"naf_memory_skill": "checkpoint"},
            "parents": {},
        }
        saved_config = await self._checkpointer.aput(
            _checkpoint_config(context),
            checkpoint,
            metadata,
            channel_versions,
        )
        configurable = saved_config.get("configurable", {})
        checkpoint_id = configurable.get("checkpoint_id")
        if not isinstance(checkpoint_id, str) or not checkpoint_id:
            raise RuntimeError("LangGraph checkpointer did not return a checkpoint id.")
        reference = {
            "thread_id": _checkpoint_thread_id(context),
            "checkpoint_ns": "naf-memory-skill",
            "checkpoint_id": checkpoint_id,
        }
        return MemorySkillOutput(checkpoint_found=True, checkpoint_ref=reference)

    async def _load_checkpoint(
        self,
        context: SkillExecutionContext,
        payload: MemorySkillInput,
    ) -> MemorySkillOutput:
        config = _checkpoint_config(context, payload.checkpoint_id)
        checkpoint_tuple = await self._checkpointer.aget_tuple(config)
        if checkpoint_tuple is None:
            return MemorySkillOutput(checkpoint_found=False)
        configurable = checkpoint_tuple.config.get("configurable", {})
        checkpoint_id = configurable.get("checkpoint_id")
        if not isinstance(checkpoint_id, str) or not checkpoint_id:
            raise RuntimeError("LangGraph checkpointer returned a checkpoint without an id.")
        reference = {
            "thread_id": _checkpoint_thread_id(context),
            "checkpoint_ns": "naf-memory-skill",
            "checkpoint_id": checkpoint_id,
        }
        return MemorySkillOutput(checkpoint_found=True, checkpoint_ref=reference)
