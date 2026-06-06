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
