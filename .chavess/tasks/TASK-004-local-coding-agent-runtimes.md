# TASK-004 — Local Codex / Claude Code Runtime Adapters

## Objective
Implement the first local process adapter slice for the NAF Coding Agent Runtime Registry.

## Scope
- Add Codex CLI and Claude Code CLI command adapters.
- Build local worktrees with argument-array Git invocation.
- Default to read-only/plan modes.
- Require explicit write approval for isolated worktrees.
- Require separate outbound API egress approval.
- Filter child process environment.
- Add unit tests and connect the NAF coding-agent graph behind `execution.enabled`.
- Preserve plan/handoff behavior when execution is not explicitly enabled.

## Gates
- Ruff format and lint.
- Pyright.
- Python unit tests, including the coding-agent graph and runtime adapter suites.
- Chavess audit.
- Independent review of policy gaps and CLI command flags.

## Status
IN PROGRESS. The runtime adapters and graph wiring are in the consolidation branch.
Persistent approval verification, live streaming/cancellation and a hardened
OS/network sandbox remain out of scope for this task and must not be presented as complete.
