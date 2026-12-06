"""Compiler tests proving pattern mapping, injected adapters and fail-fast validation."""

from collections.abc import Callable

import pytest
from naf_sdk.contracts import WorkflowDefinition, WorkflowPattern, WorkflowStep, WorkflowStepKind
from naf_sdk.runtime import WorkflowCompilationError, WorkflowCompiler

pytestmark = pytest.mark.unit

EXPECTED_VERIFIER_COUNT = 2
EXPECTED_LOOP_ITERATIONS = 2


class FakeStepAdapters:
    def __init__(self, adapters: dict[str, Callable[..., object]]) -> None:
        self.adapters = adapters
        self.resolved: list[str] = []

    def resolve(self, step: WorkflowStep) -> Callable[..., object] | None:
        self.resolved.append(step.id)
        return self.adapters.get(step.id)


def step(
    step_id: str,
    kind: WorkflowStepKind,
    **config: object,
) -> WorkflowStep:
    return WorkflowStep(id=step_id, name=step_id, kind=kind, config=config)


def workflow(pattern: WorkflowPattern, *steps: WorkflowStep) -> WorkflowDefinition:
    return WorkflowDefinition(
        id=f"wf-{pattern.value}",
        name="Compiler test",
        pattern=pattern,
        steps=steps,
    )


def compile_workflow(
    definition: WorkflowDefinition,
    adapters: dict[str, Callable[..., object]],
):
    resolver = FakeStepAdapters(adapters)
    compiled = WorkflowCompiler(resolver).compile(definition)
    return compiled, resolver


def test_compiler_reuses_classify_and_act_builder_and_injected_handlers() -> None:
    definition = workflow(
        WorkflowPattern.CLASSIFY_AND_ACT,
        step("input", WorkflowStepKind.INPUT),
        step("classifier", WorkflowStepKind.CLASSIFIER),
        step("support", WorkflowStepKind.AGENT, route="support"),
        step("output", WorkflowStepKind.OUTPUT),
    )
    compiled, resolver = compile_workflow(
        definition,
        {
            "classifier": lambda task: "support",
            "support": lambda task: f"handled:{task}",
        },
    )

    result = compiled.graph.invoke({"task": "help", "route": "", "result": "", "trace": []})

    assert compiled.workflow_id == definition.id
    assert result["result"] == "handled:help"
    assert resolver.resolved == ["classifier", "support"]


def test_compiler_reuses_fanout_and_synthesis_builder() -> None:
    definition = workflow(
        WorkflowPattern.FANOUT_AND_SYNTHESIZE,
        step("worker", WorkflowStepKind.TOOL),
        step("synthesis", WorkflowStepKind.SYNTHESIS),
    )
    compiled, _ = compile_workflow(
        definition,
        {"worker": str.upper, "synthesis": ",".join},
    )

    result = compiled.graph.invoke({"items": ["a", "b"], "results": [], "summary": "", "trace": []})

    assert result["results"] == ["A", "B"]
    assert result["summary"] == "A,B"


def test_compiler_reuses_adversarial_verification_builder() -> None:
    definition = workflow(
        WorkflowPattern.ADVERSARIAL_VERIFICATION,
        step("draft", WorkflowStepKind.AGENT),
        step("policy", WorkflowStepKind.VALIDATION),
        step("quality", WorkflowStepKind.VALIDATION),
    )
    compiled, _ = compile_workflow(
        definition,
        {
            "draft": lambda task: f"draft:{task}",
            "policy": lambda _draft: (True, "policy ok"),
            "quality": lambda _draft: (True, "quality ok"),
        },
    )

    result = compiled.graph.invoke(
        {"task": "answer", "draft": "", "verdicts": [], "passed": False, "report": "", "trace": []}
    )

    assert result["passed"] is True
    assert len(result["verdicts"]) == EXPECTED_VERIFIER_COUNT


def test_compiler_reuses_generate_and_filter_builder() -> None:
    definition = workflow(
        WorkflowPattern.GENERATE_AND_FILTER,
        step("planner-a", WorkflowStepKind.PLANNER),
        step("planner-b", WorkflowStepKind.AGENT),
        step("rubric", WorkflowStepKind.VALIDATION),
    )
    compiled, _ = compile_workflow(
        definition,
        {
            "planner-a": lambda prompt: f"{prompt}-short",
            "planner-b": lambda prompt: f"{prompt}-with-context",
            "rubric": lambda idea: idea["value"].endswith("with-context"),
        },
    )

    result = compiled.graph.invoke(
        {"prompt": "draft", "ideas": [], "kept": [], "discarded": [], "trace": []}
    )

    assert [idea["name"] for idea in result["kept"]] == ["planner-b"]
    assert [idea["name"] for idea in result["discarded"]] == ["planner-a"]


def test_compiler_reuses_tournament_builder() -> None:
    definition = workflow(
        WorkflowPattern.TOURNAMENT,
        step("attempt-a", WorkflowStepKind.AGENT),
        step("attempt-b", WorkflowStepKind.PLANNER),
        step("scorer", WorkflowStepKind.VALIDATION),
    )
    compiled, _ = compile_workflow(
        definition,
        {
            "attempt-a": lambda _prompt: "ok",
            "attempt-b": lambda _prompt: "best",
            "scorer": lambda value: float(len(value)),
        },
    )

    result = compiled.graph.invoke(
        {"prompt": "solve", "attempts": [], "rounds": [], "winner": None, "trace": []}
    )

    assert result["winner"]["name"] == "attempt-b"


def test_compiler_reuses_loop_until_done_builder() -> None:
    definition = workflow(
        WorkflowPattern.LOOP_UNTIL_DONE,
        step("worker", WorkflowStepKind.AGENT),
        step("done", WorkflowStepKind.VALIDATION),
    )
    compiled, _ = compile_workflow(
        definition,
        {
            "worker": lambda value, iteration: f"{value}{iteration}",
            "done": lambda value: value.endswith("12"),
        },
    )

    result = compiled.graph.invoke(
        {"value": "", "max_iterations": 4, "iterations": 0, "done": False, "history": []}
    )

    assert result["value"] == "12"
    assert result["iterations"] == EXPECTED_LOOP_ITERATIONS


def test_compiler_rejects_unsupported_step_kind_before_graph_creation() -> None:
    definition = workflow(
        WorkflowPattern.FANOUT_AND_SYNTHESIZE,
        step("worker", WorkflowStepKind.AGENT),
        step("synthesis", WorkflowStepKind.SYNTHESIS),
        step("classifier", WorkflowStepKind.CLASSIFIER),
    )

    with pytest.raises(WorkflowCompilationError) as error:
        WorkflowCompiler(FakeStepAdapters({})).compile(definition)

    assert error.value.code == "unsupported_step_kind"
    assert error.value.step_id == "classifier"


def test_compiler_rejects_missing_role_with_clear_error() -> None:
    definition = workflow(
        WorkflowPattern.FANOUT_AND_SYNTHESIZE,
        step("worker", WorkflowStepKind.AGENT),
    )

    with pytest.raises(WorkflowCompilationError) as error:
        WorkflowCompiler(FakeStepAdapters({"worker": str})).compile(definition)

    assert error.value.code == "invalid_step_cardinality"
    assert "synthesizer" in str(error.value)


def test_compiler_rejects_missing_runtime_adapter_before_compile() -> None:
    definition = workflow(
        WorkflowPattern.LOOP_UNTIL_DONE,
        step("worker", WorkflowStepKind.AGENT),
        step("done", WorkflowStepKind.VALIDATION),
    )

    with pytest.raises(WorkflowCompilationError) as error:
        WorkflowCompiler(FakeStepAdapters({"worker": str})).compile(definition)

    assert error.value.code == "adapter_unavailable"
    assert error.value.step_id == "done"


def test_compiler_rejects_duplicate_step_ids() -> None:
    definition = workflow(
        WorkflowPattern.LOOP_UNTIL_DONE,
        step("same", WorkflowStepKind.AGENT),
        step("same", WorkflowStepKind.VALIDATION),
    )

    with pytest.raises(WorkflowCompilationError) as error:
        WorkflowCompiler(FakeStepAdapters({})).compile(definition)

    assert error.value.code == "duplicate_step_id"


def test_compiler_requires_explicit_runtime_resolver() -> None:
    with pytest.raises(TypeError, match="explicit step adapter resolver"):
        WorkflowCompiler(None)  # type: ignore[arg-type]
