"""Immutable, serializable execution context for one SDK skill step."""

from __future__ import annotations

import math
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType

_ALLOWED_TRACE_KEYS = frozenset(
    {
        "trace_id",
        "span_id",
        "parent_span_id",
        "trace_flags",
        "correlation_id",
        "request_id",
        "attributes",
        "tags",
    }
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


def _freeze_json_value(value: object, active: set[int] | None = None) -> object:
    """Recursively freeze JSON-compatible values and reject cyclic/non-JSON data."""

    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Execution metadata must not contain non-finite numbers.")
        return value

    active_ids = active if active is not None else set()
    if isinstance(value, Mapping):
        identity = id(value)
        if identity in active_ids:
            raise ValueError("Execution metadata must not contain cyclic references.")
        active_ids.add(identity)
        try:
            frozen: dict[str, object] = {}
            for key, nested_value in value.items():
                if not isinstance(key, str):
                    raise TypeError("Execution metadata keys must be strings.")
                lowered_key = key.casefold()
                if any(part in lowered_key for part in _SENSITIVE_KEY_PARTS):
                    raise ValueError("Execution metadata contains a sensitive field name.")
                frozen[key] = _freeze_json_value(nested_value, active_ids)
            return MappingProxyType(frozen)
        finally:
            active_ids.remove(identity)

    if isinstance(value, (list, tuple)):
        identity = id(value)
        if identity in active_ids:
            raise ValueError("Execution metadata must not contain cyclic references.")
        active_ids.add(identity)
        try:
            return tuple(_freeze_json_value(item, active_ids) for item in value)
        finally:
            active_ids.remove(identity)

    raise TypeError("Execution metadata must contain only JSON-compatible values.")


def _thaw_json_value(value: object) -> object:
    """Convert frozen metadata into fresh JSON-compatible containers."""

    if isinstance(value, Mapping):
        return {key: _thaw_json_value(nested) for key, nested in value.items()}
    if isinstance(value, tuple):
        return [_thaw_json_value(item) for item in value]
    return value


@dataclass(frozen=True, slots=True)
class SkillExecutionContext(Mapping[str, object]):
    """Read-only identity/deadline context; executable clients never belong here.

    Trace metadata must already be sanitized. Only known tracing keys are
    accepted, nested containers are deeply frozen, and the Mapping interface
    exposes the same immutable values used by the typed skill contract.
    """

    tenant_id: str
    workflow_id: str
    run_id: str
    step_id: str
    session_id: str | None = None
    user_id: str | None = None
    deadline_at: datetime | None = None
    attempt: int = 1
    trace_metadata: Mapping[str, object] = field(default_factory=dict)
    _mapping: Mapping[str, object] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        self._validate_identity()
        self._validate_deadline()
        frozen_metadata = self._validated_trace_metadata()
        object.__setattr__(self, "trace_metadata", frozen_metadata)
        object.__setattr__(self, "_mapping", self._build_mapping(frozen_metadata))

    def _validate_identity(self) -> None:
        for field_name in ("tenant_id", "workflow_id", "run_id", "step_id"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} must be a non-empty string.")
        for field_name in ("session_id", "user_id"):
            value = getattr(self, field_name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{field_name} must be None or a non-empty string.")
        if type(self.attempt) is not int or self.attempt < 1:
            raise ValueError("attempt must be a positive integer.")

    def _validate_deadline(self) -> None:
        if self.deadline_at is None:
            return
        if not isinstance(self.deadline_at, datetime):
            raise TypeError("deadline_at must be a datetime or None.")
        if self.deadline_at.tzinfo is None or self.deadline_at.utcoffset() is None:
            raise ValueError("deadline_at must be timezone-aware.")

    def _validated_trace_metadata(self) -> Mapping[str, object]:
        if not isinstance(self.trace_metadata, Mapping):
            raise TypeError("trace_metadata must be a mapping.")
        unknown_keys = set(self.trace_metadata) - _ALLOWED_TRACE_KEYS
        if unknown_keys:
            raise ValueError("trace_metadata contains unsupported fields.")
        frozen_metadata = _freeze_json_value(self.trace_metadata)
        if not isinstance(frozen_metadata, Mapping):
            raise TypeError("trace_metadata must be a mapping.")
        for key in ("trace_id", "span_id", "parent_span_id", "correlation_id", "request_id"):
            value = frozen_metadata.get(key)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"trace_metadata.{key} must be a non-empty string.")
        return frozen_metadata

    def _build_mapping(self, frozen_metadata: Mapping[str, object]) -> Mapping[str, object]:
        return MappingProxyType(
            {
                "tenant_id": self.tenant_id,
                "workflow_id": self.workflow_id,
                "run_id": self.run_id,
                "step_id": self.step_id,
                "session_id": self.session_id,
                "user_id": self.user_id,
                "deadline_at": self.deadline_at,
                "attempt": self.attempt,
                "trace_metadata": frozen_metadata,
            }
        )

    def __getitem__(self, key: str) -> object:
        return self._mapping[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self._mapping)

    def __len__(self) -> int:
        return len(self._mapping)

    @property
    def correlation_id(self) -> str | None:
        value = self.trace_metadata.get("correlation_id")
        return value if isinstance(value, str) else None

    def to_dict(self) -> dict[str, object]:
        """Return a detached JSON-compatible representation."""

        return {
            "tenant_id": self.tenant_id,
            "workflow_id": self.workflow_id,
            "run_id": self.run_id,
            "step_id": self.step_id,
            "session_id": self.session_id,
            "user_id": self.user_id,
            "deadline_at": self.deadline_at.isoformat() if self.deadline_at else None,
            "attempt": self.attempt,
            "trace_metadata": _thaw_json_value(self.trace_metadata),
        }
