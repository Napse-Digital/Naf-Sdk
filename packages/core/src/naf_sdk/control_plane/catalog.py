"""Bootstrap control-plane catalog for API, MCP and CLI read models.

Responsibility: provide deterministic F0 fixtures using canonical contracts so
frontend, CLI and MCP can align on shape before database-backed services exist.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from naf_sdk.contracts import (
    AgendaEvent,
    AgendaEventStatus,
    AgentSpec,
    AgentStatus,
    EvalManifest,
    EvalStatus,
    ModelSettings,
    WorkflowDefinition,
    WorkflowPattern,
    WorkflowStep,
    WorkflowStepKind,
)

_BASE_TIME = datetime(2026, 6, 8, 9, 0, tzinfo=UTC)


def _workflow_definitions() -> dict[str, WorkflowDefinition]:
    """Return workflow definitions reused by agents and agenda events."""

    return {
        "wf_atendimento": WorkflowDefinition(
            id="wf_atendimento",
            name="Atendimento inteligente",
            pattern=WorkflowPattern.CLASSIFY_AND_ACT,
            steps=(
                WorkflowStep(id="input", name="Entrada", kind=WorkflowStepKind.INPUT),
                WorkflowStep(
                    id="classify", name="Classificar intenção", kind=WorkflowStepKind.CLASSIFIER
                ),
                WorkflowStep(id="respond", name="Responder", kind=WorkflowStepKind.OUTPUT),
            ),
        ),
        "wf_vendas": WorkflowDefinition(
            id="wf_vendas",
            name="Qualificação de leads",
            pattern=WorkflowPattern.FANOUT_AND_SYNTHESIZE,
            steps=(
                WorkflowStep(id="input", name="Lead recebido", kind=WorkflowStepKind.INPUT),
                WorkflowStep(id="score", name="Pontuar lead", kind=WorkflowStepKind.AGENT),
                WorkflowStep(id="handoff", name="Enviar ao CRM", kind=WorkflowStepKind.TOOL),
            ),
        ),
        "wf_financeiro": WorkflowDefinition(
            id="wf_financeiro",
            name="Relatório financeiro semanal",
            pattern=WorkflowPattern.LOOP_UNTIL_DONE,
            steps=(
                WorkflowStep(id="collect", name="Coletar dados", kind=WorkflowStepKind.TOOL),
                WorkflowStep(
                    id="validate", name="Validar números", kind=WorkflowStepKind.VALIDATION
                ),
                WorkflowStep(id="deliver", name="Entregar resumo", kind=WorkflowStepKind.OUTPUT),
            ),
        ),
    }


def list_control_plane_agents() -> tuple[AgentSpec, ...]:
    """Return sample agents aligned to the canonical AgentSpec contract."""

    return (
        AgentSpec(
            id="agent_atendimento",
            name="Agente de Atendimento",
            description="Triagem e resposta inicial em canais conectados.",
            status=AgentStatus.ACTIVE,
            model_settings=ModelSettings(model="openrouter/gpt-4o-mini"),
            workflow_id="wf_atendimento",
            tool_connector_ids=("whatsapp-business", "notion"),
            eval_manifest_id="eval_atendimento",
        ),
        AgentSpec(
            id="agent_vendas",
            name="Agente Comercial",
            description="Qualificação de oportunidades e handoff para CRM.",
            status=AgentStatus.ACTIVE,
            workflow_id="wf_vendas",
            tool_connector_ids=("salesforce", "slack"),
            eval_manifest_id="eval_vendas",
        ),
        AgentSpec(
            id="agent_financeiro",
            name="Agente Financeiro",
            description="Relatórios e conferência operacional recorrente.",
            status=AgentStatus.BLOCKED,
            workflow_id="wf_financeiro",
            tool_connector_ids=("postgres", "google-drive"),
            eval_manifest_id="eval_financeiro",
        ),
        AgentSpec(
            id="agent_rascunho",
            name="Agente em rascunho",
            description="Exemplo bloqueado até manifesto de eval existir.",
            status=AgentStatus.DRAFT,
            workflow_id=None,
            tool_connector_ids=(),
            eval_manifest_id=None,
        ),
    )


def list_control_plane_eval_manifests() -> tuple[EvalManifest, ...]:
    """Return eval manifests used by activation gates in the control plane."""

    return (
        EvalManifest(
            id="eval_atendimento",
            agent_id="agent_atendimento",
            status=EvalStatus.PASSING,
            cases_path="tests/evals/agents/atendimento",
            baseline_path=".napse/evals/baselines/atendimento",
            thresholds={"accuracy": 0.86, "policy": 1.0},
            last_run_id="evalrun_atendimento_001",
        ),
        EvalManifest(
            id="eval_vendas",
            agent_id="agent_vendas",
            status=EvalStatus.PASSING,
            cases_path="tests/evals/agents/vendas",
            baseline_path=".napse/evals/baselines/vendas",
            thresholds={"accuracy": 0.84, "tool_selection": 0.9},
            last_run_id="evalrun_vendas_001",
        ),
        EvalManifest(
            id="eval_financeiro",
            agent_id="agent_financeiro",
            status=EvalStatus.BLOCKED,
            cases_path="tests/evals/agents/financeiro",
            baseline_path=".napse/evals/baselines/financeiro",
            thresholds={"accuracy": 0.9, "auditability": 1.0},
            last_run_id=None,
        ),
    )


def list_control_plane_agenda_events() -> tuple[AgendaEvent, ...]:
    """Return scheduled workflow events for the frontend agenda slice."""

    return (
        AgendaEvent(
            id="agenda_evt_weekly_finance",
            title="Relatório financeiro semanal",
            status=AgendaEventStatus.SCHEDULED,
            starts_at=_BASE_TIME + timedelta(days=1, hours=8),
            ends_at=_BASE_TIME + timedelta(days=1, hours=9),
            agent_id="agent_financeiro",
            workflow_id="wf_financeiro",
            metadata={"channel": "Slack", "visibility": "tenant"},
        ),
        AgendaEvent(
            id="agenda_evt_lead_review",
            title="Revisão de leads qualificados",
            status=AgendaEventStatus.RUNNING,
            starts_at=_BASE_TIME + timedelta(days=2, hours=5),
            ends_at=_BASE_TIME + timedelta(days=2, hours=6),
            agent_id="agent_vendas",
            workflow_id="wf_vendas",
            metadata={"priority": "high", "visibility": "tenant"},
        ),
        AgendaEvent(
            id="agenda_evt_support_check",
            title="Checagem de atendimento",
            status=AgendaEventStatus.SUCCEEDED,
            starts_at=_BASE_TIME + timedelta(days=3, hours=7),
            ends_at=_BASE_TIME + timedelta(days=3, hours=7, minutes=30),
            agent_id="agent_atendimento",
            workflow_id="wf_atendimento",
            metadata={"summary": "sem incidentes", "visibility": "tenant"},
        ),
        AgendaEvent(
            id="agenda_evt_blocked_eval",
            title="Ativação financeira bloqueada por eval",
            status=AgendaEventStatus.BLOCKED,
            starts_at=_BASE_TIME + timedelta(days=4, hours=4),
            ends_at=_BASE_TIME + timedelta(days=4, hours=5),
            agent_id="agent_financeiro",
            workflow_id="wf_financeiro",
            metadata={"blocker": "eval_manifest_not_passing", "visibility": "tenant"},
        ),
    )
