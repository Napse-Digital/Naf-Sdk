"""Shared declarative contracts for NAF SDK skills."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, field_validator

InputModelT = TypeVar("InputModelT", bound=BaseModel)
OutputModelT = TypeVar("OutputModelT", bound=BaseModel)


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
            r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$"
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


class Skill(ABC, Generic[InputModelT, OutputModelT]):
    """Common asynchronous skill interface.

    The runner contract is async-only. Synchronous implementations require an
    explicit adapter; sync and async skills are not mixed implicitly.
    """

    metadata: SkillMetadata
    input_schema: type[InputModelT]
    output_schema: type[OutputModelT]

    def __init__(self, metadata: SkillMetadata) -> None:
        self.metadata = metadata

    @abstractmethod
    async def execute(self, context: Mapping[str, object], payload: InputModelT) -> OutputModelT:
        """Execute one operation and return its typed output."""
