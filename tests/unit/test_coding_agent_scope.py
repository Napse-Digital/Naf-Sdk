"""Behavior tests for coding-agent scope classification and worker routing."""

import pytest
from naf_sdk.coding_agent import TargetAgent, classify_scope, route_worker

pytestmark = pytest.mark.unit


def test_backend_scope_routes_to_codex():
    decision = classify_scope("Add FastAPI endpoint and MCP descriptor for memory items")

    assert decision.primary_scope == "backend"
    assert decision.target_agent == TargetAgent.CODEX
    assert "apps/api/**" in decision.allowed_scope


def test_frontend_scope_routes_to_claude():
    decision = classify_scope("Build the Napse Studio settings page in apps/web")

    assert decision.primary_scope == "frontend"
    assert decision.target_agent == TargetAgent.CLAUDE
    assert "apps/api/**" in decision.forbidden_scope
    assert "packages/core/**" in decision.forbidden_scope


def test_shared_contract_scope_routes_to_shared():
    decision = classify_scope("Update packages/shared and contracts consumed by web and API")

    assert decision.primary_scope == "shared"
    assert decision.target_agent == TargetAgent.SHARED
    assert route_worker(decision) == TargetAgent.SHARED
