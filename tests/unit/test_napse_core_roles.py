"""Unit tests for Napse Core build-agent role contracts.

Responsibility: keep internal self-construction roles gated by eval manifests
before any build-time agent can be activated.
"""

import pytest
from napse_core import BuildAgentRole, default_build_agent_contracts

pytestmark = pytest.mark.unit


def test_default_build_agent_contracts_define_self_construction_roles():
    contracts = default_build_agent_contracts()
    roles = {contract.role for contract in contracts}

    assert roles == {
        BuildAgentRole.PLANNER,
        BuildAgentRole.GENERATOR,
        BuildAgentRole.EVALUATOR,
        BuildAgentRole.FIXER,
    }
    assert all(contract.requires_eval for contract in contracts)
    assert all(contract.checkpoint_required for contract in contracts)
    assert all(contract.sensitive_actions_require_approval for contract in contracts)


def test_evaluator_does_not_write_files():
    contracts = {contract.role: contract for contract in default_build_agent_contracts()}

    assert contracts[BuildAgentRole.EVALUATOR].may_write_files is False
    assert contracts[BuildAgentRole.GENERATOR].may_write_files is True
