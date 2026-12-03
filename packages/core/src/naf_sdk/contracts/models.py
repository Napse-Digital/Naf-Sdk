"""Minimal NAF SDK contracts used across API, MCP, CLI and frontend plans."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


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


class WorkflowDefinition(ContractModel):
    id: str
    name: str
    pattern: WorkflowPattern
    version: str = "0.1.0"
    steps: tuple[WorkflowStep, ...] = ()


class WorkflowRun(ContractModel):
    id: str
    workflow_id: str
    status: WorkflowRunStatus = WorkflowRunStatus.PENDING
    current_step_id: str | None = None
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    finished_at: datetime | None = None
    output: dict[str, object] = Field(default_factory=dict)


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
