"""Unit tests for deterministic control-plane read models.

Responsibility: verify F0 catalogs expose canonical contracts with predictable
filtering before database-backed services exist.
"""

import pytest
from naf_sdk.contracts import (
    ChatThreadStatus,
    ChatTurnStatus,
    EventType,
    MessageRole,
    WorkflowPattern,
    WorkflowStepKind,
)
from naf_sdk.control_plane import (
    get_control_plane_chat_thread,
    list_control_plane_chat_threads,
    list_control_plane_chat_turns,
    list_control_plane_events,
    list_control_plane_workflows,
)

pytestmark = pytest.mark.unit


def test_control_plane_workflows_are_deterministic_and_pattern_driven():
    workflows = list_control_plane_workflows()

    assert [workflow.id for workflow in workflows] == [
        "wf_atendimento",
        "wf_vendas",
        "wf_financeiro",
    ]
    assert workflows[0].pattern == WorkflowPattern.CLASSIFY_AND_ACT
    assert [step.kind for step in workflows[0].steps] == [
        WorkflowStepKind.INPUT,
        WorkflowStepKind.CLASSIFIER,
        WorkflowStepKind.OUTPUT,
    ]
    assert "edges" not in workflows[0].model_dump()


def test_control_plane_events_cover_audit_log_categories():
    events = list_control_plane_events()

    assert [event.id for event in events[:2]] == [
        "evt_audit_lock_created",
        "evt_checkpoint_progress",
    ]
    assert {event.event_type for event in events} >= {
        EventType.AUDIT,
        EventType.CHECKPOINT,
        EventType.EVAL,
        EventType.TOOL_CALL,
        EventType.WORKFLOW,
    }


def test_control_plane_events_filter_by_type_subject_and_limit():
    events = list_control_plane_events(
        event_type=EventType.TOOL_CALL,
        subject_id="tool_notion",
        limit=1,
    )

    assert len(events) == 1
    assert events[0].id == "evt_tool_call_notion_fetch"
    assert events[0].payload["surface"] == "interna"


def test_control_plane_chat_threads_are_deterministic_and_filterable():
    threads = list_control_plane_chat_threads(agent_id="agent_atendimento", limit=1)

    assert len(threads) == 1
    assert threads[0].id == "thread_atendimento_ontem"
    assert threads[0].status == ChatThreadStatus.RESOLVED


def test_control_plane_chat_thread_detail_includes_messages_and_turns():
    detail = get_control_plane_chat_thread("thread_atendimento_ontem")

    assert detail is not None
    thread, messages, turns = detail
    assert thread.message_ids[0] == "msg_chat_1"
    assert [message.role for message in messages[:2]] == [MessageRole.AGENT, MessageRole.USER]
    assert turns[-1].status == ChatTurnStatus.SUCCEEDED
    assert turns[-1].agent_message_id == "msg_chat_7"


def test_control_plane_chat_turns_filter_by_thread():
    turns = list_control_plane_chat_turns("thread_atendimento_ontem")

    assert [turn.id for turn in turns] == [
        "turn_atendimento_1",
        "turn_atendimento_2",
        "turn_atendimento_3",
    ]
