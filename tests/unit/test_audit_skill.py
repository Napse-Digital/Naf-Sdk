"""AuditSkill and event persistence contract tests."""

from __future__ import annotations

from uuid import UUID

import pytest
from naf_sdk.contracts import Event, EventType
from naf_sdk.observability.events import InMemoryEventStore
from naf_sdk.observability.trace import LangSmithTraceProvider, NoopTraceProvider, TraceSpan
from naf_sdk.skills import AuditSkill, AuditSkillInput, SkillExecutionContext


class RecordingTraceProvider:
    enabled = True

    def __init__(self) -> None:
        self.spans: list[TraceSpan] = []
        self.outputs: list[dict[str, object]] = []

    def start_span(self, span: TraceSpan) -> str:
        self.spans.append(span)
        return "00000000-0000-0000-0000-000000000001"

    def end_span(self, span_id: str, output: dict[str, object] | None = None) -> None:
        self.outputs.append(output or {})

    def record_event(self, name: str, payload: dict[str, object]) -> None:
        return None


class FailingTraceProvider(RecordingTraceProvider):
    def start_span(self, span: TraceSpan) -> str:
        raise RuntimeError("trace transport failed")


class FakeLangSmithClient:
    def __init__(self) -> None:
        self.created: list[dict[str, object]] = []
        self.updated: list[tuple[UUID, dict[str, object]]] = []

    def create_run(self, **kwargs: object) -> None:
        self.created.append(kwargs)

    def update_run(self, run_id: UUID, **kwargs: object) -> None:
        self.updated.append((run_id, kwargs))


def _context(
    tenant_id: str = "tenant-a",
    correlation_id: str = "corr-a",
) -> SkillExecutionContext:
    return SkillExecutionContext(
        tenant_id=tenant_id,
        workflow_id="workflow-a",
        run_id="run-a",
        step_id="audit",
        trace_metadata={"correlation_id": correlation_id},
    )


@pytest.mark.asyncio
async def test_audit_skill_persists_redacted_tenant_event_before_returning() -> None:
    store = InMemoryEventStore()
    skill = AuditSkill(store, trace_provider=NoopTraceProvider())
    result = await skill.execute(
        _context(),
        AuditSkillInput(
            event_type=EventType.TOOL_CALL,
            subject_id="connector-search",
            message="Tool called with api_key=secret-value",
            payload={
                "query": "safe",
                "authorization": "Bearer secret-token",
                "nested": {"password": "do-not-store"},
            },
            latency_ms=12.5,
            input_tokens=100,
            cost_usd=0.02,
        ),
    )
    saved = store.list("tenant-a")
    assert result.persisted is True
    assert result.trace_status == "disabled"
    assert len(saved) == 1
    assert saved[0].tenant_id == "tenant-a"
    assert saved[0].message.endswith("[REDACTED]")
    assert saved[0].payload["authorization"] == "[REDACTED]"
    assert saved[0].payload["nested"] == {"password": "[REDACTED]"}
    assert saved[0].correlation_id == "corr-a"
    assert saved[0].payload["metrics"] == {
        "latency_ms": 12.5,
        "input_tokens": 100,
        "cost_usd": 0.02,
    }


@pytest.mark.asyncio
async def test_audit_skill_minimizes_trace_and_keeps_external_trace_best_effort() -> None:
    store = InMemoryEventStore()
    tracer = RecordingTraceProvider()
    skill = AuditSkill(store, trace_provider=tracer)
    result = await skill.execute(
        _context(),
        AuditSkillInput(
            event_type=EventType.AUDIT,
            subject_id="workflow-a",
            message="Workflow approved.",
            payload={"document": "sensitive body", "access_token": "do-not-send"},
        ),
    )
    assert result.trace_status == "sent"
    assert len(tracer.spans) == 1
    attributes = tracer.spans[0].attributes
    assert attributes["event_id"] == result.event_id
    assert "document" not in attributes
    assert "access_token" not in attributes
    assert attributes["payload_keys"] == ["access_token", "document"]


@pytest.mark.asyncio
async def test_langsmith_failure_does_not_undo_durable_event() -> None:
    store = InMemoryEventStore()
    skill = AuditSkill(store, trace_provider=FailingTraceProvider())
    result = await skill.execute(
        _context(),
        AuditSkillInput(
            event_type=EventType.WORKFLOW,
            subject_id="workflow-a",
            message="Run completed.",
        ),
    )
    assert len(store.list("tenant-a")) == 1
    assert result.persisted is True
    assert result.trace_status == "failed"
    assert result.warnings == ("langsmith_trace_failed",)
    assert "metrics" not in store.list("tenant-a")[0].payload


def test_event_store_is_tenant_filtered_and_rejects_duplicate_ids() -> None:
    store = InMemoryEventStore()
    event = Event(
        id="event-a",
        tenant_id="tenant-a",
        event_type=EventType.AUDIT,
        subject_id="subject-a",
        message="saved",
    )
    store.append(event)
    assert store.list("tenant-b") == ()
    assert store.list("tenant-a", event_type=EventType.AUDIT) == (event,)
    with pytest.raises(ValueError):
        store.append(event)


def test_langsmith_provider_uses_configured_project_and_never_mutates_payload() -> None:
    client = FakeLangSmithClient()
    provider = LangSmithTraceProvider(client, "naf-tests")
    attributes = {"tenant_id": "tenant-a", "payload_keys": ["safe"]}
    span_id = provider.start_span(TraceSpan(name="naf.audit", attributes=attributes))
    provider.end_span(span_id, {"persisted": True})
    assert client.created[0]["project_name"] == "naf-tests"
    assert client.created[0]["inputs"] == attributes
    assert UUID(span_id) == client.updated[0][0]
    assert client.updated[0][1]["outputs"] == {"persisted": True}
    assert attributes == {"tenant_id": "tenant-a", "payload_keys": ["safe"]}


@pytest.mark.asyncio
async def test_context_correlation_id_is_redacted_before_persistence() -> None:
    store = InMemoryEventStore()
    skill = AuditSkill(store, trace_provider=NoopTraceProvider())
    await skill.execute(
        _context(correlation_id="api_key=secret-correlation"),
        AuditSkillInput(
            event_type=EventType.AUDIT,
            subject_id="workflow-a",
            message="Completed.",
        ),
    )
    assert store.list("tenant-a")[0].correlation_id == "[REDACTED]"


def test_langsmith_from_environment_is_disabled_without_explicit_opt_in(
    monkeypatch,
) -> None:
    monkeypatch.delenv("LANGSMITH_TRACING", raising=False)
    monkeypatch.delenv("LANGCHAIN_TRACING_V2", raising=False)
    monkeypatch.delenv("LANGSMITH_API_KEY", raising=False)
    assert LangSmithTraceProvider.from_environment().enabled is False


def test_noop_trace_provider_is_explicitly_disabled() -> None:
    assert NoopTraceProvider().enabled is False
