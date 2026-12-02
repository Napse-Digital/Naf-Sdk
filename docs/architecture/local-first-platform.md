# Napse Platform — Local-First / Local-Only Architecture

## Product boundary

Napse Digital is a local application, not a hosted SaaS product. Desktop, local Web UI, NAF API, workers, agent orchestration, coding runtimes, local persistence and session history execute on the user's machine.

The product does not provide a remote execution mode for Napse agents. A local process may connect outward to an external API when the user explicitly configures and enables that integration.

## Local processes

- Electron Desktop is the native local shell and control plane.
- NAF API and workers bind to loopback by default.
- NAF runtime and coding agents run locally, in isolated workspaces/worktrees.
- Web UI, when enabled, is served locally and shares contracts and domain behavior with Desktop.
- Project data, mission state, agent sessions, logs and history persist locally by default.
- NAF remains independently usable through Python SDK, CLI, local API and MCP without Electron.

## External connections are not remote execution

| Connection | Process location | External interaction |
|---|---|---|
| Ollama | Local Napse process | Local HTTP API |
| OpenRouter | Local Napse process | Outbound model API |
| Anthropic / Claude API | Local Napse process | Outbound model API |
| OpenAI API | Local Napse process | Outbound model API |
| Codex | Local coding-agent runtime | Authenticated local runtime; may use configured OpenAI service |
| Claude Code | Local coding-agent runtime | Authenticated local runtime; may use configured Anthropic service |
| GitHub | Local Git / integration process | Outbound GitHub API and Git transport |

Model Provider Registry and Coding Agent Runtime Registry are separate abstractions. Codex and Claude Code are runtimes, not model IDs. External provider calls must be opt-in and show the provider, destination, mission and data-egress classification. The user must be able to disable cloud egress and continue using local capabilities.

## Data and secrets

- Keep credentials in OS-backed secure storage where supported.
- Never commit keys, tokens, cookies or machine-specific credentials.
- Redact secrets and sensitive payloads from logs.
- Do not silently fall back from local to cloud providers.
- Never send repository files or context to an external provider without policy authorization.

## Network binding

- Local API defaults to `127.0.0.1` / loopback.
- No implicit LAN or WAN listeners.
- MCP HTTP, if enabled, remains loopback-only unless a deliberate user action and access policy allow otherwise.
- Network access is capability-scoped, auditable and revocable.

## Repository layout

- `apps/desktop`: local Electron app imported from the Desktop source repository.
- `apps/web`: local Web alternative already in the NAF repository.
- `packages/core`: general agent runtime and framework.
- `packages/napse-core`: Napse-specific build-time integration, including an optional Chavess adapter.
- `tooling/chavess`: pinned vendored source of an optional engineering harness.
- `.chavess/`: ignored, generated, disposable local engineering context; not required by product runtime or development workflows.
- `.napse/`: NAF's canonical operational context, durable decisions, missions, evaluations and memory.

The separate pnpm package at `apps/desktop` remains independently lockfile-managed in this migration slice. A future shared UI package must be introduced without changing the local-only execution boundary.
