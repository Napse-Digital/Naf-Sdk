"""Vendor-neutral trace contract and opt-in LangSmith implementation."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Protocol, cast
from uuid import UUID, uuid4

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class TraceSpan:
    """A framework trace event that can be sent to any tracing provider."""

    name: str
    attributes: dict[str, object] = field(default_factory=dict)
    parent_id: str | None = None


class TraceProvider(Protocol):
    """Vendor-neutral tracing contract for runtime and agents."""

    enabled: bool

    def start_span(self, span: TraceSpan) -> str: ...

    def end_span(self, span_id: str, output: dict[str, object] | None = None) -> None: ...

    def record_event(self, name: str, payload: dict[str, object]) -> None: ...


class NoopTraceProvider:
    """No-op provider used unless external tracing is explicitly enabled."""

    enabled = False

    def __init__(self) -> None:
        self.events: list[tuple[str, dict[str, object]]] = []

    def start_span(self, span: TraceSpan) -> str:
        span_id = f"noop:{len(self.events)}:{span.name}"
        self.events.append(("span.start", {"id": span_id, **span.attributes}))
        return span_id

    def end_span(self, span_id: str, output: dict[str, object] | None = None) -> None:
        self.events.append(("span.end", {"id": span_id, "output": output or {}}))

    def record_event(self, name: str, payload: dict[str, object]) -> None:
        self.events.append((name, payload))


class LangSmithClient(Protocol):
    """Small subset of the official LangSmith Client API used by this adapter."""

    def create_run(self, **kwargs: object) -> object: ...

    def update_run(self, run_id: UUID, **kwargs: object) -> object: ...


class LangSmithTraceProvider:
    """Send only already-redacted spans to an explicitly configured LangSmith project."""

    enabled = True

    def __init__(self, client: LangSmithClient, project_name: str) -> None:
        if client is None or not project_name.strip():
            raise ValueError("LangSmithTraceProvider requires a client and project name.")
        self._client = client
        self.project_name = project_name

    @classmethod
    def from_environment(cls) -> LangSmithTraceProvider | NoopTraceProvider:
        """Create a provider only when tracing is explicitly enabled and keyed."""

        enabled = os.getenv("LANGSMITH_TRACING", os.getenv("LANGCHAIN_TRACING_V2", "false"))
        if enabled.casefold() not in {"1", "true", "yes", "on"}:
            return NoopTraceProvider()
        api_key = os.getenv("LANGSMITH_API_KEY")
        if not api_key:
            logger.warning("LangSmith tracing enabled but LANGSMITH_API_KEY is missing.")
            return NoopTraceProvider()
        try:
            from langsmith import Client

            client = Client(api_key=api_key, api_url=os.getenv("LANGSMITH_ENDPOINT"))
        except Exception:
            logger.warning("LangSmith client could not be initialized; tracing remains disabled.")
            return NoopTraceProvider()
        project = os.getenv("LANGSMITH_PROJECT") or os.getenv("LANGCHAIN_PROJECT") or "naf-sdk"
        return cls(cast(LangSmithClient, client), project)

    def start_span(self, span: TraceSpan) -> str:
        run_id = uuid4()
        parent_run_id: UUID | None = None
        if span.parent_id is not None:
            try:
                parent_run_id = UUID(span.parent_id)
            except ValueError:
                parent_run_id = None
        self._client.create_run(
            name=span.name,
            run_type="chain",
            inputs=span.attributes,
            run_id=run_id,
            start_time=datetime.now(UTC),
            project_name=self.project_name,
            parent_run_id=parent_run_id,
        )
        return str(run_id)

    def end_span(self, span_id: str, output: dict[str, object] | None = None) -> None:
        self._client.update_run(
            UUID(span_id),
            outputs=output or {},
            end_time=datetime.now(UTC),
        )

    def record_event(self, name: str, payload: dict[str, object]) -> None:
        span_id = self.start_span(TraceSpan(name=name, attributes=payload))
        self.end_span(span_id, {"recorded": True})
