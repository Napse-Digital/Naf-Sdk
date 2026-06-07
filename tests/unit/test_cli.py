"""Unit tests for the stdlib argparse CLI package.

Responsibility: verify CLI commands expose shared contracts without adding
extra dependencies or framework logic inside the terminal surface.
"""

import pytest
from naf_cli.main import main

pytestmark = pytest.mark.unit

PLANNED_ADAPTER_EXIT_CODE = 2


def test_status_prints_napse_identity(capsys):
    exit_code = main(["status"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "@@@  NAPSE  @@@" in output
    assert "NOF especifica" in output


def test_memory_inspect_lists_four_backends(capsys):
    exit_code = main(["memory", "inspect"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "postgres: PostgreSQL" in output
    assert "neo4j: Neo4j" in output


def test_flow_visualize_lists_dynamic_patterns(capsys):
    exit_code = main(["flow", "visualize"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "fanout_and_synthesize" in output
    assert "loop_until_done" in output


def test_workflows_list_prints_canonical_definitions(capsys):
    exit_code = main(["workflows", "list"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "@@@  NAPSE  @@@" in output
    assert "wf_atendimento" in output
    assert "classify_and_act" in output
    assert "wf_financeiro" in output


def test_agents_list_prints_eval_gate_state(capsys):
    exit_code = main(["agents", "list"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "agent_atendimento" in output
    assert "eval=passing" in output
    assert "agent_rascunho" in output
    assert "eval=missing_manifest" in output


def test_eval_list_prints_manifests(capsys):
    exit_code = main(["eval", "list"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "eval_financeiro" in output
    assert "status=blocked" in output


def test_agenda_list_prints_scheduled_events(capsys):
    exit_code = main(["agenda", "list"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "agenda_evt_weekly_finance" in output
    assert "Relatório financeiro semanal" in output


def test_events_list_prints_and_filters_canonical_events(capsys):
    exit_code = main(
        ["events", "list", "--type", "tool_call", "--subject-id", "tool_notion", "--limit", "1"]
    )

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "@@@  NAPSE  @@@" in output
    assert "evt_tool_call_notion_fetch" in output
    assert "tool_call" in output
    assert "evt_checkpoint_progress" not in output


def test_chat_threads_list_prints_canonical_threads(capsys):
    exit_code = main(["chat", "threads", "--agent-id", "agent_atendimento", "--limit", "1"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "@@@  NAPSE  @@@" in output
    assert "thread_atendimento_ontem" in output
    assert "resolved" in output


def test_chat_show_prints_messages_and_turns(capsys):
    exit_code = main(["chat", "show", "thread_atendimento_ontem"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "msg_chat_1 [agent]" in output
    assert "turn_atendimento_3: succeeded" in output


def test_gates_lists_ci_contract_gate(capsys):
    exit_code = main(["gates"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "repository-map-updated" in output
    assert "pytest-contract" in output


def test_tools_list_prints_registry(capsys):
    exit_code = main(["tools", "list"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "whatsapp-business" in output
    assert "planned_adapter" in output


def test_tools_test_fails_for_planned_adapter(capsys):
    exit_code = main(["tools", "test", "whatsapp-business"])

    output = capsys.readouterr().out
    assert exit_code == PLANNED_ADAPTER_EXIT_CODE
    assert "adapter_not_implemented" in output


def test_reserved_commands_are_not_executable(capsys):
    exit_code = main(["run"])

    output = capsys.readouterr().out
    assert exit_code == PLANNED_ADAPTER_EXIT_CODE
    assert "contract-reserved" in output


def test_eval_run_remains_reserved(capsys):
    exit_code = main(["eval", "run"])

    output = capsys.readouterr().out
    assert exit_code == PLANNED_ADAPTER_EXIT_CODE
    assert "contract-reserved" in output
