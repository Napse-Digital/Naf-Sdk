"""Unit tests for deterministic LangGraph dynamic workflow patterns.

Responsibility: prove the six runtime builders work without LLM calls before
OpenRouter/LangSmith/Langfuse integrations are wired into later slices.
"""

import pytest
from naf_sdk.runtime.patterns import (
    create_adversarial_verification_graph,
    create_classify_and_act_graph,
    create_fanout_and_synthesize_graph,
    create_generate_and_filter_graph,
    create_loop_until_done_graph,
    create_tournament_graph,
)

pytestmark = pytest.mark.unit

EXPECTED_VERDICT_COUNT = 2
LONG_IDEA_MIN_LENGTH = 10
SUCCESS_ITERATIONS = 2
MAX_ITERATIONS = 3


def test_classify_and_act_routes_to_one_handler():
    graph = create_classify_and_act_graph(
        classifier=lambda task: "finance" if "invoice" in task else "support",
        handlers={
            "finance": lambda task: f"finance:{task}",
            "support": lambda task: f"support:{task}",
        },
    )

    result = graph.invoke({"task": "invoice overdue", "route": "", "result": "", "trace": []})

    assert result["route"] == "finance"
    assert result["result"] == "finance:invoice overdue"
    assert result["trace"] == ["classify:finance", "act:finance"]


def test_fanout_and_synthesize_accumulates_worker_results():
    graph = create_fanout_and_synthesize_graph(
        worker=lambda item: item.upper(),
        synthesizer=lambda results: ",".join(sorted(results)),
    )

    result = graph.invoke({"items": ["a", "b", "c"], "results": [], "summary": "", "trace": []})

    assert sorted(result["results"]) == ["A", "B", "C"]
    assert result["summary"] == "A,B,C"
    assert "synthesize" in result["trace"]


def test_adversarial_verification_fails_when_any_verifier_rejects():
    graph = create_adversarial_verification_graph(
        worker=lambda task: f"draft:{task}",
        verifiers={
            "policy": lambda draft: (True, f"policy ok for {draft}"),
            "quality": lambda _draft: (False, "missing evidence"),
        },
    )

    result = graph.invoke(
        {
            "task": "answer user",
            "draft": "",
            "verdicts": [],
            "passed": False,
            "report": "",
            "trace": [],
        }
    )

    assert result["draft"] == "draft:answer user"
    assert result["passed"] is False
    assert "missing evidence" in result["report"]
    assert len(result["verdicts"]) == EXPECTED_VERDICT_COUNT


def test_generate_and_filter_keeps_only_rubric_approved_ideas():
    graph = create_generate_and_filter_graph(
        generators={
            "short": lambda prompt: prompt,
            "long": lambda prompt: f"{prompt}-with-context",
        },
        rubric=lambda idea: len(idea["value"]) > LONG_IDEA_MIN_LENGTH,
    )

    result = graph.invoke({"prompt": "map", "ideas": [], "kept": [], "discarded": [], "trace": []})

    assert [idea["name"] for idea in result["kept"]] == ["long"]
    assert [idea["name"] for idea in result["discarded"]] == ["short"]


def test_tournament_selects_highest_scored_attempt_through_rounds():
    graph = create_tournament_graph(
        attempts={
            "alpha": lambda _prompt: "ok",
            "beta": lambda _prompt: "better",
            "gamma": lambda _prompt: "best-answer",
        },
        scorer=len,
    )

    result = graph.invoke(
        {"prompt": "solve", "attempts": [], "rounds": [], "winner": None, "trace": []}
    )

    assert result["winner"] == {"name": "gamma", "value": "best-answer", "score": 11}
    assert result["rounds"]
    assert result["trace"][-1] == "judge"


def test_loop_until_done_stops_on_success_before_max_iterations():
    graph = create_loop_until_done_graph(
        step=lambda value, iteration: f"{value}{iteration}",
        is_done=lambda value: value.endswith("12"),
    )

    result = graph.invoke(
        {"value": "", "max_iterations": 5, "iterations": 0, "done": False, "history": []}
    )

    assert result["value"] == "12"
    assert result["iterations"] == SUCCESS_ITERATIONS
    assert result["done"] is True
    assert result["history"] == ["1", "12"]


def test_loop_until_done_stops_at_max_iterations():
    graph = create_loop_until_done_graph(
        step=lambda value, _iteration: f"{value}x",
        is_done=lambda _value: False,
    )

    result = graph.invoke(
        {
            "value": "",
            "max_iterations": MAX_ITERATIONS,
            "iterations": 0,
            "done": False,
            "history": [],
        }
    )

    assert result["value"] == "xxx"
    assert result["iterations"] == MAX_ITERATIONS
    assert result["done"] is False
