"""Typed skill outcomes, safe errors, mandatory policy hooks and invoker."""

from __future__ import annotations

import asyncio
import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from naf_sdk.clock import Clock, SystemClock
from enum import StrEnum
from typing import Any, Protocol

from naf_sdk.contracts.models import WorkflowRunStatus
from naf_sdk.skills.context import SkillExecutionContext, _freeze_json_value, _thaw_json_value
from naf_sdk.skills.contracts import (
    Skill,
    SkillInput,
    SkillOutput,
    SkillValidationError,
    serialize_skill_payload,
)


class SkillErrorCode(StrEnum):
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"
    POLICY_VIOLATION = "policy_violation"
    VALIDATION = "validation"
    DEPENDENCY_UNAVAILABLE = "dependency_unavailable"
    EXECUTION = "execution"


class SkillPolicyViolationError(Exception):
    """Safe policy-denial signal; details contain identifiers, never payloads."""

    def __init__(self, policy_id: str, rule_id: str) -> None:
        if not policy_id.strip() or not rule_id.strip():
            raise ValueError("Policy and rule identifiers must be non-empty.")
        self.policy_id = policy_id
        self.rule_id = rule_id
        super().__init__("Skill execution denied by policy.")


class SkillDependencyUnavailableError(Exception):
    """Safe signal for a dependency that is temporarily unavailable."""

    def __init__(self, dependency: str) -> None:
        if not dependency.strip():
            raise ValueError("Dependency identifier must be non-empty.")
        self.dependency = dependency
        super().__init__("A required skill dependency is unavailable.")


@dataclass(frozen=True, slots=True)
class SkillError:
    """Externally safe error envelope with an internal-only original cause."""

    code: SkillErrorCode
    message: str
    retryable: bool
    correlation_id: str | None = None
    details: Mapping[str, object] = field(default_factory=dict)
    cause: BaseException | None = field(default=None, repr=False, compare=False)

    def __post_init__(self) -> None:
        if not self.message.strip():
            raise ValueError("SkillError message must be non-empty.")
        frozen_details = _freeze_json_value(self.details)
        if not isinstance(frozen_details, Mapping):
            raise TypeError("SkillError details must be a mapping.")
        object.__setattr__(self, "details", frozen_details)

    @classmethod
    def from_exception(
        cls,
        error: BaseException,
        *,
        correlation_id: str | None = None,
    ) -> SkillError:
        if isinstance(error, asyncio.CancelledError):
            return cls(
                code=SkillErrorCode.CANCELLED,
                message="Skill execution was cancelled.",
                retryable=False,
                correlation_id=correlation_id,
                cause=error,
            )
        if isinstance(error, TimeoutError):
            return cls(
                code=SkillErrorCode.TIMEOUT,
                message="Skill execution exceeded its deadline.",
                retryable=True,
                correlation_id=correlation_id,
                cause=error,
            )
        if isinstance(error, SkillPolicyViolationError):
            return cls(
                code=SkillErrorCode.POLICY_VIOLATION,
                message="Skill execution was blocked by policy.",
                retryable=False,
                correlation_id=correlation_id,
                details={"policy_id": error.policy_id, "rule_id": error.rule_id},
                cause=error,
            )
        if isinstance(error, SkillValidationError):
            return cls(
                code=SkillErrorCode.VALIDATION,
                message="Skill input or output validation failed.",
                retryable=False,
                correlation_id=correlation_id,
                details={
                    "direction": error.direction,
                    "issues": [
                        {"location": list(issue.location), "code": issue.code}
                        for issue in error.issues
                    ],
                },
                cause=error,
            )
        if isinstance(error, SkillDependencyUnavailableError):
            return cls(
                code=SkillErrorCode.DEPENDENCY_UNAVAILABLE,
                message="A required skill dependency is unavailable.",
                retryable=True,
                correlation_id=correlation_id,
                details={"dependency": error.dependency},
                cause=error,
            )
        return cls(
            code=SkillErrorCode.EXECUTION,
            message="Skill execution failed.",
            retryable=False,
            correlation_id=correlation_id,
            cause=error,
        )

    def to_dict(self) -> dict[str, object]:
        """Serialize only safe fields; cause/traceback are never externalized."""

        return {
            "code": self.code.value,
            "message": self.message,
            "retryable": self.retryable,
            "correlation_id": self.correlation_id,
            "details": _thaw_json_value(self.details),
        }


@dataclass(frozen=True, slots=True)
class SkillResult[OutputModelT: SkillOutput]:
    """Terminal or in-flight skill state aligned with WorkflowRunStatus."""

    status: WorkflowRunStatus
    output: OutputModelT | None = None
    error: SkillError | None = None

    def __post_init__(self) -> None:
        if self.status == WorkflowRunStatus.SUCCEEDED:
            if self.output is None or self.error is not None:
                raise ValueError("Succeeded results require output and must not contain an error.")
        elif self.status in {
            WorkflowRunStatus.FAILED,
            WorkflowRunStatus.BLOCKED,
            WorkflowRunStatus.CANCELLED,
        }:
            if self.error is None or self.output is not None:
                raise ValueError("Failed, blocked and cancelled results require only an error.")
        elif self.output is not None or self.error is not None:
            raise ValueError("Pending and running results must not contain output or error.")

    @classmethod
    def succeeded(cls, output: OutputModelT) -> SkillResult[OutputModelT]:
        return cls(status=WorkflowRunStatus.SUCCEEDED, output=output)

    @classmethod
    def failed(cls, error: SkillError) -> SkillResult[OutputModelT]:
        return cls(status=WorkflowRunStatus.FAILED, error=error)

    @classmethod
    def blocked(cls, error: SkillError) -> SkillResult[OutputModelT]:
        return cls(status=WorkflowRunStatus.BLOCKED, error=error)

    @classmethod
    def cancelled(cls, error: SkillError) -> SkillResult[OutputModelT]:
        return cls(status=WorkflowRunStatus.CANCELLED, error=error)

    @property
    def workflow_status(self) -> str:
        return self.status.value

    def to_dict(self) -> dict[str, object]:
        output = (
            json.loads(serialize_skill_payload(self.output)) if self.output is not None else None
        )
        return {
            "status": self.status.value,
            "output": output,
            "error": self.error.to_dict() if self.error is not None else None,
        }


class SkillPolicyHooks(Protocol):
    """Required policy surface; implementations must not silently allow by default."""

    async def inspect_request(
        self,
        context: SkillExecutionContext,
        skill: Skill[Any, Any],
        raw_payload: object,
    ) -> None:
        """Inspect a sanitized raw envelope before schema validation."""

    async def before_execute(
        self,
        context: SkillExecutionContext,
        skill: Skill[Any, Any],
        payload: SkillInput,
    ) -> None:
        """Authorize typed input before any skill side effect."""

    async def after_execute(
        self,
        context: SkillExecutionContext,
        skill: Skill[Any, Any],
        output: SkillOutput,
    ) -> None:
        """Apply post-execution policy to validated output before publication."""


class SkillInvoker:
    """Single-skill boundary enforcing validation and injected policy hooks."""

    def __init__(self, policy_hooks: SkillPolicyHooks, *, clock: Clock | None = None) -> None:
        if policy_hooks is None:
            raise TypeError("SkillInvoker requires an explicit policy_hooks implementation.")
        self._policy_hooks = policy_hooks
        self._clock = clock or SystemClock()

    async def invoke[InputModelT: SkillInput, OutputModelT: SkillOutput](
        self,
        skill: Skill[InputModelT, OutputModelT],
        context: SkillExecutionContext,
        payload: object,
    ) -> SkillResult[OutputModelT]:
        correlation_id = context.correlation_id
        try:
            if context.deadline_at is None:
                output = await self._run(skill, context, payload)
            else:
                remaining = (context.deadline_at - self._clock.now()).total_seconds()
                if remaining <= 0:
                    raise TimeoutError
                async with asyncio.timeout(remaining):
                    output = await self._run(skill, context, payload)
            return SkillResult.succeeded(output)
        except asyncio.CancelledError as exc:
            return SkillResult.cancelled(
                SkillError.from_exception(exc, correlation_id=correlation_id)
            )
        except Exception as exc:
            error = SkillError.from_exception(exc, correlation_id=correlation_id)
            if error.code == SkillErrorCode.POLICY_VIOLATION:
                return SkillResult.blocked(error)
            return SkillResult.failed(error)

    async def _run[InputModelT: SkillInput, OutputModelT: SkillOutput](
        self,
        skill: Skill[InputModelT, OutputModelT],
        context: SkillExecutionContext,
        raw_payload: object,
    ) -> OutputModelT:
        await self._policy_hooks.inspect_request(context, skill, raw_payload)
        validated_input = skill.validate_input(raw_payload)
        await self._policy_hooks.before_execute(context, skill, validated_input)
        raw_output = await skill.execute(context, validated_input)
        validated_output = skill.validate_output(raw_output)
        await self._policy_hooks.after_execute(context, skill, validated_output)
        return validated_output
