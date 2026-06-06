"""Unit tests for canonical public contract models.

Responsibility: verify API, MCP, CLI and frontend-facing schemas are strict and
stable enough to be shared across surfaces.
"""

from datetime import UTC, datetime

import pytest
from naf_sdk.contracts import (
    AgendaEvent,
    AgendaEventStatus,
    AgentSpec,
    AgentStatus,
    ChatThread,
    ChatThreadStatus,
    ChatTurn,
    ChatTurnStatus,
    EvalManifest,
    EvalStatus,
    Event,
    EventType,
    MemoryItem,
    MemoryScope,
    Message,
    MessageRole,
    ModelSettings,
    ToolConnector,
    ToolConnectorStatus,
    WorkflowDefinition,
    WorkflowPattern,
    WorkflowRun,
    WorkflowRunStatus,
    WorkflowStep,
    WorkflowStepKind,
)
from pydantic import ValidationError

pytestmark = pytest.mark.unit

MIN_ACCURACY = 0.8


def test_contract_models_support_control_plane_shapes():
    workflow = WorkflowDefinition(
        id="wf_finance",
        name="Finance workflow",
        pattern=WorkflowPattern.CLASSIFY_AND_ACT,
        steps=(
            WorkflowStep(id="input", name="Input", kind=WorkflowStepKind.INPUT),
            WorkflowStep(id="agent", name="Agent", kind=WorkflowStepKind.AGENT),
        ),
    )
    agent = AgentSpec(
        id="agent_finance",
        name="Agente Financeiro",
        status=AgentStatus.BLOCKED,
        model_settings=ModelSettings(model="openrouter/gpt-4o-mini"),
        workflow_id=workflow.id,
        tool_connector_ids=("notion", "postgres"),
        eval_manifest_id="eval_finance",
    )
    run = WorkflowRun(
        id="run_1",
        workflow_id=workflow.id,
        status=WorkflowRunStatus.RUNNING,
        current_step_id="agent",
    )

    assert agent.model_settings.provider == "openrouter"
    assert run.workflow_id == workflow.id
    assert workflow.steps[1].kind == WorkflowStepKind.AGENT


def test_connector_memory_event_and_eval_contracts_are_explicit():
    connector = ToolConnector(
        id="notion",
        name="Notion",
        status=ToolConnectorStatus.CONNECTED,
        capabilities=("documents.read", "documents.write"),
    )
    memory = MemoryItem(
        id="mem_1",
        scope=MemoryScope.TENANT,
        content="Preferir contratos primeiro para frontend.",
        source="session",
    )
    event = Event(
        id="evt_1",
        event_type=EventType.CHECKPOINT,
        subject_id="run_1",
        message="Checkpoint completed",
    )
    eval_manifest = EvalManifest(
        id="eval_knowledge",
        agent_id="knowledge-management",
        status=EvalStatus.BLOCKED,
        cases_path="tests/evals/agents/knowledge-management",
        baseline_path=".napse/evals/baselines/knowledge-management",
        thresholds={"accuracy": MIN_ACCURACY},
    )

    assert connector.tenant_scoped is True
    assert memory.scope == MemoryScope.TENANT
    assert event.event_type == EventType.CHECKPOINT
    assert eval_manifest.thresholds["accuracy"] == MIN_ACCURACY


def test_agenda_event_contract_supports_calendar_projection():
    event = AgendaEvent(
        id="agenda_1",
        title="Relatório semanal",
        status=AgendaEventStatus.SCHEDULED,
        starts_at=datetime(2026, 6, 8, 9, 0, tzinfo=UTC),
        ends_at=datetime(2026, 6, 8, 10, 0, tzinfo=UTC),
        agent_id="agent_financeiro",
        workflow_id="wf_financeiro",
        metadata={"visibility": "tenant"},
    )

    assert event.status == AgendaEventStatus.SCHEDULED
    assert event.metadata["visibility"] == "tenant"


def test_chat_contracts_support_thread_messages_and_turns():
    user_message = Message(
        id="msg_user_1",
        thread_id="thread_1",
        role=MessageRole.USER,
        content="Resumo dos atendimentos de ontem.",
        created_at=datetime(2026, 6, 6, 18, 38, tzinfo=UTC),
    )
    agent_message = Message(
        id="msg_agent_1",
        thread_id="thread_1",
        role=MessageRole.AGENT,
        content="Vou montar o resumo e validar os números.",
        created_at=datetime(2026, 6, 6, 18, 39, tzinfo=UTC),
        metadata={"plan": [{"id": "step_1", "status": "running"}]},
    )
    turn = ChatTurn(
        id="turn_1",
        thread_id="thread_1",
        user_message_id=user_message.id,
        agent_message_id=agent_message.id,
        status=ChatTurnStatus.RUNNING,
    )
    thread = ChatThread(
        id="thread_1",
        title="Resumo de atendimentos",
        agent_id="agent_atendimento",
        status=ChatThreadStatus.ACTIVE,
        message_ids=(user_message.id, agent_message.id),
        current_turn_id=turn.id,
        created_at=user_message.created_at,
        updated_at=agent_message.created_at,
    )

    assert thread.status == ChatThreadStatus.ACTIVE
    assert agent_message.role == MessageRole.AGENT
    assert turn.user_message_id == user_message.id


def test_contracts_forbid_unknown_fields():
    with pytest.raises(ValidationError):
        AgentSpec(id="agent", name="Agent", unexpected=True)  # type: ignore[call-arg]
