"""Deterministic, no-egress dependency factories for workflow/runtime tests."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from langgraph.graph.state import CompiledStateGraph
from naf_sdk.contracts import (
    AgentScope,
    EventType,
    RetrievalConfig,
    RetrievalStrategy,
    ToolConnector,
    ToolConnectorStatus,
    WorkflowDefinition,
    WorkflowPattern,
    WorkflowStep,
    WorkflowStepKind,
)
from naf_sdk.memory.embeddings import DeterministicEmbeddingProvider
from naf_sdk.memory.search import (
    RetrievalRuntimeResolver,
    SemanticMemorySearch,
    resolve_retrieval_bindings,
)
from naf_sdk.memory.services import GraphMemoryAdapter, InMemoryGraphMemoryAdapter
from naf_sdk.memory.store import MemoryItem, MemorySearchFilters, MemorySearchOptions
from naf_sdk.observability.events import InMemoryEventStore
from naf_sdk.observability.trace import NoopTraceProvider
from naf_sdk.runtime import CompiledWorkflow, WorkflowCompiler
from naf_sdk.skills import (
    AuditSkill,
    AuditSkillInput,
    LocalToolRegistry,
    PolicyConfiguration,
    PolicySkill,
    PolicySkillInput,
    ScopeRules,
    SkillExecutionContext,
    ToolingSkill,
    ToolingSkillInput,
    ToolSpec,
)


class FrozenClock:
    """Mutable test clock with independent wall and monotonic time."""

    def __init__(
        self,
        now: datetime | None = None,
        *,
        monotonic: float = 100.0,
    ) -> None:
        self._now = now or datetime(2026, 12, 19, 12, 0, tzinfo=UTC)
        self._monotonic = monotonic

    def now(self) -> datetime:
        return self._now

    def monotonic(self) -> float:
        return self._monotonic

    def advance(self, *, seconds: float = 0.0) -> None:
        self._now += timedelta(seconds=seconds)
        self._monotonic += seconds


class DeterministicModelProvider:
    """Local fake model; it has no API key, network client or cloud fallback."""

    api_key: None = None
    outbound_enabled = False

    def __init__(self) -> None:
        self.calls: list[tuple[str, object]] = []
        self.responses: dict[str, str] = {
            "candidate-a:draft": "keep:alpha",
            "candidate-b:draft": "discard:beta",
            "attempt-a:solve": "short",
            "attempt-b:solve": "longer",
        }

    def classify(self, prompt: str) -> str:
        self.calls.append(("classify", prompt))
        return "support"

    def generate(self, prompt: str) -> str:
        self.calls.append(("generate", prompt))
        return self.responses.get(prompt, f"generated:{prompt}")

    def synthesize(self, values: Sequence[str]) -> str:
        self.calls.append(("synthesize", tuple(values)))
        return "|".join(values)

    def score(self, value: str) -> float:
        self.calls.append(("score", value))
        return float(len(value))

    def step(self, value: str, iteration: int) -> str:
        self.calls.append(("step", (value, iteration)))
        return f"{value}:{iteration}"

    def is_done(self, value: str) -> bool:
        self.calls.append(("is_done", value))
        return value.endswith(":2")


class DeterministicRetriever:
    outbound_enabled = False

    def __init__(self) -> None:
        self.queries: list[str] = []

    def search(self, query: str) -> str:
        self.queries.append(query)
        return f"retrieved:{query}"

    def is_relevant(self, idea: Mapping[str, object]) -> bool:
        return str(idea["value"]).startswith("keep:")


class DeterministicVectorSource:
    def search(
        self,
        query: str,
        filters: MemorySearchFilters | None = None,
        options: MemorySearchOptions | None = None,
        vector: tuple[float, ...] = (),
    ) -> tuple[MemoryItem, ...]:
        return ()


class DeterministicReranker:
    def rerank(
        self,
        query: str,
        items: tuple[MemoryItem, ...],
        *,
        limit: int,
    ) -> tuple[MemoryItem, ...]:
        return items[:limit]


class DeterministicRetrievalResolver:
    """Logical retrieval IDs resolve only to in-memory test dependencies."""

    def __init__(self) -> None:
        self.vector = DeterministicVectorSource()
        self.embedder = DeterministicEmbeddingProvider()
        self.graph = InMemoryGraphMemoryAdapter()
        self.reranker = DeterministicReranker()

    def resolve_vector_source(self, source_id: str) -> SemanticMemorySearch | None:
        return self.vector if source_id == "vector-local" else None

    def resolve_embedding_provider(self, model_id: str):
        return self.embedder if model_id == "embedding-local" else None

    def resolve_graph_adapter(self, source_id: str) -> GraphMemoryAdapter | None:
        return self.graph if source_id == "graph-local" else None

    def resolve_reranker(self, reranker_id: str):
        return self.reranker if reranker_id == "reranker-local" else None


class DeterministicPolicy:
    def __init__(self) -> None:
        self.checked: list[str] = []

    def verify_draft(self, draft: str) -> tuple[bool, str]:
        self.checked.append(draft)
        return True, "policy:approved"


class DeterministicAuditSink:
    def __init__(self) -> None:
        self.records: list[tuple[str, str]] = []

    def record(self, event_type: str, subject: str) -> None:
        self.records.append((event_type, subject))


class LocalOnlyToolConnector:
    """A deterministic in-process connector that has no external egress path."""

    external_egress = False

    def __init__(self) -> None:
        self.calls: list[str] = []
        self.egress_calls = 0

    def lookup(self, query: str) -> str:
        self.calls.append(query)
        return f"local:{query}"


@dataclass(frozen=True)
class _ConnectorDescriptor:
    connector: ToolConnector
    implementation_status: str = "implemented"


class _ConnectorCatalog:
    def __init__(self) -> None:
        self.descriptor = _ConnectorDescriptor(
            ToolConnector(
                id="local-test",
                name="Local Test Connector",
                status=ToolConnectorStatus.CONNECTED,
                capabilities=("tool.read",),
            )
        )

    def get(self, connector_id: str) -> _ConnectorDescriptor | None:
        return self.descriptor if connector_id == "local-test" else None


class _LocalToolAdapter:
    def __init__(self, clock: FrozenClock) -> None:
        self.clock = clock
        self.calls: list[dict[str, object]] = []

    async def invoke(
        self,
        context: SkillExecutionContext,
        arguments: dict[str, object],
        *,
        idempotency_key: str | None,
    ) -> dict[str, object]:
        self.calls.append(arguments)
        self.clock.advance(seconds=0.25)
        return {"result": arguments["text"]}


class DeterministicPolicyConfigurationProvider:
    def __init__(self, *, outbound_enabled: bool = False) -> None:
        self.configuration = PolicyConfiguration(
            version="deterministic-v1",
            allowed_capabilities=frozenset({"agent.invoke", "tool.read"}),
            allowed_connectors=frozenset(),
            outbound_enabled=outbound_enabled,
            max_cost_usd=0.0,
            max_usage_units=0,
            scope_by_agent={
                AgentScope.CODEX: ScopeRules(
                    allowed=("packages/**", "tests/**"),
                    forbidden=("packages/secrets/**",),
                )
            },
        )

    def get_policy(self, context: SkillExecutionContext, agent_scope: AgentScope):
        return self.configuration


@dataclass(frozen=True)
class WorkflowCase:
    definition: WorkflowDefinition
    compiled: CompiledWorkflow
    input: dict[str, object]


class _StepAdapters:
    def __init__(self, adapters: Mapping[str, Callable[..., object]]) -> None:
        self._adapters = dict(adapters)
        self.resolved: list[str] = []

    def resolve(self, step: WorkflowStep) -> Callable[..., object] | None:
        self.resolved.append(step.id)
        return self._adapters.get(step.id)


def _step(step_id: str, kind: WorkflowStepKind, **config: object) -> WorkflowStep:
    return WorkflowStep(id=step_id, name=step_id, kind=kind, config=config)


def _definition(pattern: WorkflowPattern, steps: Sequence[WorkflowStep]) -> WorkflowDefinition:
    return WorkflowDefinition(
        id=f"deterministic-{pattern.value}",
        name=f"Deterministic {pattern.value}",
        pattern=pattern,
        steps=tuple(steps),
    )


class DeterministicWorkflowFactory:
    """Assemble explicit fakes and compile one of the six canonical patterns."""

    def __init__(
        self,
        *,
        checkpointer: Any = None,
        retry_policy: Any = None,
        clock: FrozenClock | None = None,
    ) -> None:
        self.clock = clock or FrozenClock()
        self.checkpointer = checkpointer
        self.retry_policy = retry_policy
        self.model = DeterministicModelProvider()
        self.retriever = DeterministicRetriever()
        self.retrieval_resolver = DeterministicRetrievalResolver()
        self.policy = DeterministicPolicy()
        self.audit = DeterministicAuditSink()
        self.tool_connector = LocalOnlyToolConnector()

    def compile_case(
        self,
        pattern: WorkflowPattern,
        *,
        adapter_overrides: Mapping[str, Callable[..., object]] | None = None,
    ) -> WorkflowCase:
        adapters: dict[str, Callable[..., object]]
        initial: dict[str, object]
        if pattern is WorkflowPattern.CLASSIFY_AND_ACT:
            steps = (
                _step("input", WorkflowStepKind.INPUT),
                _step("classifier", WorkflowStepKind.CLASSIFIER),
                _step("support", WorkflowStepKind.AGENT, route="support"),
                _step("output", WorkflowStepKind.OUTPUT),
            )
            adapters = {
                "classifier": self.model.classify,
                "support": self.tool_connector.lookup,
            }
            initial = {"task": "help", "route": "", "result": "", "trace": []}
        elif pattern is WorkflowPattern.FANOUT_AND_SYNTHESIZE:
            steps = (
                _step("worker", WorkflowStepKind.TOOL),
                _step("synthesis", WorkflowStepKind.SYNTHESIS),
            )
            adapters = {
                "worker": self.retriever.search,
                "synthesis": self.model.synthesize,
            }
            initial = {"items": ["a", "b"], "results": [], "summary": "", "trace": []}
        elif pattern is WorkflowPattern.ADVERSARIAL_VERIFICATION:
            steps = (
                _step("draft", WorkflowStepKind.AGENT),
                _step("policy", WorkflowStepKind.VALIDATION),
                _step("quality", WorkflowStepKind.VALIDATION),
            )
            def verify_policy(draft: str) -> tuple[bool, str]:
                self.audit.record("policy_check", draft)
                return self.policy.verify_draft(draft)
            adapters = {
                "draft": self.model.generate,
                "policy": verify_policy,
                "quality": lambda _draft: (True, "quality:approved"),
            }
            initial = {
                "task": "answer",
                "draft": "",
                "verdicts": [],
                "passed": False,
                "report": "",
                "trace": [],
            }
        elif pattern is WorkflowPattern.GENERATE_AND_FILTER:
            steps = (
                _step("planner", WorkflowStepKind.PLANNER),
                _step("candidate", WorkflowStepKind.AGENT),
                _step("rubric", WorkflowStepKind.VALIDATION),
            )
            adapters = {
                "planner": lambda _prompt: self.model.generate("candidate-a:draft"),
                "candidate": lambda _prompt: self.model.generate("candidate-b:draft"),
                "rubric": self.retriever.is_relevant,
            }
            initial = {"prompt": "draft", "ideas": [], "kept": [], "discarded": [], "trace": []}
        elif pattern is WorkflowPattern.TOURNAMENT:
            steps = (
                _step("attempt-a", WorkflowStepKind.PLANNER),
                _step("attempt-b", WorkflowStepKind.AGENT),
                _step("scorer", WorkflowStepKind.VALIDATION),
            )
            adapters = {
                "attempt-a": lambda _prompt: self.model.generate("attempt-a:solve"),
                "attempt-b": lambda _prompt: self.model.generate("attempt-b:solve"),
                "scorer": self.model.score,
            }
            initial = {"prompt": "solve", "attempts": [], "rounds": [], "winner": None, "trace": []}
        elif pattern is WorkflowPattern.LOOP_UNTIL_DONE:
            steps = (
                _step("worker", WorkflowStepKind.AGENT),
                _step("done", WorkflowStepKind.VALIDATION),
            )
            adapters = {"worker": self.model.step, "done": self.model.is_done}
            initial = {
                "value": "seed",
                "max_iterations": 4,
                "iterations": 0,
                "done": False,
                "history": [],
            }
        else:
            raise ValueError(f"Unsupported deterministic pattern: {pattern!r}")

        if adapter_overrides:
            adapters.update(adapter_overrides)
        definition = _definition(pattern, steps)
        resolver = _StepAdapters(adapters)
        compiled = WorkflowCompiler(
            resolver,
            checkpointer=self.checkpointer,
            retry_policy=self.retry_policy,
        ).compile(definition)
        return WorkflowCase(definition=definition, compiled=compiled, input=initial)

    def make_retrieval_config(self) -> RetrievalConfig:
        return RetrievalConfig(
            strategy=RetrievalStrategy.HYBRID_GRAPH,
            vector_source_ids=("vector-local",),
            embedding_model_id="embedding-local",
            graph={"enabled": True, "source_id": "graph-local", "max_depth": 1},
            rerank={"enabled": True, "reranker_id": "reranker-local", "candidate_limit": 4},
        )

    def make_policy_skill(self) -> PolicySkill:
        return PolicySkill(DeterministicPolicyConfigurationProvider(), clock=self.clock)

    def make_audit_skill(self) -> tuple[AuditSkill, InMemoryEventStore]:
        store = InMemoryEventStore()
        skill = AuditSkill(
            store,
            trace_provider=NoopTraceProvider(),
            clock=self.clock,
            event_id_factory=lambda: "evt_deterministic",
        )
        return skill, store

    def make_tooling_skill(self) -> tuple[ToolingSkill, _LocalToolAdapter]:
        registry = LocalToolRegistry(_ConnectorCatalog())
        adapter = _LocalToolAdapter(self.clock)
        spec = ToolSpec(
            id="local-echo",
            connector_id="local-test",
            name="Local echo",
            description="Returns the provided text.",
            capability="tool.read",
            input_schema={
                "type": "object",
                "properties": {"text": {"type": "string"}},
                "required": ["text"],
                "additionalProperties": False,
            },
            output_schema={
                "type": "object",
                "properties": {"result": {"type": "string"}},
                "required": ["result"],
                "additionalProperties": False,
            },
            side_effect=False,
            external_egress=False,
        )
        registry.register(spec, adapter)
        return ToolingSkill(registry, clock=self.clock), adapter
