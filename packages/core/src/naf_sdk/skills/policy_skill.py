"""PolicySkill: one governed facade over NAF Memory and execution policies."""

from __future__ import annotations

import fnmatch
import math
import posixpath
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType
from typing import Literal, NoReturn, Protocol

from pydantic import Field, model_validator

from naf_sdk.clock import Clock, SystemClock

from naf_sdk.contracts import (
    AgentScope,
    MemoryItem,
    MemoryScope,
    MemoryStatus,
    TrustLevel,
)
from naf_sdk.memory.policies import (
    DEFAULT_FRESHNESS_POLICY,
    FreshnessPolicy,
    PromptInjectionDetector,
)
from naf_sdk.skills.context import SkillExecutionContext
from naf_sdk.skills.contracts import Skill, SkillInput, SkillMetadata, SkillOutput
from naf_sdk.skills.execution import SkillPolicyViolationError

PolicyOperation = Literal[
    "memory.read",
    "memory.write",
    "skill.execute",
    "tool.execute",
    "filesystem.read",
    "filesystem.write",
    "egress.request",
]
PolicyPurpose = Literal["context", "codegen", "decision"]


@dataclass(frozen=True, slots=True)
class ScopeRules:
    """Path allow/deny rules materialized from the canonical scope policy."""

    allowed: tuple[str, ...] = ()
    forbidden: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class PolicyConfiguration:
    """Tenant/runtime policy snapshot supplied by the canonical policy loader.

    The production provider is responsible for materializing .napse/policies/
    trust-levels.yaml, freshness.yaml, scope.yaml and retrieval.yaml together
    with tenant-specific capability, egress and budget settings. This skill
    deliberately does not parse files or maintain a second policy registry.
    """

    version: str
    allowed_capabilities: frozenset[str] = frozenset()
    allowed_connectors: frozenset[str] = frozenset()
    outbound_enabled: bool = False
    allow_system_memory: bool = False
    max_cost_usd: float | None = None
    max_usage_units: int | None = None
    scope_by_agent: Mapping[AgentScope, ScopeRules] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.version.strip():
            raise ValueError("Policy configuration version must be non-empty.")
        if self.max_cost_usd is not None and (
            not math.isfinite(self.max_cost_usd) or self.max_cost_usd < 0
        ):
            raise ValueError("max_cost_usd must be finite and non-negative.")
        if self.max_usage_units is not None and self.max_usage_units < 0:
            raise ValueError("max_usage_units must be non-negative.")
        if any(not item.strip() for item in self.allowed_capabilities):
            raise ValueError("Allowed capabilities must be non-empty strings.")
        if any(not item.strip() for item in self.allowed_connectors):
            raise ValueError("Allowed connector ids must be non-empty strings.")
        frozen_scope: dict[AgentScope, ScopeRules] = {}
        for agent, rules in self.scope_by_agent.items():
            if not isinstance(agent, AgentScope) or not isinstance(rules, ScopeRules):
                raise TypeError("scope_by_agent must map AgentScope to ScopeRules.")
            frozen_scope[agent] = ScopeRules(
                allowed=tuple(rules.allowed),
                forbidden=tuple(rules.forbidden),
            )
        object.__setattr__(self, "scope_by_agent", MappingProxyType(frozen_scope))


class PolicyConfigurationProvider(Protocol):
    """Supplies the effective policy snapshot for one execution context."""

    def get_policy(
        self,
        context: SkillExecutionContext,
        agent_scope: AgentScope,
    ) -> PolicyConfiguration: ...


class PolicySkillInput(SkillInput):
    """One typed authorization request; tenant identity is never caller supplied."""

    operation: PolicyOperation
    agent_scope: AgentScope = AgentScope.SHARED
    purpose: PolicyPurpose = "context"
    capability: str | None = Field(default=None, min_length=1, max_length=160)
    connector_id: str | None = Field(default=None, min_length=1, max_length=160)
    source_path: str | None = Field(default=None, min_length=1, max_length=1024)
    memory_item: MemoryItem | None = None
    estimated_cost_usd: float = Field(default=0.0, ge=0.0, allow_inf_nan=False)
    estimated_usage_units: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_operation_fields(self) -> PolicySkillInput:
        if self.operation in {"memory.read", "memory.write"} and self.memory_item is None:
            raise ValueError("Memory operations require memory_item.")
        if self.operation not in {"memory.read", "memory.write"} and self.memory_item is not None:
            raise ValueError("memory_item is only valid for memory operations.")
        if self.operation in {"skill.execute", "tool.execute"} and self.capability is None:
            raise ValueError("Skill and tool operations require an explicit capability.")
        if self.operation not in {"skill.execute", "tool.execute"} and self.capability is not None:
            raise ValueError("capability is only valid for skill/tool operations.")
        if self.operation == "egress.request" and self.connector_id is None:
            raise ValueError("Egress requests require an explicit connector_id.")
        if self.operation != "egress.request" and self.connector_id is not None:
            raise ValueError("connector_id is only valid for egress requests.")
        if self.operation in {"filesystem.read", "filesystem.write"} and self.source_path is None:
            raise ValueError("Filesystem operations require source_path.")
        if (
            self.operation not in {"filesystem.read", "filesystem.write"}
            and self.source_path is not None
        ):
            raise ValueError("source_path is only valid for filesystem operations.")
        return self


class PolicySkillOutput(SkillOutput):
    """Successful authorization decision with safe rule provenance."""

    allowed: Literal[True] = True
    policy_version: str
    rules_applied: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    evaluated_at: datetime


class PolicySkill(Skill[PolicySkillInput, PolicySkillOutput]):
    """Evaluate memory trust, scope, capabilities, egress and usage limits.

    Prompt-injection and freshness decisions are delegated to the canonical
    NAF Memory policy objects. Other execution constraints are supplied by a
    provider that materializes the versioned .napse policy documents and
    runtime/tenant limits. A denial raises the shared typed policy exception,
    which SkillInvoker maps to WorkflowRunStatus.BLOCKED.
    """

    input_schema = PolicySkillInput
    output_schema = PolicySkillOutput

    def __init__(
        self,
        configuration_provider: PolicyConfigurationProvider,
        *,
        injection_detector: PromptInjectionDetector | None = None,
        freshness_policy: FreshnessPolicy | None = None,
        clock: Clock | None = None,
    ) -> None:
        if configuration_provider is None:
            raise TypeError("PolicySkill requires an explicit policy configuration provider.")
        super().__init__(
            SkillMetadata(
                id="policy",
                version="1.0.0",
                name="Policy",
                description=(
                    "Authorizes memory, capabilities, filesystem scope, budgets and egress."
                ),
                capabilities=("policy.evaluate", "policy.authorize"),
            )
        )
        self._configuration_provider = configuration_provider
        self._injection_detector = injection_detector or PromptInjectionDetector()
        self._freshness_policy = freshness_policy or DEFAULT_FRESHNESS_POLICY
        self._clock = clock or SystemClock()

    async def execute(
        self,
        context: SkillExecutionContext,
        payload: PolicySkillInput,
    ) -> PolicySkillOutput:
        configuration = self._configuration_provider.get_policy(context, payload.agent_scope)
        if not isinstance(configuration, PolicyConfiguration):
            raise TypeError("PolicyConfigurationProvider returned an invalid policy snapshot.")

        rules: list[str] = ["tenant_context", "policy_snapshot"]
        warnings: list[str] = []
        self._evaluate_budget(payload, configuration, rules)
        self._evaluate_operation(context, payload, configuration, rules, warnings)
        return PolicySkillOutput(
            policy_version=configuration.version,
            rules_applied=tuple(rules),
            warnings=tuple(warnings),
            evaluated_at=self._clock.now(),
        )

    @staticmethod
    def _deny(policy_id: str, rule_id: str) -> NoReturn:
        raise SkillPolicyViolationError(policy_id, rule_id)

    def _evaluate_budget(
        self,
        payload: PolicySkillInput,
        configuration: PolicyConfiguration,
        rules: list[str],
    ) -> None:
        if payload.estimated_cost_usd > 0:
            rules.append("cost_budget")
            if configuration.max_cost_usd is None:
                self._deny("budget", "cost_limit_not_configured")
            if payload.estimated_cost_usd > configuration.max_cost_usd:
                self._deny("budget", "cost_limit_exceeded")
        if payload.estimated_usage_units > 0:
            rules.append("usage_budget")
            if configuration.max_usage_units is None:
                self._deny("budget", "usage_limit_not_configured")
            if payload.estimated_usage_units > configuration.max_usage_units:
                self._deny("budget", "usage_limit_exceeded")

    def _evaluate_operation(
        self,
        context: SkillExecutionContext,
        payload: PolicySkillInput,
        configuration: PolicyConfiguration,
        rules: list[str],
        warnings: list[str],
    ) -> None:
        operation = payload.operation
        if operation in {"memory.read", "memory.write"}:
            self._evaluate_memory(context, payload, configuration, rules, warnings)
        elif operation in {"skill.execute", "tool.execute"}:
            rules.append("capability_allowlist")
            if payload.capability not in configuration.allowed_capabilities:
                self._deny("capability", "capability_not_allowed")
        elif operation in {"filesystem.read", "filesystem.write"}:
            self._evaluate_path_scope(payload, configuration, rules)
        elif operation == "egress.request":
            rules.append("outbound_egress")
            if not configuration.outbound_enabled:
                self._deny("egress", "outbound_disabled")
            if payload.connector_id not in configuration.allowed_connectors:
                self._deny("egress", "connector_not_allowed")

    def _evaluate_memory(
        self,
        context: SkillExecutionContext,
        payload: PolicySkillInput,
        configuration: PolicyConfiguration,
        rules: list[str],
        warnings: list[str],
    ) -> None:
        item = payload.memory_item
        if item is None:
            raise ValueError("Memory policy evaluation requires a MemoryItem.")
        rules.extend(("memory_tenant_scope", "memory_trust", "prompt_injection", "freshness"))
        self._validate_memory_scope(context, item, configuration)
        self._validate_memory_trust(item, payload, warnings)
        self._validate_memory_freshness(item, payload, warnings)

    @staticmethod
    def _validate_memory_scope(
        context: SkillExecutionContext,
        item: MemoryItem,
        configuration: PolicyConfiguration,
    ) -> None:
        if item.tenant_id != context.tenant_id:
            PolicySkill._deny("memory_scope", "tenant_mismatch")
        if item.scope == MemoryScope.SYSTEM and not configuration.allow_system_memory:
            PolicySkill._deny("memory_scope", "system_scope_not_authorized")

    def _validate_memory_trust(
        self,
        item: MemoryItem,
        payload: PolicySkillInput,
        warnings: list[str],
    ) -> None:
        if item.status == MemoryStatus.QUARANTINED:
            self._deny("memory_trust", "quarantined_memory")
        checked = self._injection_detector.apply(item)
        if checked.status == MemoryStatus.QUARANTINED:
            self._deny("prompt_injection", "untrusted_content_quarantined")
        if payload.purpose == "codegen" and not item.allowed_for_codegen:
            self._deny("memory_trust", "memory_not_allowed_for_codegen")
        if payload.purpose == "decision" and not item.allowed_for_decision:
            self._deny("memory_trust", "memory_not_allowed_for_decision")
        if item.trust_level == TrustLevel.UNTRUSTED_EXTERNAL and payload.purpose != "context":
            self._deny("memory_trust", "external_memory_reference_only")
        if item.trust_level == TrustLevel.GENERATED_CANDIDATE and payload.purpose != "context":
            self._deny("memory_trust", "generated_memory_not_promoted")
        if item.trust_level == TrustLevel.DEPRECATED or item.status == MemoryStatus.DEPRECATED:
            self._deny("memory_trust", "deprecated_memory")
        if item.trust_level == TrustLevel.UNTRUSTED_EXTERNAL:
            warnings.append("untrusted_external_reference_only")

    def _validate_memory_freshness(
        self,
        item: MemoryItem,
        payload: PolicySkillInput,
        warnings: list[str],
    ) -> None:
        if item.status != MemoryStatus.STALE and not self._freshness_policy.is_stale(item):
            return
        if payload.purpose in {"codegen", "decision"}:
            self._deny("freshness", "stale_memory_for_sensitive_purpose")
        warnings.append("memory_stale_use_as_warning_only")

    @staticmethod
    def _evaluate_path_scope(
        payload: PolicySkillInput,
        configuration: PolicyConfiguration,
        rules: list[str],
    ) -> None:
        rules.append("agent_path_scope")
        source_path = payload.source_path
        if source_path is None:
            raise ValueError("Filesystem policy evaluation requires source_path.")
        normalized = posixpath.normpath(source_path.replace("\\", "/"))
        if normalized.startswith(("/", "../")) or normalized == "..":
            PolicySkill._deny("scope", "path_outside_workspace")
        scope_rules = configuration.scope_by_agent.get(payload.agent_scope)
        if scope_rules is None:
            PolicySkill._deny("scope", "agent_scope_not_configured")
        if any(fnmatch.fnmatchcase(normalized, pattern) for pattern in scope_rules.forbidden):
            PolicySkill._deny("scope", "path_forbidden")
        if not any(fnmatch.fnmatchcase(normalized, pattern) for pattern in scope_rules.allowed):
            PolicySkill._deny("scope", "path_not_allowlisted")
