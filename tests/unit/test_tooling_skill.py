"""ToolingSkill tests using in-process adapters and connector catalog fakes."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

import pytest
from naf_sdk.contracts import ToolConnector, ToolConnectorStatus
from naf_sdk.skills import (
    LocalToolRegistry,
    PolicyConfiguration,
    PolicySkill,
    SkillExecutionContext,
    SkillPolicyViolationError,
    ToolingSkill,
    ToolingSkillInput,
    ToolSpec,
)
from naf_sdk.skills.contracts import SkillValidationError
from naf_sdk.skills.execution import SkillDependencyUnavailableError


@dataclass(frozen=True)
class FakeConnectorDefinition:
    connector: ToolConnector
    implementation_status: str = "implemented"


class FakeConnectorCatalog:
    def __init__(
        self,
        *,
        status: str = "implemented",
        capabilities: tuple[str, ...] = ("tool.read", "tool.write"),
    ):
        self.definition = FakeConnectorDefinition(
            connector=ToolConnector(
                id="local-demo",
                name="Local Demo",
                status=ToolConnectorStatus.CONNECTED,
                capabilities=capabilities,
            ),
            implementation_status=status,
        )

    def get(self, connector_id: str):
        return self.definition if connector_id == "local-demo" else None


class EchoAdapter:
    def __init__(self) -> None:
        self.calls: list[tuple[dict[str, object], str | None]] = []

    async def invoke(self, context, arguments, *, idempotency_key):
        self.calls.append((arguments, idempotency_key))
        return {"result": arguments["text"]}


class SlowAdapter:
    async def invoke(
        self,
        context: SkillExecutionContext,
        arguments: dict[str, object],
        *,
        idempotency_key: str | None,
    ) -> dict[str, object]:
        await asyncio.sleep(0.1)
        return {"result": "late"}


def _context() -> SkillExecutionContext:
    return SkillExecutionContext(
        tenant_id="tenant-a",
        workflow_id="workflow-a",
        run_id="run-a",
        step_id="tooling",
    )


def _schema(*, output: bool = False) -> dict[str, object]:
    if output:
        return {
            "type": "object",
            "properties": {"result": {"type": "string", "minLength": 1}},
            "required": ["result"],
            "additionalProperties": False,
        }
    return {
        "type": "object",
        "properties": {"text": {"type": "string", "minLength": 1, "maxLength": 80}},
        "required": ["text"],
        "additionalProperties": False,
    }


def _spec(**overrides) -> ToolSpec:
    values = {
        "id": "echo",
        "connector_id": "local-demo",
        "name": "Echo",
        "description": "Returns the supplied text.",
        "capability": "tool.read",
        "input_schema": _schema(),
        "output_schema": _schema(output=True),
    }
    values.update(overrides)
    return ToolSpec(**values)


def _registry(
    adapter=None, *, status: str = "implemented"
) -> tuple[LocalToolRegistry, EchoAdapter]:
    registry = LocalToolRegistry(FakeConnectorCatalog(status=status))
    selected = adapter or EchoAdapter()
    registry.register(_spec(), selected)
    return registry, selected


class StaticPolicyProvider:
    def __init__(self, configuration: PolicyConfiguration) -> None:
        self.configuration = configuration

    def get_policy(self, context, agent_scope):
        return self.configuration


@pytest.mark.asyncio
async def test_tooling_invokes_only_a_registered_local_adapter_and_validates_result() -> None:
    registry, adapter = _registry()
    skill = ToolingSkill(registry)
    result = await skill.execute(
        _context(),
        ToolingSkillInput(tool_id="echo", arguments={"text": "hello"}),
    )

    assert result.result == {"result": "hello"}
    assert result.connector_id == "local-demo"
    assert result.duration_ms >= 0
    assert result.idempotent is False
    assert adapter.calls == [({"text": "hello"}, None)]


@pytest.mark.asyncio
async def test_tooling_rejects_unknown_tool_and_unimplemented_connector() -> None:
    registry = LocalToolRegistry(FakeConnectorCatalog())
    skill = ToolingSkill(registry)
    with pytest.raises(SkillDependencyUnavailableError):
        await skill.execute(_context(), ToolingSkillInput(tool_id="missing"))

    unimplemented = LocalToolRegistry(FakeConnectorCatalog(status="planned_adapter"))
    with pytest.raises(ValueError):
        unimplemented.register(_spec(), EchoAdapter())


@pytest.mark.asyncio
async def test_tooling_validates_input_before_adapter_invocation() -> None:
    registry, adapter = _registry()
    skill = ToolingSkill(registry)
    with pytest.raises(SkillValidationError):
        await skill.execute(
            _context(),
            ToolingSkillInput(tool_id="echo", arguments={"text": "", "unexpected": "value"}),
        )
    assert adapter.calls == []


@pytest.mark.asyncio
async def test_tooling_validates_output_schema() -> None:
    class InvalidAdapter:
        async def invoke(self, context, arguments, *, idempotency_key):
            return {"wrong": "shape"}

    registry, _ = _registry(InvalidAdapter())
    skill = ToolingSkill(registry)
    with pytest.raises(SkillValidationError):
        await skill.execute(
            _context(),
            ToolingSkillInput(tool_id="echo", arguments={"text": "hello"}),
        )


@pytest.mark.asyncio
async def test_side_effect_tool_fails_closed_without_policy_skill() -> None:
    registry = LocalToolRegistry(FakeConnectorCatalog())
    registry.register(_spec(side_effect=True, capability="tool.write"), EchoAdapter())
    skill = ToolingSkill(registry)
    with pytest.raises(SkillPolicyViolationError) as error:
        await skill.execute(
            _context(),
            ToolingSkillInput(tool_id="echo", arguments={"text": "write"}),
        )
    assert error.value.rule_id == "policy_hook_not_configured"


@pytest.mark.asyncio
async def test_side_effect_tool_uses_existing_policy_skill_before_invocation() -> None:
    configuration = PolicyConfiguration(
        version="tool-test-v1",
        allowed_capabilities=frozenset({"tool.write"}),
        max_cost_usd=1.0,
        max_usage_units=100,
    )
    policy = PolicySkill(StaticPolicyProvider(configuration))
    registry = LocalToolRegistry(FakeConnectorCatalog())
    adapter = EchoAdapter()
    registry.register(_spec(side_effect=True, capability="tool.write"), adapter)
    skill = ToolingSkill(registry, policy_skill=policy)
    result = await skill.execute(
        _context(),
        ToolingSkillInput(
            tool_id="echo",
            arguments={"text": "write"},
            estimated_cost_usd=0.2,
            estimated_usage_units=10,
        ),
    )
    assert result.result == {"result": "write"}
    assert len(adapter.calls) == 1


@pytest.mark.asyncio
async def test_policy_denial_prevents_side_effect_adapter_invocation() -> None:
    configuration = PolicyConfiguration(version="tool-test-v1", allowed_capabilities=frozenset())
    policy = PolicySkill(StaticPolicyProvider(configuration))
    registry = LocalToolRegistry(FakeConnectorCatalog())
    adapter = EchoAdapter()
    registry.register(_spec(side_effect=True, capability="tool.write"), adapter)
    skill = ToolingSkill(registry, policy_skill=policy)
    with pytest.raises(SkillPolicyViolationError):
        await skill.execute(
            _context(),
            ToolingSkillInput(tool_id="echo", arguments={"text": "write"}),
        )
    assert adapter.calls == []


@pytest.mark.asyncio
async def test_external_egress_requires_the_existing_policy_skill() -> None:
    configuration = PolicyConfiguration(
        version="tool-test-v1",
        allowed_connectors=frozenset(),
        outbound_enabled=False,
    )
    policy = PolicySkill(StaticPolicyProvider(configuration))
    registry = LocalToolRegistry(FakeConnectorCatalog())
    registry.register(_spec(external_egress=True), EchoAdapter())
    skill = ToolingSkill(registry, policy_skill=policy)
    with pytest.raises(SkillPolicyViolationError):
        await skill.execute(
            _context(),
            ToolingSkillInput(tool_id="echo", arguments={"text": "lookup"}),
        )


@pytest.mark.asyncio
async def test_tooling_timeout_and_idempotency_use_shared_contract() -> None:
    registry = LocalToolRegistry(FakeConnectorCatalog())
    registry.register(_spec(timeout_seconds=0.01), SlowAdapter())
    skill = ToolingSkill(registry)
    with pytest.raises(TimeoutError):
        await skill.execute(
            _context(),
            ToolingSkillInput(tool_id="echo", arguments={"text": "slow"}),
        )

    keyed_registry = LocalToolRegistry(FakeConnectorCatalog())
    keyed_registry.register(
        _spec(side_effect=True, capability="tool.write", requires_idempotency_key=True),
        EchoAdapter(),
    )
    configuration = PolicyConfiguration(
        version="tool-test-v1",
        allowed_capabilities=frozenset({"tool.write"}),
    )
    keyed_skill = ToolingSkill(
        keyed_registry,
        policy_skill=PolicySkill(StaticPolicyProvider(configuration)),
    )
    with pytest.raises(SkillValidationError):
        await keyed_skill.execute(
            _context(),
            ToolingSkillInput(tool_id="echo", arguments={"text": "write"}),
        )
    ok = await keyed_skill.execute(
        _context(),
        ToolingSkillInput(
            tool_id="echo",
            arguments={"text": "write"},
            idempotency_key="request-001",
        ),
    )
    assert ok.idempotent is False


def test_tool_spec_rejects_non_strict_or_unsupported_json_schema() -> None:
    with pytest.raises(ValueError):
        _spec(input_schema={"type": "object", "properties": {"text": {"type": "string"}}})
    with pytest.raises(ValueError):
        _spec(
            input_schema={
                "type": "object",
                "properties": {"text": {"type": "string", "format": "email"}},
                "required": ["text"],
                "additionalProperties": False,
            }
        )


def test_local_tool_registry_rejects_capability_not_declared_by_connector() -> None:
    registry = LocalToolRegistry(FakeConnectorCatalog(capabilities=("tool.read",)))
    with pytest.raises(ValueError):
        registry.register(_spec(capability="tool.write"), EchoAdapter())
