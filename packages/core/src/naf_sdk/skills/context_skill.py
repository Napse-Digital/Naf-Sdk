"""ContextSkill: tenant-scoped, trust-aware context pack assembly."""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
from typing import Literal, Protocol

from pydantic import Field, field_validator

from naf_sdk.coding_agent import TargetAgent
from naf_sdk.contracts import AgentScope, MemoryScope
from naf_sdk.memory.context_pack import build_context_pack
from naf_sdk.memory.store import MemorySearchFilters, MemorySearchOptions, MemoryStore
from naf_sdk.skills.context import SkillExecutionContext
from naf_sdk.skills.contracts import Skill, SkillInput, SkillMetadata, SkillOutput

_SECRET_PATTERNS = (
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]+=*"),
    re.compile(r"\b(?:sk-[A-Za-z0-9]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"),
    re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|refresh[_-]?token|password|secret)"
        r"\s*[:=]\s*['\"]?[^\s,;'\" ]+"
    ),
)
_SENSITIVE_KEY_PARTS = (
    "password",
    "secret",
    "token",
    "authorization",
    "cookie",
    "credential",
    "api_key",
    "private_key",
)


def _redact_text(value: str) -> str:
    redacted = value
    for pattern in _SECRET_PATTERNS:
        redacted = pattern.sub("[REDACTED]", redacted)
    return redacted


def _sanitize_mapping_values(
    value: Mapping[str, object],
    active_ids: set[int],
) -> dict[str, object]:
    identity = id(value)
    if identity in active_ids:
        raise ValueError("Context output cannot contain cyclic references.")
    active_ids.add(identity)
    try:
        sanitized: dict[str, object] = {}
        for key, nested_value in value.items():
            if not isinstance(key, str):
                raise TypeError("Context output mapping keys must be strings.")
            lowered_key = key.casefold()
            if any(part in lowered_key for part in _SENSITIVE_KEY_PARTS):
                sanitized[key] = "[REDACTED]"
            else:
                sanitized[key] = _sanitize_json(nested_value, active_ids)
        return sanitized
    finally:
        active_ids.remove(identity)


def _sanitize_sequence(
    value: list[object] | tuple[object, ...],
    active_ids: set[int],
) -> list[object]:
    identity = id(value)
    if identity in active_ids:
        raise ValueError("Context output cannot contain cyclic references.")
    active_ids.add(identity)
    try:
        return [_sanitize_json(item, active_ids) for item in value]
    finally:
        active_ids.remove(identity)


def _sanitize_json(value: object, active: set[int] | None = None) -> object:
    """Detach JSON data, redact common secrets, and reject clients/callbacks."""

    if value is None or isinstance(value, (bool, int)):
        return value
    if isinstance(value, str):
        return _redact_text(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Context output cannot contain non-finite numbers.")
        return value

    active_ids = active if active is not None else set()
    if isinstance(value, Mapping):
        return _sanitize_mapping_values(value, active_ids)
    if isinstance(value, (list, tuple)):
        return _sanitize_sequence(value, active_ids)
    raise TypeError("Context output may contain only JSON-compatible data.")


def _sanitize_mapping(value: Mapping[str, object]) -> dict[str, object]:
    sanitized = _sanitize_json(value)
    if not isinstance(sanitized, dict):
        raise TypeError("Context provider must return a mapping.")
    return sanitized


class WorkflowStateProvider(Protocol):
    """Provider that returns only fields authorized for this tenant/run/step."""

    def get_authorized_state(
        self,
        context: SkillExecutionContext,
        allowed_fields: tuple[str, ...],
    ) -> Mapping[str, object]: ...


class EnvironmentMetadataProvider(Protocol):
    """Provider for sanitized, JSON-compatible runtime environment metadata."""

    def get_metadata(self, context: SkillExecutionContext) -> Mapping[str, object]: ...


class ContextSkillInput(SkillInput):
    query: str = Field(min_length=1)
    mission_id: str = Field(min_length=1)
    task_id: str = Field(min_length=1)
    objective: str = Field(min_length=1)
    target_agent: Literal["codex", "claude", "shared"]
    allowed_scope: tuple[str, ...] = Field(min_length=1)
    allowed_state_fields: tuple[str, ...] = ()
    relevant_files: tuple[str, ...] = ()
    related_tests: tuple[str, ...] = ()
    forbidden_actions: tuple[str, ...] = ()
    purpose: Literal["context", "codegen", "decision"] = "context"
    confidence: float = Field(default=0.8, ge=0.0, le=1.0)
    limit: int = Field(default=10, ge=1, le=50)

    @field_validator("allowed_state_fields")
    @classmethod
    def validate_allowed_state_fields(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        normalized = tuple(field.strip() for field in value)
        if any(not field for field in normalized) or len(set(normalized)) != len(normalized):
            raise ValueError("allowed_state_fields must be non-empty and unique.")
        if any(part in field.casefold() for field in normalized for part in _SENSITIVE_KEY_PARTS):
            raise ValueError("allowed_state_fields cannot request sensitive fields.")
        return normalized


class ContextSkillOutput(SkillOutput):
    context_pack: dict[str, object]
    workflow_state: dict[str, object]
    environment_metadata: dict[str, object]
    trace_metadata: dict[str, object]


class ContextSkill(Skill[ContextSkillInput, ContextSkillOutput]):
    """Build a governed context pack without retaining per-run state.

    Only tenant-scoped MemoryItems belonging to the active tenant are included.
    System-scope records are excluded unless a future explicit policy contract
    authorizes them. MemoryStore applies agent-scope visibility; the existing
    context-pack builder classifies trust and freshness.
    """

    input_schema = ContextSkillInput
    output_schema = ContextSkillOutput

    def __init__(
        self,
        memory_store: MemoryStore,
        workflow_state_provider: WorkflowStateProvider,
        environment_provider: EnvironmentMetadataProvider | None = None,
    ) -> None:
        super().__init__(
            SkillMetadata(
                id="context",
                version="1.0.0",
                name="Context",
                description="Builds tenant-scoped, trust-aware workflow context.",
                capabilities=("context.build", "context.read"),
            )
        )
        self._memory_store = memory_store
        self._workflow_state_provider = workflow_state_provider
        self._environment_provider = environment_provider

    async def execute(
        self,
        context: SkillExecutionContext,
        payload: ContextSkillInput,
    ) -> ContextSkillOutput:
        target_agent = TargetAgent(payload.target_agent)
        agent_scope = AgentScope(payload.target_agent)
        retrieved = self._memory_store.search(
            payload.query,
            filters=MemorySearchFilters(
                tenant_id=context.tenant_id,
                agent_scope=agent_scope,
            ),
            options=MemorySearchOptions(
                limit=payload.limit,
                include_stale=True,
                include_quarantined=False,
            ),
        )
        tenant_items = tuple(
            item
            for item in retrieved
            if item.tenant_id == context.tenant_id and item.scope == MemoryScope.TENANT
        )
        if payload.purpose == "codegen":
            tenant_items = tuple(item for item in tenant_items if item.allowed_for_codegen)
        elif payload.purpose == "decision":
            tenant_items = tuple(item for item in tenant_items if item.allowed_for_decision)

        context_pack = build_context_pack(
            mission_id=payload.mission_id,
            task_id=payload.task_id,
            objective=payload.objective,
            target_agent=target_agent,
            allowed_scope=payload.allowed_scope,
            retrieved_chunks=tenant_items,
            relevant_files=payload.relevant_files,
            related_tests=payload.related_tests,
            forbidden_actions=payload.forbidden_actions,
            confidence=payload.confidence,
        )

        raw_state = (
            self._workflow_state_provider.get_authorized_state(
                context,
                payload.allowed_state_fields,
            )
            if payload.allowed_state_fields
            else {}
        )
        if not isinstance(raw_state, Mapping):
            raise TypeError("WorkflowStateProvider must return a mapping.")
        unauthorized_fields = set(raw_state) - set(payload.allowed_state_fields)
        if unauthorized_fields:
            raise ValueError("WorkflowStateProvider returned fields outside the allowlist.")

        raw_environment = (
            self._environment_provider.get_metadata(context)
            if self._environment_provider is not None
            else {}
        )
        if not isinstance(raw_environment, Mapping):
            raise TypeError("EnvironmentMetadataProvider must return a mapping.")

        return ContextSkillOutput(
            context_pack=_sanitize_mapping(context_pack.to_dict()),
            workflow_state=_sanitize_mapping(raw_state),
            environment_metadata=_sanitize_mapping(raw_environment),
            trace_metadata=_sanitize_mapping(context.trace_metadata),
        )
