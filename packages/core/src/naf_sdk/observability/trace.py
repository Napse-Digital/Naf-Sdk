"""Trace provider contracts for LangGraph runtime observability.

Responsibility: define a small provider-neutral surface so Langfuse remains
preserved and LangSmith can be added after formal Notion/Linear state-sync.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class TraceSpan:
    """A framework trace event that can be sent to any tracing provider."""

    name: str
    attributes: dict[str, object] = field(default_factory=dict)
    parent_id: str | None = None


class TraceProvider(Protocol):
    """Vendor-neutral tracing contract for runtime and agents."""

    def start_span(self, span: TraceSpan) -> str: ...

    def end_span(self, span_id: str, output: dict[str, object] | None = None) -> None: ...

    def record_event(self, name: str, payload: dict[str, object]) -> None: ...


class NoopTraceProvider:
    """Default trace provider used before Langfuse/LangSmith adapters exist."""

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
