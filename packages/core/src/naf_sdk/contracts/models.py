"""Minimal NAF SDK contracts used across API, MCP, CLI and frontend plans."""

from __future__ import annotations

import re
from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class ContractModel(BaseModel):
    """Base model for public-ready contracts."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class AgentStatus(StrEnum):
    DRAFT = "draft"
    BLOCKED = "blocked"
    ACTIVE = "active"
    PAUSED = "paused"
    ARCHIVED = "archived"


class WorkflowPattern(StrEnum):
    CLASSIFY_AND_ACT = "classify_and_act"
    FANOUT_AND_SYNTHESIZE = "fanout_and_synthesize"
    ADVERSARIAL_VERIFICATION = "adversarial_verification"
    GENERATE_AND_FILTER = "generate_and_filter"
    TOURNAMENT = "tournament"
    LOOP_UNTIL_DONE = "loop_until_done"


class RetrievalStrategy(StrEnum):
    RELATIONAL = "relational"
    VECTOR = "vector"
    HYBRID = "hybrid"
    HYBRID_GRAPH = "hybrid_graph"


class WorkflowStepKind(StrEnum):
    INPUT = "input"
    CLASSIFIER = "classifier"
    PLANNER = "planner"
    AGENT = "agent"
    TOOL = "tool"
    MEMORY = "memory"
    VALIDATION = "validation"
    SYNTHESIS = "synthesis"
    OUTPUT = "output"


class WorkflowRunStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    BLOCKED = "blocked"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


# AgendaEventStatus classifica eventos de calendário exibidos pelo control plane.
class AgendaEventStatus(StrEnum):
    SCHEDULED = "scheduled"
    RUNNING = "running"
    BLOCKED = "blocked"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class MessageRole(StrEnum):
    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"
    TOOL = "tool"


class ChatThreadStatus(StrEnum):
    ACTIVE = "active"
    WAITING = "waiting"
    RESOLVED = "resolved"
    BLOCKED = "blocked"


class ChatTurnStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class ToolConnectorStatus(StrEnum):
    AVAILABLE = "available"
    CONNECTED = "connected"
    DEGRADED = "degraded"
    DISABLED = "disabled"
    ERROR = "error"


class MemoryScope(StrEnum):
    SYSTEM = "system"
    TENANT = "tenant"


class MemoryItemKind(StrEnum):
    DOC = "doc"
    CODE = "code"
    DECISION = "decision"
    EPISODE = "episode"
    TASK = "task"
    MISSION = "mission"
    SKILL = "skill"
    EVAL = "eval"
    RUNBOOK = "runbook"
    TEMPLATE = "template"
    EXTERNAL = "external"


class AgentScope(StrEnum):
    CODEX = "codex"
    CLAUDE = "claude"
    SHARED = "shared"
    OPS = "ops"


class TrustLevel(StrEnum):
    TRUSTED_INTERNAL = "trusted_internal"
    SEMI_TRUSTED_INTERNAL = "semi_trusted_internal"
    UNTRUSTED_EXTERNAL = "untrusted_external"
    GENERATED_CANDIDATE = "generated_candidate"
    VALIDATED_DECISION = "validated_decision"
    DEPRECATED = "deprecated"


class MemoryStatus(StrEnum):
    ACTIVE = "active"
    STALE = "stale"
    DEPRECATED = "deprecated"
    QUARANTINED = "quarantined"


class EventType(StrEnum):
    AGENT = "agent"
    WORKFLOW = "workflow"
    TOOL_CALL = "tool_call"
    MEMORY = "memory"
    GATE = "gate"
    EVAL = "eval"
    CHECKPOINT = "checkpoint"
    AUDIT = "audit"


class EvalStatus(StrEnum):
    MISSING = "missing"
    BLOCKED = "blocked"
    PASSING = "passing"
    FAILING = "failing"


class ModelSettings(ContractModel):
    """LLM provider configuration without binding the runtime to a provider."""

    provider: str = "openrouter"
    model: str = "openrouter/auto"
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)


class AgentSpec(ContractModel):
    id: str
    name: str
    description: str = ""
    status: AgentStatus = AgentStatus.DRAFT
    model_settings: ModelSettings = Field(default_factory=ModelSettings)
    workflow_id: str | None = None
    tool_connector_ids: tuple[str, ...] = ()
    eval_manifest_id: str | None = None


class WorkflowStep(ContractModel):
    id: str
    name: str
    kind: WorkflowStepKind
    config: dict[str, object] = Field(default_factory=dict)


class RetrievalMetadataFilter(ContractModel):
    """One metadata equality predicate with protected governance keys excluded."""

    key: str = Field(min_length=1, max_length=100)
    value: str | int | float | bool

    @field_validator("key")
    @classmethod
    def reject_governance_keys(cls, value: str) -> str:
        protected = {
            "tenant_id",
            "trust_level",
            "status",
            "freshness",
            "valid_from",
            "valid_until",
            "last_verified_at",
            "allowed_for_codegen",
            "allowed_for_decision",
        }
        if value.casefold() in protected:
            raise ValueError("Tenant, trust, freshness and governance metadata are runtime-owned.")
        return value


class RetrievalFilters(ContractModel):
    """Workflow-selectable filters; tenant, trust and freshness stay runtime-owned."""

    repo_id: str | None = None
    kind: MemoryItemKind | None = None
    agent_scope: AgentScope | None = None
    module: str | None = None
    source_path: str | None = None
    metadata: tuple[RetrievalMetadataFilter, ...] = ()


class GraphExpansionConfig(ContractModel):
    enabled: bool = False
    source_id: str | None = None
    max_depth: int = Field(default=1, ge=1, le=3)
    max_neighbors: int = Field(default=20, ge=1, le=100)

    @field_validator("source_id")
    @classmethod
    def validate_source_id(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*", value):
            raise ValueError("Graph source id must be a stable lowercase logical identifier.")
        return value

    @model_validator(mode="after")
    def validate_enabled_source(self) -> GraphExpansionConfig:
        if self.enabled and self.source_id is None:
            raise ValueError("Enabled graph expansion requires a logical source_id.")
        if not self.enabled and self.source_id is not None:
            raise ValueError("Graph source_id is only valid when graph expansion is enabled.")
        return self


class RetrievalRerankConfig(ContractModel):
    reranker_id: str = Field(min_length=1, max_length=120)
    candidate_limit: int = Field(default=30, ge=1, le=200)

    @field_validator("reranker_id")
    @classmethod
    def validate_reranker_id(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*", value):
            raise ValueError("Reranker id must be a stable lowercase logical identifier.")
        return value


class RetrievalConfig(ContractModel):
    """Versioned retrieval intent; credentials and runtime adapters are never serialized."""

    version: str = Field(default="1.0.0", pattern=r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
    strategy: RetrievalStrategy = RetrievalStrategy.RELATIONAL
    vector_source_ids: tuple[str, ...] = ()
    embedding_model_id: str | None = None
    top_k: int = Field(default=10, ge=1, le=100)
    min_relevance: float | None = Field(default=None, ge=0.0, le=1.0)
    filters: RetrievalFilters = Field(default_factory=RetrievalFilters)
    graph: GraphExpansionConfig = Field(default_factory=GraphExpansionConfig)
    rerank: RetrievalRerankConfig | None = None

    @field_validator("vector_source_ids")
    @classmethod
    def validate_vector_source_ids(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        if len(set(values)) != len(values):
            raise ValueError("Vector source ids must be unique.")
        if any(not re.fullmatch(r"[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*", value) for value in values):
            raise ValueError("Vector source ids must be stable lowercase logical identifiers.")
        return values

    @field_validator("embedding_model_id")
    @classmethod
    def validate_embedding_model_id(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*", value):
            raise ValueError("Embedding model id must be a stable lowercase logical identifier.")
        return value

    @model_validator(mode="after")
    def validate_strategy_bindings(self) -> RetrievalConfig:
        vector_strategy = self.strategy in {
            RetrievalStrategy.VECTOR,
            RetrievalStrategy.HYBRID,
            RetrievalStrategy.HYBRID_GRAPH,
        }
        if vector_strategy and not self.vector_source_ids:
            raise ValueError("Vector retrieval strategies require at least one vector_source_id.")
        if vector_strategy and self.embedding_model_id is None:
            raise ValueError("Vector retrieval strategies require an embedding_model_id.")
        if not vector_strategy and (self.vector_source_ids or self.embedding_model_id is not None):
            raise ValueError(
                "Relational retrieval cannot declare vector sources or an embedding model."
            )
        if self.strategy == RetrievalStrategy.HYBRID_GRAPH and not self.graph.enabled:
            raise ValueError("Hybrid graph retrieval requires graph expansion to be enabled.")
        if self.strategy != RetrievalStrategy.HYBRID_GRAPH and self.graph.enabled:
            raise ValueError("Graph expansion is only valid with hybrid_graph strategy.")
        if self.rerank is not None and self.rerank.candidate_limit < self.top_k:
            raise ValueError("Rerank candidate_limit must be greater than or equal to top_k.")
        return self


class WorkflowDefinition(ContractModel):
    id: str
    name: str
    pattern: WorkflowPattern
    version: str = "0.1.0"
    steps: tuple[WorkflowStep, ...] = ()
    retrieval: RetrievalConfig | None = None


def _validate_safe_run_payload(value: dict[str, object] | None) -> dict[str, object] | None:
    """Reject sensitive field names; callers must redact values before persistence."""

    sensitive_parts = (
        "password",
        "secret",
        "token",
        "authorization",
        "cookie",
        "credential",
        "api_key",
        "private_key",
    )

    def inspect(item: object) -> None:
        if isinstance(item, dict):
            for key, nested in item.items():
                if not isinstance(key, str):
                    raise ValueError("Run payload keys must be strings.")
                if any(part in key.casefold() for part in sensitive_parts):
                    raise ValueError("Run payload contains a sensitive field name.")
                inspect(nested)
        elif isinstance(item, (list, tuple)):
            for nested in item:
                inspect(nested)

    if value is not None:
        inspect(value)
    return value


class WorkflowRun(ContractModel):
    """Public workflow execution state; error payloads must already be redacted."""

    id: str
    workflow_id: str
    status: WorkflowRunStatus = WorkflowRunStatus.PENDING
    current_step_id: str | None = None
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    finished_at: datetime | None = None
    output: dict[str, object] = Field(default_factory=dict)
    error: dict[str, object] | None = None

    @field_validator("started_at", "finished_at")
    @classmethod
    def validate_run_timestamps(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("Run timestamps must be timezone-aware.")
        return value

    @field_validator("output", "error")
    @classmethod
    def validate_safe_run_payload(cls, value: dict[str, object] | None) -> dict[str, object] | None:
        return _validate_safe_run_payload(value)


class WorkflowStepRun(ContractModel):
    """Per-step execution attempt with redacted result envelopes and checkpoint identity."""

    id: str
    workflow_run_id: str
    step_id: str
    status: WorkflowRunStatus = WorkflowRunStatus.PENDING
    attempt: int = Field(default=1, ge=1)
    started_at: datetime | None = None
    finished_at: datetime | None = None
    output: dict[str, object] | None = None
    error: dict[str, object] | None = None
    checkpoint_ref: str | None = Field(default=None, min_length=1)

    @field_validator("started_at", "finished_at")
    @classmethod
    def validate_run_timestamps(cls, value: datetime | None) -> datetime | None:
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("Run timestamps must be timezone-aware.")
        return value

    @field_validator("output", "error")
    @classmethod
    def validate_safe_step_payload(
        cls, value: dict[str, object] | None
    ) -> dict[str, object] | None:
        return _validate_safe_run_payload(value)


# AgendaEvent é a projeção canônica para calendários, sem implementar scheduler.
class AgendaEvent(ContractModel):
    """Calendar projection for scheduled agent/workflow activity."""

    id: str
    title: str
    status: AgendaEventStatus = AgendaEventStatus.SCHEDULED
    starts_at: datetime
    ends_at: datetime
    agent_id: str | None = None
    workflow_id: str | None = None
    metadata: dict[str, object] = Field(default_factory=dict)


class Message(ContractModel):
    """Canonical chat message for control-plane threads, without streaming."""

    id: str
    thread_id: str
    role: MessageRole
    content: str
    agent_id: str | None = None
    metadata: dict[str, object] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ChatThread(ContractModel):
    """Conversation thread projection for chat control planes."""

    id: str
    title: str
    status: ChatThreadStatus = ChatThreadStatus.ACTIVE
    agent_id: str | None = None
    message_ids: tuple[str, ...] = ()
    current_turn_id: str | None = None
    metadata: dict[str, object] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ChatTurn(ContractModel):
    """Pairs user and agent messages into a single observable chat turn."""

    id: str
    thread_id: str
    user_message_id: str
    agent_message_id: str | None = None
    status: ChatTurnStatus = ChatTurnStatus.PENDING
    metadata: dict[str, object] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ToolConnector(ContractModel):
    id: str
    name: str
    status: ToolConnectorStatus = ToolConnectorStatus.AVAILABLE
    capabilities: tuple[str, ...] = ()
    tenant_scoped: bool = True
    config_schema: dict[str, object] = Field(default_factory=dict)


class MemoryItem(ContractModel):
    id: str
    tenant_id: str = "default"
    repo_id: str = "default"
    kind: MemoryItemKind = MemoryItemKind.DOC
    title: str = ""
    scope: MemoryScope
    content: str
    summary: str = ""
    source: str
    source_path: str | None = None
    source_url: str | None = None
    source_hash: str | None = None
    chunk_index: int = 0
    module: str | None = None
    agent_scope: AgentScope = AgentScope.SHARED
    trust_level: TrustLevel = TrustLevel.TRUSTED_INTERNAL
    status: MemoryStatus = MemoryStatus.ACTIVE
    valid_from: datetime | None = None
    valid_until: datetime | None = None
    last_verified_at: datetime | None = None
    tags: tuple[str, ...] = ()
    relationships: tuple[str, ...] = ()
    embedding_model: str | None = None
    allowed_for_codegen: bool = True
    allowed_for_decision: bool = True
    metadata: dict[str, object] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Event(ContractModel):
    id: str
    tenant_id: str = "default"
    event_type: EventType
    subject_id: str
    message: str
    payload: dict[str, object] = Field(default_factory=dict)
    correlation_id: str | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class EvalManifest(ContractModel):
    id: str
    agent_id: str
    status: EvalStatus = EvalStatus.MISSING
    cases_path: str
    baseline_path: str
    thresholds: dict[str, float] = Field(default_factory=dict)
    last_run_id: str | None = None
