"""ToolingSkill: validated in-process tool execution over injected connector adapters."""

from __future__ import annotations

import asyncio
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal, Protocol, cast

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    create_model,
    field_validator,
    model_validator,
)

from naf_sdk.clock import Clock, SystemClock
from naf_sdk.contracts import AgentScope, ToolConnector
from naf_sdk.skills.context import SkillExecutionContext
from naf_sdk.skills.contracts import (
    Skill,
    SkillInput,
    SkillMetadata,
    SkillOutput,
    SkillValidationError,
    SkillValidationIssue,
)
from naf_sdk.skills.execution import SkillDependencyUnavailableError, SkillPolicyViolationError
from naf_sdk.skills.policy_skill import PolicySkill, PolicySkillInput

_ALLOWED_SCHEMA_KEYS = {
    "type",
    "properties",
    "required",
    "additionalProperties",
    "items",
    "enum",
    "const",
    "minimum",
    "maximum",
    "minLength",
    "maxLength",
    "minItems",
    "maxItems",
    "pattern",
    "title",
    "description",
}
_JSON_TYPES = {"object", "string", "integer", "number", "boolean", "array"}


def _schema_annotation(schema: Mapping[str, object], model_name: str) -> Any:
    """Compile the supported strict JSON Schema subset to a frozen Pydantic type."""

    unsupported = set(schema) - _ALLOWED_SCHEMA_KEYS
    if unsupported:
        raise ValueError(f"Unsupported JSON Schema keywords: {', '.join(sorted(unsupported))}.")
    enum_values = schema.get("enum")
    if enum_values is not None:
        if not isinstance(enum_values, list) or not enum_values:
            raise ValueError("JSON Schema enum must be a non-empty array.")
        if any(isinstance(value, (dict, list)) for value in enum_values):
            raise ValueError("Object and array enum values are not supported.")
        literal_factory = cast(Any, Literal)
        return literal_factory[tuple(enum_values)]
    if "const" in schema:
        if isinstance(schema["const"], (dict, list)):
            raise ValueError("Object and array const values are not supported.")
        literal_factory = cast(Any, Literal)
        return literal_factory[(schema["const"],)]

    json_type = schema.get("type")
    if json_type == "object":
        return _schema_model(schema, model_name)
    if json_type == "array":
        items = schema.get("items")
        if not isinstance(items, Mapping):
            raise ValueError("Array schemas require an object-valued items schema.")
        return list[_schema_annotation(items, f"{model_name}Item")]
    type_map: dict[str, type] = {
        "string": str,
        "integer": int,
        "number": float,
        "boolean": bool,
    }
    if not isinstance(json_type, str) or json_type not in type_map:
        raise ValueError(f"Unsupported JSON Schema type: {json_type!r}.")
    return type_map[json_type]


def _field_constraints(schema: Mapping[str, object]) -> dict[str, Any]:
    constraints: dict[str, Any] = {}
    for source, target in (
        ("minLength", "min_length"),
        ("maxLength", "max_length"),
        ("minItems", "min_length"),
        ("maxItems", "max_length"),
        ("minimum", "ge"),
        ("maximum", "le"),
        ("pattern", "pattern"),
    ):
        if source in schema:
            constraints[target] = schema[source]
    return constraints


def _schema_model(schema: Mapping[str, object], model_name: str) -> type[BaseModel]:
    """Build a strict object model; additional properties are always forbidden."""

    if schema.get("type") != "object" or schema.get("additionalProperties") is not False:
        raise ValueError("Tool object schemas must set type=object and additionalProperties=false.")
    properties = schema.get("properties")
    required = schema.get("required", [])
    if not isinstance(properties, Mapping) or not isinstance(required, list):
        raise ValueError("Tool object schemas require properties and a required array.")
    if any(not isinstance(key, str) for key in properties):
        raise ValueError("Tool schema property names must be strings.")
    if any(not isinstance(key, str) or key not in properties for key in required):
        raise ValueError("Tool schema required fields must exist in properties.")

    fields: dict[str, Any] = {}
    required_names = {key for key in required if isinstance(key, str)}
    for name, child_schema in properties.items():
        if not isinstance(name, str):
            raise ValueError("Tool schema property names must be strings.")
        if not isinstance(child_schema, Mapping):
            raise ValueError(f"Schema for property {name!r} must be an object.")
        annotation = _schema_annotation(child_schema, f"{model_name}{name.title()}")
        default: Any = ... if name in required_names else None
        if name not in required_names:
            annotation = annotation | None
        fields[name] = (annotation, Field(default=default, **_field_constraints(child_schema)))
    return create_model(
        model_name,
        __config__=ConfigDict(extra="forbid", frozen=True, strict=True),
        **fields,
    )


def _validate_json_object(
    schema: Mapping[str, object],
    payload: Mapping[str, object],
    *,
    direction: Literal["input", "output"],
) -> dict[str, object]:
    model = _schema_model(schema, f"Tool{direction.title()}Payload")
    try:
        validated = model.model_validate(dict(payload), strict=True)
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
    return validated.model_dump(mode="json")


class ToolSpec(BaseModel):
    """Versioned local tool contract using a strict, documented JSON Schema subset."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    id: str
    version: str = "1.0.0"
    connector_id: str
    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    capability: str = Field(min_length=1)
    input_schema: dict[str, object]
    output_schema: dict[str, object]
    side_effect: bool = False
    external_egress: bool = False
    idempotent: bool = False
    requires_idempotency_key: bool = False
    timeout_seconds: float = Field(default=30.0, gt=0.0, le=300.0)

    @field_validator("version")
    @classmethod
    def validate_version(cls, value: str) -> str:
        if not re.fullmatch(
            r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?$", value
        ):
            raise ValueError("Tool spec version must follow semantic versioning.")
        return value

    @field_validator("id", "connector_id")
    @classmethod
    def validate_identifier(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*", value):
            raise ValueError("Tool and connector ids must be stable lowercase identifiers.")
        return value

    @model_validator(mode="after")
    def validate_schemas(self) -> ToolSpec:
        _schema_model(self.input_schema, "ToolInput")
        _schema_model(self.output_schema, "ToolOutput")
        if self.requires_idempotency_key and not self.side_effect:
            raise ValueError("Idempotency keys are required only for side-effecting tools.")
        return self

    def validate_input(self, arguments: Mapping[str, object]) -> dict[str, object]:
        return _validate_json_object(self.input_schema, arguments, direction="input")

    def validate_output(self, result: Mapping[str, object]) -> dict[str, object]:
        return _validate_json_object(self.output_schema, result, direction="output")


class ToolAdapter(Protocol):
    """Local in-process adapter; no MCP or remote transport is part of this contract."""

    async def invoke(
        self,
        context: SkillExecutionContext,
        arguments: dict[str, object],
        *,
        idempotency_key: str | None,
    ) -> dict[str, object]: ...


class ConnectorDescriptor(Protocol):
    @property
    def connector(self) -> ToolConnector: ...

    @property
    def implementation_status(self) -> str: ...


class ConnectorCatalog(Protocol):
    """Read-only connector catalog compatible with naf_connectors.ConnectorRegistry."""

    def get(self, connector_id: str) -> ConnectorDescriptor | None: ...


@dataclass(frozen=True, slots=True)
class RegisteredTool:
    spec: ToolSpec
    adapter: ToolAdapter


class ToolRegistry(Protocol):
    def get(self, tool_id: str) -> RegisteredTool | None: ...


class LocalToolRegistry:
    """In-process tool registry backed by the existing connector catalog."""

    def __init__(self, connector_catalog: ConnectorCatalog) -> None:
        if connector_catalog is None:
            raise TypeError("LocalToolRegistry requires the connector catalog.")
        self._connector_catalog = connector_catalog
        self._tools: dict[str, RegisteredTool] = {}

    def register(self, spec: ToolSpec, adapter: ToolAdapter) -> None:
        if spec.id in self._tools:
            raise ValueError("Tool id is already registered.")
        connector = self._connector_catalog.get(spec.connector_id)
        if connector is None or connector.implementation_status != "implemented":
            raise ValueError("Tool connector must exist and have an implemented local adapter.")
        if spec.capability not in connector.connector.capabilities:
            raise ValueError("Tool capability is not declared by its connector.")
        self._tools[spec.id] = RegisteredTool(spec=spec, adapter=adapter)

    def get(self, tool_id: str) -> RegisteredTool | None:
        return self._tools.get(tool_id)


class ToolingSkillInput(SkillInput):
    """Typed request for one locally registered tool."""

    tool_id: str = Field(min_length=1, max_length=160)
    arguments: dict[str, object] = Field(default_factory=dict)
    idempotency_key: str | None = Field(default=None, min_length=1, max_length=256)
    agent_scope: AgentScope = AgentScope.SHARED
    estimated_cost_usd: float = Field(default=0.0, ge=0.0, allow_inf_nan=False)
    estimated_usage_units: int = Field(default=0, ge=0)


class ToolingSkillOutput(SkillOutput):
    """Validated local tool result without internal adapter/transport metadata."""

    tool_id: str
    connector_id: str
    result: dict[str, object]
    duration_ms: float = Field(ge=0.0)
    idempotent: bool


class ToolingSkill(Skill[ToolingSkillInput, ToolingSkillOutput]):
    """Validate, authorize and invoke local tools under the shared skill contract."""

    input_schema = ToolingSkillInput
    output_schema = ToolingSkillOutput

    def __init__(
        self,
        registry: ToolRegistry,
        *,
        policy_skill: PolicySkill | None = None,
        clock: Clock | None = None,
    ) -> None:
        if registry is None:
            raise TypeError("ToolingSkill requires an injected ToolRegistry.")
        super().__init__(
            SkillMetadata(
                id="tooling",
                version="1.0.0",
                name="Tooling",
                description=(
                    "Validates and invokes registered local tools through shared policy gates."
                ),
                capabilities=("tool.validate", "tool.invoke"),
            )
        )
        self._registry = registry
        self._policy_skill = policy_skill
        self._clock = clock or SystemClock()

    async def execute(
        self,
        context: SkillExecutionContext,
        payload: ToolingSkillInput,
    ) -> ToolingSkillOutput:
        registered = self._registry.get(payload.tool_id)
        if registered is None:
            raise SkillDependencyUnavailableError(f"tool:{payload.tool_id}")
        spec = registered.spec
        arguments = spec.validate_input(payload.arguments)
        if spec.requires_idempotency_key and payload.idempotency_key is None:
            raise SkillValidationError(
                direction="input",
                issues=(
                    SkillValidationIssue(
                        location=("idempotency_key",),
                        code="missing_idempotency_key",
                    ),
                ),
            )
        await self._authorize(context, payload, spec)
        started = self._clock.monotonic()
        async with asyncio.timeout(spec.timeout_seconds):
            result = await registered.adapter.invoke(
                context,
                arguments,
                idempotency_key=payload.idempotency_key,
            )
        if not isinstance(result, Mapping):
            raise SkillValidationError(
                direction="output",
                issues=(SkillValidationIssue(location=(), code="object_required"),),
            )
        validated_result = spec.validate_output(result)
        duration_ms = (self._clock.monotonic() - started) * 1000
        return ToolingSkillOutput(
            tool_id=spec.id,
            connector_id=spec.connector_id,
            result=validated_result,
            duration_ms=duration_ms,
            idempotent=spec.idempotent,
        )

    async def _authorize(
        self,
        context: SkillExecutionContext,
        payload: ToolingSkillInput,
        spec: ToolSpec,
    ) -> None:
        if not spec.side_effect and not spec.external_egress:
            return
        if self._policy_skill is None:
            raise SkillPolicyViolationError("tooling", "policy_hook_not_configured")
        if spec.side_effect:
            await self._policy_skill.execute(
                context,
                PolicySkillInput(
                    operation="tool.execute",
                    capability=spec.capability,
                    agent_scope=payload.agent_scope,
                    estimated_cost_usd=payload.estimated_cost_usd,
                    estimated_usage_units=payload.estimated_usage_units,
                ),
            )
        if spec.external_egress:
            await self._policy_skill.execute(
                context,
                PolicySkillInput(
                    operation="egress.request",
                    connector_id=spec.connector_id,
                    agent_scope=payload.agent_scope,
                    estimated_cost_usd=payload.estimated_cost_usd,
                    estimated_usage_units=payload.estimated_usage_units,
                ),
            )
