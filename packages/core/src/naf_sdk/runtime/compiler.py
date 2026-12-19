"""Pattern-driven WorkflowDefinition compiler reusing the canonical LangGraph builders."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Protocol, cast

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import RetryPolicy

from naf_sdk.contracts import WorkflowDefinition, WorkflowPattern, WorkflowStep, WorkflowStepKind
from naf_sdk.runtime.patterns import (
    GeneratedIdea,
    create_adversarial_verification_graph,
    create_classify_and_act_graph,
    create_fanout_and_synthesize_graph,
    create_generate_and_filter_graph,
    create_loop_until_done_graph,
    create_tournament_graph,
)


class WorkflowStepAdapterResolver(Protocol):
    """Resolve a declared workflow step to an injected, pattern-compatible callable.

    Concrete adapters own the bridge from SDK skills/tools to the synchronous
    callback contracts currently exposed by the six canonical pattern builders.
    The compiler never constructs skills, clients, providers, or global registries.
    """

    def resolve(self, step: WorkflowStep) -> Callable[..., object] | None:
        """Return the callable adapter for this step, or None when unavailable."""


class WorkflowCompilationError(ValueError):
    """Safe, structured error raised before an invalid workflow is compiled."""

    def __init__(
        self,
        code: str,
        message: str,
        *,
        workflow_id: str,
        step_id: str | None = None,
    ) -> None:
        self.code = code
        self.workflow_id = workflow_id
        self.step_id = step_id
        super().__init__(message)


@dataclass(frozen=True, slots=True)
class CompiledWorkflow:
    """Compiled graph plus stable source identity; topology remains pattern-owned."""

    workflow_id: str
    pattern: WorkflowPattern
    graph: CompiledStateGraph


class WorkflowCompiler:
    """Compile validated workflow contracts with explicit runtime adapter injection."""

    _PASSIVE_KINDS = frozenset({WorkflowStepKind.INPUT, WorkflowStepKind.OUTPUT})

    def __init__(
        self,
        adapters: WorkflowStepAdapterResolver,
        *,
        checkpointer: BaseCheckpointSaver | None = None,
        retry_policy: RetryPolicy | None = None,
    ) -> None:
        if adapters is None:
            raise TypeError("WorkflowCompiler requires an explicit step adapter resolver.")
        self._adapters = adapters
        self._checkpointer = checkpointer
        self._retry_policy = retry_policy

    def compile(self, definition: WorkflowDefinition) -> CompiledWorkflow:
        """Validate step roles and delegate graph construction to an existing builder."""

        if not definition.steps:
            raise self._error(definition, "missing_steps", "Workflow requires at least one step.")
        step_ids = [step.id for step in definition.steps]
        if len(set(step_ids)) != len(step_ids):
            raise self._error(definition, "duplicate_step_id", "Workflow step ids must be unique.")

        compiler = {
            WorkflowPattern.CLASSIFY_AND_ACT: self._compile_classify_and_act,
            WorkflowPattern.FANOUT_AND_SYNTHESIZE: self._compile_fanout_and_synthesize,
            WorkflowPattern.ADVERSARIAL_VERIFICATION: self._compile_adversarial_verification,
            WorkflowPattern.GENERATE_AND_FILTER: self._compile_generate_and_filter,
            WorkflowPattern.TOURNAMENT: self._compile_tournament,
            WorkflowPattern.LOOP_UNTIL_DONE: self._compile_loop_until_done,
        }[definition.pattern]
        graph = compiler(definition)
        return CompiledWorkflow(
            workflow_id=definition.id,
            pattern=definition.pattern,
            graph=graph,
        )

    def _compile_classify_and_act(self, definition: WorkflowDefinition) -> CompiledStateGraph:
        classifier = self._one(definition, WorkflowStepKind.CLASSIFIER, "classifier")
        handlers = self._many(
            definition,
            {
                WorkflowStepKind.AGENT,
                WorkflowStepKind.TOOL,
                WorkflowStepKind.MEMORY,
                WorkflowStepKind.VALIDATION,
            },
            "handler",
        )
        self._ensure_assigned(
            definition,
            {classifier.id, *(step.id for step in handlers)},
        )
        classifier_fn = cast(Callable[[str], str], self._resolve(definition, classifier))
        routes: dict[str, Callable[[str], str]] = {}
        for step in handlers:
            route = step.config.get("route")
            if not isinstance(route, str) or not route.strip():
                raise self._error(
                    definition,
                    "missing_route",
                    "Each classify_and_act handler requires a non-empty config.route.",
                    step_id=step.id,
                )
            if route in routes:
                raise self._error(
                    definition,
                    "duplicate_route",
                    "classify_and_act handler routes must be unique.",
                    step_id=step.id,
                )
            routes[route] = cast(Callable[[str], str], self._resolve(definition, step))
        return create_classify_and_act_graph(
            classifier_fn,
            routes,
            checkpointer=self._checkpointer,
            retry_policy=self._retry_policy,
        )

    def _compile_fanout_and_synthesize(self, definition: WorkflowDefinition) -> CompiledStateGraph:
        worker = self._one(
            definition,
            {WorkflowStepKind.AGENT, WorkflowStepKind.TOOL, WorkflowStepKind.MEMORY},
            "fanout worker",
        )
        synthesizer = self._one(definition, WorkflowStepKind.SYNTHESIS, "synthesizer")
        self._ensure_assigned(definition, {worker.id, synthesizer.id})
        return create_fanout_and_synthesize_graph(
            cast(Callable[[str], str], self._resolve(definition, worker)),
            cast(Callable[[Sequence[str]], str], self._resolve(definition, synthesizer)),
            checkpointer=self._checkpointer,
            retry_policy=self._retry_policy,
        )

    def _compile_adversarial_verification(
        self,
        definition: WorkflowDefinition,
    ) -> CompiledStateGraph:
        worker = self._one(
            definition,
            {WorkflowStepKind.AGENT, WorkflowStepKind.PLANNER},
            "draft worker",
        )
        verifiers = self._many(definition, {WorkflowStepKind.VALIDATION}, "verifier")
        self._ensure_assigned(definition, {worker.id, *(step.id for step in verifiers)})
        return create_adversarial_verification_graph(
            cast(Callable[[str], str], self._resolve(definition, worker)),
            {
                step.id: cast(Callable[[str], tuple[bool, str]], self._resolve(definition, step))
                for step in verifiers
            },
            checkpointer=self._checkpointer,
            retry_policy=self._retry_policy,
        )

    def _compile_generate_and_filter(self, definition: WorkflowDefinition) -> CompiledStateGraph:
        generators = self._many(
            definition,
            {WorkflowStepKind.PLANNER, WorkflowStepKind.AGENT},
            "generator",
        )
        rubric = self._one(definition, WorkflowStepKind.VALIDATION, "filter rubric")
        self._ensure_assigned(definition, {rubric.id, *(step.id for step in generators)})
        return create_generate_and_filter_graph(
            {
                step.id: cast(Callable[[str], str], self._resolve(definition, step))
                for step in generators
            },
            cast(Callable[[GeneratedIdea], bool], self._resolve(definition, rubric)),
            checkpointer=self._checkpointer,
            retry_policy=self._retry_policy,
        )

    def _compile_tournament(self, definition: WorkflowDefinition) -> CompiledStateGraph:
        attempts = self._many(
            definition,
            {WorkflowStepKind.PLANNER, WorkflowStepKind.AGENT},
            "tournament attempt",
        )
        scorer = self._one(definition, WorkflowStepKind.VALIDATION, "tournament scorer")
        self._ensure_assigned(definition, {scorer.id, *(step.id for step in attempts)})
        return create_tournament_graph(
            {
                step.id: cast(Callable[[str], str], self._resolve(definition, step))
                for step in attempts
            },
            cast(Callable[[str], float], self._resolve(definition, scorer)),
            checkpointer=self._checkpointer,
            retry_policy=self._retry_policy,
        )

    def _compile_loop_until_done(self, definition: WorkflowDefinition) -> CompiledStateGraph:
        worker = self._one(definition, WorkflowStepKind.AGENT, "loop worker")
        completion = self._one(definition, WorkflowStepKind.VALIDATION, "completion predicate")
        self._ensure_assigned(definition, {worker.id, completion.id})
        return create_loop_until_done_graph(
            cast(Callable[[str, int], str], self._resolve(definition, worker)),
            cast(Callable[[str], bool], self._resolve(definition, completion)),
            checkpointer=self._checkpointer,
            retry_policy=self._retry_policy,
        )

    def _one(
        self,
        definition: WorkflowDefinition,
        kinds: WorkflowStepKind | set[WorkflowStepKind],
        role: str,
    ) -> WorkflowStep:
        accepted = {kinds} if isinstance(kinds, WorkflowStepKind) else kinds
        matches = [step for step in definition.steps if step.kind in accepted]
        if len(matches) != 1:
            raise self._error(
                definition,
                "invalid_step_cardinality",
                f"{definition.pattern.value} requires exactly one {role} step; "
                f"found {len(matches)}.",
                step_id=matches[1].id if len(matches) > 1 else None,
            )
        return matches[0]

    def _many(
        self,
        definition: WorkflowDefinition,
        kinds: set[WorkflowStepKind],
        role: str,
    ) -> tuple[WorkflowStep, ...]:
        matches = tuple(step for step in definition.steps if step.kind in kinds)
        if not matches:
            raise self._error(
                definition,
                "missing_step_role",
                f"{definition.pattern.value} requires at least one {role} step.",
            )
        return matches

    def _ensure_assigned(
        self,
        definition: WorkflowDefinition,
        assigned_ids: set[str],
    ) -> None:
        unsupported = tuple(
            step
            for step in definition.steps
            if step.kind not in self._PASSIVE_KINDS and step.id not in assigned_ids
        )
        if unsupported:
            step = unsupported[0]
            raise self._error(
                definition,
                "unsupported_step_kind",
                f"Step kind {step.kind.value!r} is not supported by "
                f"pattern {definition.pattern.value!r}.",
                step_id=step.id,
            )

    def _resolve(self, definition: WorkflowDefinition, step: WorkflowStep) -> Callable[..., object]:
        adapter = self._adapters.resolve(step)
        if adapter is None or not callable(adapter):
            raise self._error(
                definition,
                "adapter_unavailable",
                "No callable runtime adapter is registered for the workflow step.",
                step_id=step.id,
            )
        return adapter

    @staticmethod
    def _error(
        definition: WorkflowDefinition,
        code: str,
        message: str,
        *,
        step_id: str | None = None,
    ) -> WorkflowCompilationError:
        return WorkflowCompilationError(
            code,
            message,
            workflow_id=definition.id,
            step_id=step_id,
        )
