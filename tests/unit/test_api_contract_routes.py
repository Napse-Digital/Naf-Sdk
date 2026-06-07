"""Unit tests for contract-first FastAPI routes.

Responsibility: ensure the API exposes status, memory and connector contracts
without embedding runtime agent decisions in the web layer.
"""

import pytest
from fastapi.testclient import TestClient
from naf_api.app import create_app

pytestmark = pytest.mark.unit

HTTP_OK = 200


def test_status_route_exposes_internal_and_frontend_names():
    client = TestClient(create_app())

    response = client.get("/v1/status")

    assert response.status_code == HTTP_OK
    assert response.json()["internal_name"] == "NAF SDK"
    assert response.json()["frontend_branding"] == "Napse"


def test_memory_backend_route_lists_authorized_stores():
    client = TestClient(create_app())

    response = client.get("/v1/memory/backends")

    assert response.status_code == HTTP_OK
    assert [backend["id"] for backend in response.json()["backends"]] == [
        "postgres",
        "redis",
        "qdrant",
        "neo4j",
    ]


def test_workflows_route_lists_pattern_driven_definitions():
    client = TestClient(create_app())

    response = client.get("/v1/workflows")

    assert response.status_code == HTTP_OK
    workflows = response.json()["workflows"]
    assert [workflow["id"] for workflow in workflows] == [
        "wf_atendimento",
        "wf_vendas",
        "wf_financeiro",
    ]
    assert workflows[0]["pattern"] == "classify_and_act"
    assert [step["kind"] for step in workflows[0]["steps"]] == [
        "input",
        "classifier",
        "output",
    ]
    assert "edges" not in workflows[0]


def test_connectors_route_marks_adapters_as_planned():
    client = TestClient(create_app())

    response = client.get("/v1/connectors")

    assert response.status_code == HTTP_OK
    connectors = {connector["id"]: connector for connector in response.json()["connectors"]}
    assert connectors["whatsapp-business"]["implementation_status"] == "planned_adapter"


def test_agents_route_lists_eval_gated_agent_contracts():
    client = TestClient(create_app())

    response = client.get("/v1/agents")

    assert response.status_code == HTTP_OK
    agents = {agent["id"]: agent for agent in response.json()["agents"]}
    assert agents["agent_atendimento"]["eval_manifest_id"] == "eval_atendimento"
    assert agents["agent_financeiro"]["status"] == "blocked"


def test_eval_manifest_route_lists_activation_gates():
    client = TestClient(create_app())

    response = client.get("/v1/evals/manifests")

    assert response.status_code == HTTP_OK
    manifests = {manifest["id"]: manifest for manifest in response.json()["eval_manifests"]}
    assert manifests["eval_financeiro"]["status"] == "blocked"
    assert manifests["eval_atendimento"]["last_run_id"] == "evalrun_atendimento_001"


def test_agenda_events_route_lists_calendar_projection():
    client = TestClient(create_app())

    response = client.get("/v1/agenda/events")

    assert response.status_code == HTTP_OK
    events = {event["id"]: event for event in response.json()["events"]}
    assert events["agenda_evt_weekly_finance"]["agent_id"] == "agent_financeiro"
    assert events["agenda_evt_blocked_eval"]["status"] == "blocked"


def test_events_route_filters_canonical_audit_events():
    client = TestClient(create_app())

    response = client.get(
        "/v1/events",
        params={"event_type": "tool_call", "subject_id": "tool_notion", "limit": 1},
    )

    assert response.status_code == HTTP_OK
    events = response.json()["events"]
    assert [event["id"] for event in events] == ["evt_tool_call_notion_fetch"]
    assert events[0]["event_type"] == "tool_call"


def test_chat_threads_route_lists_canonical_threads():
    client = TestClient(create_app())

    response = client.get("/v1/chat/threads", params={"agent_id": "agent_atendimento", "limit": 1})

    assert response.status_code == HTTP_OK
    threads = response.json()["threads"]
    assert [thread["id"] for thread in threads] == ["thread_atendimento_ontem"]
    assert threads[0]["status"] == "resolved"


def test_chat_thread_route_returns_messages_and_turns():
    client = TestClient(create_app())

    response = client.get("/v1/chat/threads/thread_atendimento_ontem")

    assert response.status_code == HTTP_OK
    body = response.json()
    assert body["thread"]["id"] == "thread_atendimento_ontem"
    assert body["messages"][0]["role"] == "agent"
    assert body["turns"][-1]["status"] == "succeeded"


def test_chat_turns_route_lists_thread_turns():
    client = TestClient(create_app())

    response = client.get("/v1/chat/threads/thread_atendimento_ontem/turns")

    assert response.status_code == HTTP_OK
    assert [turn["id"] for turn in response.json()["turns"]] == [
        "turn_atendimento_1",
        "turn_atendimento_2",
        "turn_atendimento_3",
    ]
