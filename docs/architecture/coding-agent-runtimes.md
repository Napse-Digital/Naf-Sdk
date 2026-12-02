# Local Coding-Agent Runtime Registry

## Boundary

The NAF remains a general agent framework. Coding agents are one specialization.
The NAF coding coordinator selects a local runtime and passes a scoped mission
to it. Chavess remains the mandatory engineering harness and specialized
engineering toolkit; it is not replaced by Codex or Claude Code.

## Runtime adapters included in this slice

- **Codex CLI** — local process invocation using \`codex exec --json\`, with
  JSONL event extraction, local OSS provider mode for Ollama/LM Studio, and
  Codex's read-only or workspace-write sandbox mode.
- **Claude Code CLI** — local process invocation using print mode, JSON output
  and \`plan\` or \`acceptEdits\` permission mode. Local-only inference requires
  a loopback Anthropic-compatible endpoint.

Both processes start on the user's machine. They are not remote workers.

## Default behavior

The coding graph preserves its previous plan/handoff behavior unless the
incoming mission includes \`execution.enabled: true\`.

When execution is enabled:
- Runtime selection follows the existing NAF routing decision.
- Read-only is the default permission.
- Local-only Codex uses the configured local Ollama/LM Studio provider.
- Local-only Claude Code requires an explicit loopback model base URL.
- Execution has a bounded timeout.
- Child processes receive a filtered environment; provider credentials are only
  passed when explicitly named and external egress has been authorized.
- Runtime status, command, workspace, event summary, exit code and duration are
  returned as an execution artifact.
- An unsuccessful or blocked runtime causes the coding evaluation to fail.

## Writable execution and Git isolation

A writable mission must:
1. Declare \`permission: workspace_write\`.
2. Carry \`approved_write: true\` and a non-empty \`write_approval_id\`.
3. Run in an isolated worktree below \`.napse/worktrees/<mission-id>\`.

When no explicit workspace is supplied, the adapter creates the worktree using
local \`git worktree add -b agent/<mission-id>\`. It never writes directly into
the active checkout by default. The runtime command is executed without a shell
and is bounded by a timeout.

The approval ID is a required record from the caller, not proof that the
persistent Approval Center verified it. Wiring the runtime to a trusted,
durable Policy/Approval service is still required before exposing writable
missions through the Desktop UI.

## External egress

External API egress requires \`allow_external_egress: true\` and a non-empty
\`external_egress_approval_id\`. Credentials are filtered to an explicit
allowlist and must be explicitly named in the mission configuration.

OpenRouter, Anthropic/Claude API and OpenAI remain Model Provider Registry
integrations. Codex and Claude Code remain Coding Agent Runtime Registry
entries. This adapter does not claim that Codex is configured to route through
OpenRouter; that requires a separately tested provider configuration.

## Limitations to close in later phases

- Process invocation is synchronous in this slice. Codex JSONL events are
  parsed after process completion; live streaming/cancellation belongs to the
  worker/session integration.
- The current approval identifier is not yet resolved against a persistent
  Policy Engine / Approval Center.
- Local-model endpoint configuration does not by itself create OS-level network
  isolation for arbitrary tools executed by a coding agent. A hardened sandbox
  and explicit network policy must precede unattended execution.
- The worker/API and Desktop IPC do not yet expose the full runtime contract.
- Evaluation verifies runtime completion, not patch correctness or task quality;
  independent Chavess gates and review remain mandatory.
