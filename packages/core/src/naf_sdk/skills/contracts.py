"""Shared declarative contracts and strict payload validation for NAF SDK skills."""

from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from naf_sdk.skills.context import SkillExecutionContext

from naf_sdk.skills.context import SkillExecutionContext


class SkillInput(BaseModel):
    """Strict, immutable base class for skill input schemas."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        revalidate_instances="always",
        allow_inf_nan=False,
    )


class SkillOutput(BaseModel):
    """Strict, immutable base class for skill output schemas."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        revalidate_instances="always",
        allow_inf_nan=False,
    )


@dataclass(frozen=True)
class SkillValidationIssue:
    """Safe, structured validation detail without rejected input values."""

    location: tuple[str | int, ...]
    code: str
    message: str = "Invalid value."


class SkillValidationError(ValueError):
    """Validation failure that never includes rejected payload values."""

    def __init__(
        self,
        *,
        direction: Literal["input", "output"],
        issues: tuple[SkillValidationIssue, ...],
    ) -> None:
        self.direction = direction
        self.issues = issues
        super().__init__(f"Skill {direction} validation failed ({len(issues)} issue(s)).")


def _validate_payload[PayloadT: BaseModel](
    schema: type[PayloadT],
    payload: object,
    *,
    direction: Literal["input", "output"],
) -> PayloadT:
    candidate = payload.model_dump(mode="python") if isinstance(payload, BaseModel) else payload
    try:
        return schema.model_validate(candidate, strict=True)
    except ValidationError as exc:
        issues = tuple(
            SkillValidationIssue(
                location=tuple(
                    part if isinstance(part, (str, int)) else str(part) for part in error["loc"]
                ),
                code=str(error["type"]),
            )
            for error in exc.errors(
                include_url=False,
                include_context=False,
                include_input=False,
            )
        )
        raise SkillValidationError(direction=direction, issues=issues) from None


def validate_skill_input[InputModelT: SkillInput](
    schema: type[InputModelT],
    payload: object,
) -> InputModelT:
    """Validate input before typed policy checks and before skill side effects.

    A caller may inspect a separately sanitized raw envelope before this step.
    Typed policy evaluation and execution must use the returned validated model.
    """

    return _validate_payload(schema, payload, direction="input")


def validate_skill_output[OutputModelT: SkillOutput](
    schema: type[OutputModelT],
    payload: object,
) -> OutputModelT:
    """Validate output before post-execution policy checks or publication."""

    return _validate_payload(schema, payload, direction="output")


def serialize_skill_payload(payload: SkillInput | SkillOutput) -> str:
    """Return deterministic compact JSON for a validated skill payload.

    Object keys are sorted recursively, defaults are included, and non-finite
    numbers are rejected by the strict payload model configuration.
    """

    direction: Literal["input", "output"] = "input" if isinstance(payload, SkillInput) else "output"
    validated = _validate_payload(type(payload), payload, direction=direction)
    return json.dumps(
        validated.model_dump(mode="json", by_alias=True, exclude_none=False),
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    )


class SkillMetadata(BaseModel):
    """Immutable, versioned identity and declared capabilities."""

    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)

    id: str = Field(description="Stable machine identifier.")
    version: str = Field(description="Semantic version.")
    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    capabilities: tuple[str, ...] = ()

    @field_validator("id")
    @classmethod
    def validate_id(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*", value):
            raise ValueError("Skill id must be a stable lowercase identifier.")
        return value

    @field_validator("version")
    @classmethod
    def validate_version(cls, value: str) -> str:
        pattern = (
            r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
            r"(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$"
        )
        if not re.fullmatch(pattern, value):
            raise ValueError("Skill version must follow semantic versioning.")
        return value

    @field_validator("capabilities")
    @classmethod
    def validate_capabilities(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        normalized = tuple(item.strip() for item in value)
        if any(not item for item in normalized) or len(set(normalized)) != len(normalized):
            raise ValueError("Capabilities must be non-empty and unique.")
        return normalized


class Skill[InputModelT: SkillInput, OutputModelT: SkillOutput](ABC):
    """Common asynchronous skill interface with explicit schema validation.

    The invoker validates input before typed policy evaluation and execution,
    then validates output before post-policy checks or publication. The runner
    contract is async-only; synchronous implementations require an adapter.
    """

    metadata: SkillMetadata
    input_schema: type[InputModelT]
    output_schema: type[OutputModelT]

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        input_schema = getattr(cls, "input_schema", None)
        output_schema = getattr(cls, "output_schema", None)
        if not isinstance(input_schema, type) or not issubclass(input_schema, SkillInput):
            raise TypeError(
                "Skill subclasses must declare input_schema inheriting from SkillInput."
            )
        if not isinstance(output_schema, type) or not issubclass(output_schema, SkillOutput):
            raise TypeError(
                "Skill subclasses must declare output_schema inheriting from SkillOutput."
            )

    def __init__(self, metadata: SkillMetadata) -> None:
        self.metadata = metadata

    def validate_input(self, payload: object) -> InputModelT:
        """Return the validated input model for policy evaluation and execution."""

        return validate_skill_input(self.input_schema, payload)

    def validate_output(self, payload: object) -> OutputModelT:
        """Return the validated output model before it leaves the skill boundary."""

        return validate_skill_output(self.output_schema, payload)

    @abstractmethod
    async def execute(
        self,
        context: SkillExecutionContext,
        payload: InputModelT,
    ) -> OutputModelT:
        """Execute one operation using already validated input."""
