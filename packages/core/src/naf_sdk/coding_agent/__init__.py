"""Local-first coding coordinator contracts and runtime adapters."""

from naf_sdk.coding_agent.routing import ScopeDecision, TargetAgent, classify_scope, route_worker
from naf_sdk.coding_agent.runtimes import (
    CodingRuntime,
    CodingRuntimePolicyError,
    CodingRuntimeRequest,
    CodingRuntimeResult,
    CodingWorktree,
    WorkspacePermission,
    build_runtime_command,
    prepare_coding_worktree,
    run_coding_runtime,
)

__all__ = [
    "CodingRuntime",
    "CodingRuntimePolicyError",
    "CodingRuntimeRequest",
    "CodingRuntimeResult",
    "CodingWorktree",
    "ScopeDecision",
    "TargetAgent",
    "WorkspacePermission",
    "build_runtime_command",
    "classify_scope",
    "prepare_coding_worktree",
    "route_worker",
    "run_coding_runtime",
]
