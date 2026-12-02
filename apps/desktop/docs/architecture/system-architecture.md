# System Architecture — Napse Digital

## 1. Product boundary

Napse Digital is a local-only application. Electron Desktop, local Web UI, NAF
API, workers, orchestrator, persistence, agent sessions and coding-agent
processes execute on the user's machine. There is no hosted Napse execution
mode.

Local-only does not mean offline-only: the local application may call external
APIs after explicit configuration and user authorization.

## 2. Local processes

### Desktop main process
Owns privileged local capabilities: filesystem, Git, subprocesses, terminal/PTY,
OS-backed vault, local API lifecycle, provider API calls and egress enforcement.

### Preload
Exposes a small, typed and allowlisted IPC API. It does not expose generic IPC,
Node APIs, filesystem paths or arbitrary process handles.

### Renderer
React UI. Presents state, submits typed commands and renders events/streams.
It does not access filesystem, Git, credentials or provider APIs directly.

### NAF API and worker
Run locally and bind to loopback by default. They own agent runtime, orchestration,
mission state, persistence, policies and tool dispatch. They remain usable
without Electron through SDK, CLI, local API and MCP surfaces.

### Web
The Next.js UI is served locally and talks to the same local API/contracts as
Desktop. It is not a hosted alternative.

## 3. Domain boundaries

- Agent Registry and Lifecycle
- Missions and Workflows
- Providers and Coding Runtimes
- MCP and Tools
- Git / GitHub / Review
- Context / Memory / Events
- Governance / Approvals
- Results / Evidence / Evaluation

Domain behavior belongs in NAF or a shared domain service, not duplicated in
the renderer.

## 4. Local persistence and secrets

Git stores versionable project records. Local databases/indexes store sessions,
events, execution state and derived indexes. Secrets and machine preferences
remain local and use OS-backed encryption where available. If secure storage is
unavailable, sensitive operations fail closed.

## 5. External API egress

GitHub, OpenRouter, Anthropic/Claude and OpenAI are optional outbound
connections initiated by local processes. Ollama uses the local API. Egress
must identify provider, destination, mission, data categories and authorization.
No silent fallback from a local model to a remote provider.

## 6. Provider/runtime separation

- `ModelProviderPort`: model catalog, capabilities, inference/streaming, usage,
  provider health and cancellation.
- `AgentRuntimePort`: start, session events, pause/resume, cancel and inspect a
  local coding-agent process.
- Codex and Claude Code are Coding Agent Runtime Registry entries, not model
  providers.

## 7. Adapter boundaries

- `GitPort`: status, branches, worktrees, diff, commits and safe operations.
- `GitHubPort`: OAuth, repositories, issues, PRs, comments, reviews and checks.
- `ModelProviderPort`: model catalog, capabilities, chat/stream and usage.
- `CodingAgentRuntimePort`: Codex / Claude Code local process supervision.
- `McpClientPort`: connect, discover, call tool, read resource, list prompts.
- `PolicyPort`: evaluate action, grant and approval requirement.
- `EvidencePort`: register and verify result evidence.

## 8. First vertical slice

The first proven path is still the existing baseline:
App → Main/IPC → local Git workspace → `.napse/` → Todo Markdown → Git status.
Agent execution, chat, GitHub writes and approval gates are not yet represented
as completed merely because their interfaces are specified.
