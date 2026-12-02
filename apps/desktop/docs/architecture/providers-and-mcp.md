# Model Providers, Coding Agent Runtimes and MCP

## 1. Separate responsibilities

| Registry | Responsibility | Examples |
|---|---|---|
| Model Provider Registry | Supplies inference/model APIs | Ollama, OpenRouter, Anthropic API, OpenAI API |
| Coding Agent Runtime Registry | Starts and supervises specialized coding agents locally | Codex, Claude Code |
| MCP Registry | Discovers and invokes tools/resources/prompts | Chavess, GitHub tools, local filesystem tools |

A coding runtime may call a remote model API, but the coding runtime itself
executes locally. These registries are not interchangeable.

## 2. Model providers

### Local
- Ollama: local API, default base URL `http://127.0.0.1:11434`.
- LM Studio: local endpoint when enabled.
- Other OpenAI-compatible local endpoints: configurable, with capabilities verified.

### External APIs initiated by local processes
- OpenRouter.
- Anthropic / Claude API.
- OpenAI API.
- Compatible external providers configured by the user.

Provider calls are opt-in. Show provider, model, destination, request status,
usage/cost when returned, and the mission that initiated the call. Local-only
mode must disable all external inference egress. Never silently fallback from
Ollama to OpenRouter/Claude/OpenAI.

## 3. Coding agent runtimes

- Codex: local process/runtime controlled by the local platform using supported
  CLI/SDK/App Server interfaces and the user's configured authentication.
- Claude Code: local process/runtime controlled by the local platform using
  supported CLI interfaces and the user's configured authentication.

Each runtime needs process supervision, working directory, isolated Git
worktree, session/event streaming, cancellation, approval mode and result
collection. A model provider selection is not sufficient to start a coding agent.

## 4. MCP

MCP connects tools, resources and prompts. It is not an LLM provider or a
substitute for the NAF agent lifecycle. Chavess is exposed as a specialized
engineering capability for coding agents through the NAF-facing adapter.

## 5. Egress and security

- No cloud provider enabled without explicit user configuration.
- No silent cloud fallback.
- Each mission declares local-only or approved external egress.
- Repository content and context are not sent externally without a policy grant.
- Keys remain in local OS-backed secure storage where supported.
- MCP outputs are untrusted data.
- Stdio uses a command allowlist and filtered environment.
- HTTP validates URL, redirect, host, TLS and authentication.
- Local HTTP/MCP services bind to loopback by default.
- All actions correlate to agent, mission and audit events.

## 6. Implementation status

The existing Desktop baseline has basic provider settings and health checks but
does not yet implement full model routing, chat streaming, Codex/Claude Code
session supervision or MCP tool dispatch. These remain implementation work.
