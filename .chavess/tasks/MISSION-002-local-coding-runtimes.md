# MISSION-002 — Local Coding-Agent Runtimes

## Objective
Replace the NAF coding worker's plan-only/handoff-only behavior with explicit,
governed local process adapters for Codex CLI and Claude Code.

## Product constraints
- Runtime executes on the user's machine.
- No hosted Napse execution or silent cloud fallback.
- Local-only inference is the default.
- Outbound API egress requires an explicit approval record.
- Writable work requires a separate approval and isolated Git worktree.
- Chavess remains the mandatory harness and engineering toolkit.

## Definition of done
- [ ] Codex CLI adapter runs locally with read-only by default.
- [ ] Claude Code adapter runs locally with plan mode by default.
- [ ] A write mission cannot run without an approval ID and isolated worktree.
- [ ] External egress cannot run without a separate approval ID.
- [ ] The NAF graph executes only when `execution.enabled` is explicitly true.
- [ ] An enabled mission fails evaluation unless the process exits successfully.
- [ ] Unit tests cover command construction, isolation, approvals, timeout and process outcomes.
- [ ] Chavess audit and quality gates are recorded.
- [ ] Residual security and API/UI integration gaps are documented.
