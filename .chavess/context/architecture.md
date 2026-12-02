# Napse Platform — Architecture Context

## Runtime topology
- Electron Desktop runs locally.
- The Web interface, when enabled, is served locally and talks to the same local API.
- NAF API, workers, orchestrator, persistence and agent sessions run locally.
- NAF stays usable without Electron through its Python SDK, CLI, local API and MCP surfaces.
- Git operations on workspaces run locally. GitHub operations use the user's authorized external API connection.

## Providers and coding runtimes
- Model Provider Registry: Ollama (local), OpenRouter, Anthropic/Claude, OpenAI and future API providers.
- Coding Agent Runtime Registry: Codex and Claude Code as separate local runtimes.
- Model-provider API calls are outgoing connections from the local process. They are never represented as a hosted Napse runtime.
- Provider adapters must report capabilities, errors, usage and egress behavior.

## Harness boundary
- `tooling/chavess` pins the upstream Chavess Engineering implementation.
- `.chavess/` is the project-local engineering contract managed by that harness.
- `packages/napse-core` owns the NAF-facing adapter and translates approved harness operations into NAF contracts.
- `.napse/` remains NAF's operational context/runtime contract.

## Persistence and security
- Project state, mission state, session data and local history remain on-device by default.
- Credentials are stored using OS-backed secure storage where possible.
- Bind API services to loopback by default. Never expose a local runtime to LAN/WAN implicitly.
- External provider requests require explicit provider configuration and user-visible egress policy.
