"""Deterministic LangGraph builders for the six NAF dynamic workflow patterns."""

from __future__ import annotations

import operator
from collections.abc import Callable, Mapping, Sequence
from typing import Annotated, Literal, TypedDict

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import RetryPolicy, Send

Trace = Annotated[list[str], operator.add]


class ClassifyAndActState(TypedDict):
    task: str
    route: str
    result: str
    trace: Trace


def create_classify_and_act_graph(
    classifier: Callable[[str], str],
    handlers: Mapping[str, Callable[[str], str]],
    *,
    checkpointer: BaseCheckpointSaver | None = None,
    retry_policy: RetryPolicy | None = None,
) -> CompiledStateGraph:
    """Route a task to exactly one handler based on classifier output."""

    if not handlers:
        raise ValueError("classify_and_act requires at least one handler")

    def classify(state: ClassifyAndActState) -> dict[str, object]:
        route = classifier(state["task"])
        if route not in handlers:
            raise ValueError(f"unknown route: {route}")
        return {"route": route, "trace": [f"classify:{route}"]}

    def route(state: ClassifyAndActState) -> str:
        return state["route"]

    builder = StateGraph(ClassifyAndActState)
    builder.add_node("classify", classify, retry_policy=retry_policy)
    builder.add_edge(START, "classify")
    builder.add_conditional_edges("classify", route, list(handlers.keys()))

    for name, handler in handlers.items():

        def action(
            state: ClassifyAndActState,
            selected: str = name,
            selected_handler: Callable[[str], str] = handler,
        ) -> dict[str, object]:
            return {
                "result": selected_handler(state["task"]),
                "trace": [f"act:{selected}"],
            }

        builder.add_node(name, action, retry_policy=retry_policy)
        builder.add_edge(name, END)

    return builder.compile(checkpointer=checkpointer)


class FanoutAndSynthesizeState(TypedDict):
    items: list[str]
    results: Annotated[list[str], operator.add]
    summary: str
    trace: Trace


class FanoutWorkerState(TypedDict):
    item: str


def create_fanout_and_synthesize_graph(
    worker: Callable[[str], str],
    synthesizer: Callable[[Sequence[str]], str],
    *,
    checkpointer: BaseCheckpointSaver | None = None,
    retry_policy: RetryPolicy | None = None,
) -> CompiledStateGraph:
    """Fan out work over items, accumulate results and synthesize one summary."""

    def dispatch(state: FanoutAndSynthesizeState) -> list[Send] | Literal["synthesize"]:
        if not state["items"]:
            return "synthesize"
        return [Send("worker", {"item": item}) for item in state["items"]]

    def run_worker(state: FanoutWorkerState) -> dict[str, object]:
        return {
            "results": [worker(state["item"])],
            "trace": [f"worker:{state['item']}"],
        }

    def synthesize(state: FanoutAndSynthesizeState) -> dict[str, object]:
        return {
            "summary": synthesizer(state["results"]),
            "trace": ["synthesize"],
        }

    builder = StateGraph(FanoutAndSynthesizeState)
    builder.add_node("worker", run_worker, retry_policy=retry_policy)
    builder.add_node("synthesize", synthesize, retry_policy=retry_policy)
    builder.add_conditional_edges(START, dispatch, ["worker", "synthesize"])
    builder.add_edge("worker", "synthesize")
    builder.add_edge("synthesize", END)
    return builder.compile(checkpointer=checkpointer)


class VerifierResult(TypedDict):
    name: str
    passed: bool
    feedback: str


class AdversarialVerificationState(TypedDict):
    task: str
    draft: str
    verdicts: Annotated[list[VerifierResult], operator.add]
    passed: bool
    report: str
    trace: Trace


class VerifierState(TypedDict):
    name: str
    draft: str


def create_adversarial_verification_graph(
    worker: Callable[[str], str],
    verifiers: Mapping[str, Callable[[str], tuple[bool, str]]],
    *,
    checkpointer: BaseCheckpointSaver | None = None,
    retry_policy: RetryPolicy | None = None,
) -> CompiledStateGraph:
    """Generate one draft and verify it with independent adversarial checks."""

    if not verifiers:
        raise ValueError("adversarial_verification requires at least one verifier")

    def create_draft(state: AdversarialVerificationState) -> dict[str, object]:
        return {"draft": worker(state["task"]), "trace": ["worker"]}

    def dispatch_verifiers(state: AdversarialVerificationState) -> list[Send]:
        return [Send("verifier", {"name": name, "draft": state["draft"]}) for name in verifiers]

    def verify(state: VerifierState) -> dict[str, object]:
        passed, feedback = verifiers[state["name"]](state["draft"])
        return {
            "verdicts": [
                {"name": state["name"], "passed": passed, "feedback": feedback},
            ],
            "trace": [f"verify:{state['name']}"],
        }

    def decide(state: AdversarialVerificationState) -> dict[str, object]:
        passed = all(verdict["passed"] for verdict in state["verdicts"])
        feedback = "; ".join(verdict["feedback"] for verdict in state["verdicts"])
        return {
            "passed": passed,
            "report": feedback,
            "trace": [f"decision:{'pass' if passed else 'fail'}"],
        }

    builder = StateGraph(AdversarialVerificationState)
    builder.add_node("worker", create_draft, retry_policy=retry_policy)
    builder.add_node("verifier", verify, retry_policy=retry_policy)
    builder.add_node("decide", decide, retry_policy=retry_policy)
    builder.add_edge(START, "worker")
    builder.add_conditional_edges("worker", dispatch_verifiers, ["verifier"])
    builder.add_edge("verifier", "decide")
    builder.add_edge("decide", END)
    return builder.compile(checkpointer=checkpointer)


class GeneratedIdea(TypedDict):
    name: str
    value: str


class GenerateAndFilterState(TypedDict):
    prompt: str
    ideas: Annotated[list[GeneratedIdea], operator.add]
    kept: list[GeneratedIdea]
    discarded: list[GeneratedIdea]
    trace: Trace


class GeneratorState(TypedDict):
    name: str
    prompt: str


def create_generate_and_filter_graph(
    generators: Mapping[str, Callable[[str], str]],
    rubric: Callable[[GeneratedIdea], bool],
    *,
    checkpointer: BaseCheckpointSaver | None = None,
    retry_policy: RetryPolicy | None = None,
) -> CompiledStateGraph:
    """Generate candidate ideas in parallel and keep only rubric-approved items."""

    if not generators:
        raise ValueError("generate_and_filter requires at least one generator")

    def dispatch_generators(state: GenerateAndFilterState) -> list[Send]:
        return [Send("generator", {"name": name, "prompt": state["prompt"]}) for name in generators]

    def generate(state: GeneratorState) -> dict[str, object]:
        return {
            "ideas": [{"name": state["name"], "value": generators[state["name"]](state["prompt"])}],
            "trace": [f"generate:{state['name']}"],
        }

    def filter_ideas(state: GenerateAndFilterState) -> dict[str, object]:
        kept = [idea for idea in state["ideas"] if rubric(idea)]
        discarded = [idea for idea in state["ideas"] if not rubric(idea)]
        return {
            "kept": kept,
            "discarded": discarded,
            "trace": ["filter"],
        }

    builder = StateGraph(GenerateAndFilterState)
    builder.add_node("generator", generate, retry_policy=retry_policy)
    builder.add_node("filter", filter_ideas, retry_policy=retry_policy)
    builder.add_conditional_edges(START, dispatch_generators, ["generator"])
    builder.add_edge("generator", "filter")
    builder.add_edge("filter", END)
    return builder.compile(checkpointer=checkpointer)


class TournamentAttempt(TypedDict):
    name: str
    value: str
    score: float


class TournamentRound(TypedDict):
    contenders: list[str]
    winner: str


class TournamentState(TypedDict):
    prompt: str
    attempts: Annotated[list[TournamentAttempt], operator.add]
    rounds: list[TournamentRound]
    winner: TournamentAttempt | None
    trace: Trace


class AttemptState(TypedDict):
    name: str
    prompt: str


def create_tournament_graph(
    attempts: Mapping[str, Callable[[str], str]],
    scorer: Callable[[str], float],
    *,
    checkpointer: BaseCheckpointSaver | None = None,
    retry_policy: RetryPolicy | None = None,
) -> CompiledStateGraph:
    """Generate attempts and select a winner through pairwise tournament rounds."""

    if not attempts:
        raise ValueError("tournament requires at least one attempt generator")

    def dispatch_attempts(state: TournamentState) -> list[Send]:
        return [Send("attempt", {"name": name, "prompt": state["prompt"]}) for name in attempts]

    def create_attempt(state: AttemptState) -> dict[str, object]:
        value = attempts[state["name"]](state["prompt"])
        return {
            "attempts": [{"name": state["name"], "value": value, "score": scorer(value)}],
            "trace": [f"attempt:{state['name']}"],
        }

    def judge(state: TournamentState) -> dict[str, object]:
        contenders = sorted(state["attempts"], key=lambda attempt: attempt["name"])
        rounds: list[TournamentRound] = []
        while len(contenders) > 1:
            next_round: list[TournamentAttempt] = []
            for index in range(0, len(contenders), 2):
                pair = contenders[index : index + 2]
                if len(pair) == 1:
                    next_round.append(pair[0])
                    rounds.append({"contenders": [pair[0]["name"]], "winner": pair[0]["name"]})
                    continue
                winner = max(pair, key=lambda attempt: (attempt["score"], attempt["name"]))
                rounds.append(
                    {
                        "contenders": [attempt["name"] for attempt in pair],
                        "winner": winner["name"],
                    }
                )
                next_round.append(winner)
            contenders = next_round
        return {"winner": contenders[0], "rounds": rounds, "trace": ["judge"]}

    builder = StateGraph(TournamentState)
    builder.add_node("attempt", create_attempt, retry_policy=retry_policy)
    builder.add_node("judge", judge, retry_policy=retry_policy)
    builder.add_conditional_edges(START, dispatch_attempts, ["attempt"])
    builder.add_edge("attempt", "judge")
    builder.add_edge("judge", END)
    return builder.compile(checkpointer=checkpointer)


class LoopUntilDoneState(TypedDict):
    value: str
    max_iterations: int
    iterations: int
    done: bool
    history: Trace


def create_loop_until_done_graph(
    step: Callable[[str, int], str],
    is_done: Callable[[str], bool],
    *,
    checkpointer: BaseCheckpointSaver | None = None,
    retry_policy: RetryPolicy | None = None,
) -> CompiledStateGraph:
    """Run a step until done or until max_iterations is reached."""

    def run_step(state: LoopUntilDoneState) -> dict[str, object]:
        next_iteration = state["iterations"] + 1
        next_value = step(state["value"], next_iteration)
        return {
            "value": next_value,
            "iterations": next_iteration,
            "done": is_done(next_value),
            "history": [next_value],
        }

    def should_continue(state: LoopUntilDoneState) -> Literal["step", "__end__"]:
        if state["done"] or state["iterations"] >= state["max_iterations"]:
            return "__end__"
        return "step"

    builder = StateGraph(LoopUntilDoneState)
    builder.add_node("step", run_step, retry_policy=retry_policy)
    builder.add_edge(START, "step")
    builder.add_conditional_edges("step", should_continue, {"step": "step", "__end__": END})
    return builder.compile(checkpointer=checkpointer)
