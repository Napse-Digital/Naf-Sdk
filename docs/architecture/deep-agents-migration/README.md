# NAF Deep Agents Migration

This specification governs the approved adoption of the Deep Agents Python SDK as the NAF agent harness.

## Documents

1. [Verified research](research.md)
2. [Architectural blueprint](blueprint.md)
3. [Requirements](requirements.md)
4. [Detailed design](design.md)
5. [Implementation tasks](tasks.md)
6. [Traceability and validation](validation.md)

## Current execution state

- PR #21 merged into main on 2026-12-08. It integrated the runtime-boundary baseline, repository governance, CI and dependency-integrity controls. It did not add the Deep Agents package, change the lockfile, replace the runtime or remove Chavess.
- PR #22 merged into main on 2026-12-08. It aligned coding-agent task synchronization and persisted handoffs with GitHub Issues and Pull Requests.
- GitHub Issue #19 tracks the completed cleanup/runtime-boundary baseline; Issue #20 tracks the Deep Agents runtime integration that remains to be implemented.
- Branch refactor/deep-agents-cleanup and branch feat/deep-agents-runtime are synchronized with main at the time of this update. Continue from a fresh worktree based explicitly on main.

## Baseline

- Repository: Napse-Digital/Naf-Sdk
- Canonical branch: main
- Main HEAD verified while updating this document: c26d395579c814d609d7d05a0549fb30c946b4e0
- The GitHub repository default-branch setting still points to a stale divergent branch. Always select main explicitly; do not change the repository setting as part of this migration.

## Remaining runtime scope

Issue #20 remains open. The runtime work still needs a compatible pinned Deep Agents/LangChain/LangGraph dependency set, a framework-neutral NAF runtime adapter, policy/approval/memory/audit/checkpoint integration, a secure local sandbox, staged migration of one representative capability, and business evals. No Deep Agents runtime delivery should be inferred from the planning PRs.

Chavess remains available as an optional engineering harness. Retire or replace its capabilities only after equivalence and regression evidence.

## Governing principle

Napse owns the business capability, policies, durable domain state, approvals, audit, evaluation, and outcome measurement. Deep Agents supplies the agent harness. LangGraph remains the execution runtime for deterministic workflows and the underlying graph runtime.