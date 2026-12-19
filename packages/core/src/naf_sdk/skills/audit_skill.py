"""AuditSkill: durable tenant-scoped events with opt-in redacted tracing."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Callable, Mapping
from datetime import datetime
from typing import Literal
from uuid import uuid4

from pydantic import Field

from naf_sdk.clock import Clock, SystemClock
from naf_sdk.contracts import Event, EventType
from naf_sdk.observability.events import EventStore
from naf_sdk.observability.trace import LangSmithTraceProvider, TraceProvider, TraceSpan
from naf_sdk.skills.context import SkillExecutionContext
from naf_sdk.skills.contracts import Skill, SkillInput, SkillMetadata, SkillOutput

_SECRET_KEY_PARTS = (
    "password",
    "secret",
    "token",
    "authorization",
    "cookie",
    "credential",
    "api_key",
    "private_key",
)
_SECRET_PATTERNS = (
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]+=*"),
    re.compile(r"\b(?:sk-[A-Za-z0-9]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"),
    re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|refresh[_-]?token|password|secret)"
        r"\s*[:=]\s*['\"]?[^\s,;'\"]+"
    ),
)
MAX_AUDIT_PAYLOAD_BYTES = 16_384


def _redact_string(value: str) -> str:
    result = value
    for pattern in _SECRET_PATTERNS:
        result = pattern.sub("[REDACTED]", result)
    return result


def _sanitize_mapping(value: Mapping[object, object], active: set[int]) -> dict[str, object]:
    identity = id(value)
    if identity in active:
        raise ValueError("Audit payload cannot contain cyclic references.")
    active.add(identity)
    try:
        sanitized: dict[str, object] = {}
        for key, nested in value.items():
            if not isinstance(key, str):
                raise TypeError("Audit payload mapping keys must be strings.")
            if any(part in key.casefold() for part in _SECRET_KEY_PARTS):
                sanitized[key] = "[REDACTED]"
            else:
                sanitized[key] = _sanitize_value(nested, active)
        return sanitized
    finally:
        active.remove(identity)


def _sanitize_sequence(value: list[object] | tuple[object, ...], active: set[int]) -> list[object]:
    identity = id(value)
    if identity in active:
        raise ValueError("Audit payload cannot contain cyclic references.")
    active.add(identity)
    try:
        return [_sanitize_value(item, active) for item in value]
    finally:
        active.remove(identity)


def _sanitize_value(value: object, active: set[int]) -> object:
    if value is None or isinstance(value, (bool, int)):
        return value
    if isinstance(value, str):
        return _redact_string(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Audit payload cannot contain non-finite numbers.")
        return value
    if isinstance(value, Mapping):
        return _sanitize_mapping(value, active)
    if isinstance(value, (list, tuple)):
        return _sanitize_sequence(value, active)
    raise TypeError("Audit payload must contain only JSON-compatible data.")


def sanitize_audit_payload(value: Mapping[str, object]) -> dict[str, object]:
    sanitized = _sanitize_value(value, set())
    if not isinstance(sanitized, dict):
        raise TypeError("Audit payload must be a mapping.")
    encoded = json.dumps(sanitized, ensure_ascii=False, allow_nan=False).encode("utf-8")
    if len(encoded) > MAX_AUDIT_PAYLOAD_BYTES:
        raise ValueError("Audit payload exceeds the 16 KiB limit.")
    return sanitized


class AuditSkillInput(SkillInput):
    """Typed audit event input; metrics are optional and never fabricated."""

    event_type: EventType
    subject_id: str = Field(min_length=1, max_length=256)
    message: str = Field(min_length=1, max_length=1000)
    payload: dict[str, object] = Field(default_factory=dict)
    correlation_id: str | None = Field(default=None, min_length=1, max_length=256)
    latency_ms: float | None = Field(default=None, ge=0.0, allow_inf_nan=False)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    cost_usd: float | None = Field(default=None, ge=0.0, allow_inf_nan=False)


class AuditSkillOutput(SkillOutput):
    """Safe event receipt; raw payload and trace attributes are not returned."""

    event_id: str
    tenant_id: str
    persisted: Literal[True] = True
    trace_status: Literal["disabled", "sent", "failed"]
    warnings: tuple[str, ...] = ()


class AuditSkill(Skill[AuditSkillInput, AuditSkillOutput]):
    """Persist local audit events first, then best-effort external tracing.

    EventStore is mandatory and must be backed by the relational NAF database
    in production. LangSmith is opt-in and is never the audit source of truth.
    External traces receive redacted, minimized metadata.
    """

    input_schema = AuditSkillInput
    output_schema = AuditSkillOutput

    def __init__(
        self,
        event_store: EventStore,
        *,
        trace_provider: TraceProvider | None = None,
        clock: Clock | None = None,
        event_id_factory: Callable[[], str] | None = None,
    ) -> None:
        if event_store is None:
            raise TypeError("AuditSkill requires a durable EventStore.")
        super().__init__(
            SkillMetadata(
                id="audit",
                version="1.0.0",
                name="Audit",
                description=(
                    "Persists tenant-scoped audit events and optionally exports redacted traces."
                ),
                capabilities=("audit.record", "audit.trace"),
            )
        )
        self._event_store = event_store
        self._trace_provider = trace_provider or LangSmithTraceProvider.from_environment()
        self._clock = clock or SystemClock()
        self._event_id_factory = event_id_factory or (lambda: f"evt_{uuid4().hex}")

    async def execute(
        self,
        context: SkillExecutionContext,
        payload: AuditSkillInput,
    ) -> AuditSkillOutput:
        sanitized_payload = sanitize_audit_payload(payload.payload)
        safe_message = _redact_string(payload.message)
        event_payload = dict(sanitized_payload)
        metrics: dict[str, float | int] = {}
        for key in ("latency_ms", "input_tokens", "output_tokens", "cost_usd"):
            value = getattr(payload, key)
            if value is not None:
                metrics[key] = value
        if metrics:
            event_payload["metrics"] = metrics

        correlation_id = payload.correlation_id or context.correlation_id
        if correlation_id is not None:
            correlation_id = _redact_string(correlation_id)

        event = Event(
            id=self._event_id_factory(),
            tenant_id=context.tenant_id,
            event_type=payload.event_type,
            subject_id=_redact_string(payload.subject_id),
            message=safe_message,
            payload=event_payload,
            correlation_id=correlation_id,
            created_at=self._clock.now(),
        )
        self._event_store.append(event)

        trace_status: Literal["disabled", "sent", "failed"] = "disabled"
        warnings: list[str] = []
        if self._trace_provider.enabled:
            try:
                safe_attributes: dict[str, object] = {
                    "event_id": event.id,
                    "tenant_id": event.tenant_id,
                    "event_type": event.event_type.value,
                    "subject_id": _redact_string(event.subject_id),
                    "correlation_id": event.correlation_id or "",
                    "payload_keys": sorted(sanitized_payload),
                    "metrics": metrics,
                }
                span_id = self._trace_provider.start_span(
                    TraceSpan(
                        name=f"naf.audit.{event.event_type.value}",
                        attributes=safe_attributes,
                    )
                )
                self._trace_provider.end_span(
                    span_id,
                    {"event_id": event.id, "persisted": True},
                )
                trace_status = "sent"
            except Exception:
                # The durable event is already committed. External tracing is best-effort.
                trace_status = "failed"
                warnings.append("langsmith_trace_failed")
        return AuditSkillOutput(
            event_id=event.id,
            tenant_id=context.tenant_id,
            trace_status=trace_status,
            warnings=tuple(warnings),
        )
