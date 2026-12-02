# Napse Digital Desktop

**Local control plane for the Napse Agent Framework · Electron · React · TypeScript**

The application is installed and executed on the user's machine. The Electron main process is the trusted local boundary for filesystem, Git, subprocesses, secure credential storage and external API connections. The renderer is a UI client, not a place to hold secrets or execute privileged operations.

## Local product model

- Napse API, NAF runtime, workers, local persistence and coding-agent processes run locally.
- The Web alternative is also served locally and uses the same local platform contracts.
- Git workspaces and worktrees are local.
- GitHub, OpenRouter, Anthropic/Claude and OpenAI are optional outbound API integrations.
- Ollama is accessed through its local API.
- Codex and Claude Code are local coding-agent runtimes, distinct from model providers.
- There is no hosted Napse execution mode and no silent cloud fallback.

See [Local Runtime](docs/architecture/local-runtime.md) and the root [Local-First Architecture](../../docs/architecture/local-first-platform.md).

## Current imported baseline

The source snapshot is `Napse-Digital/napse-digital-desktop@589358edc82bd53215b51d5a0b3411083d0f20f1`. Its working features and incomplete integrations are recorded in [Implementation Status](docs/implementation/STATUS.md). Importing code does not convert planned modules into delivered functionality.

## Development

Requires Node.js 24 and pnpm 12.24.0.

```powershell
corepack enable
git submodule update --init --recursive
pnpm install --frozen-lockfile
pnpm run dev
```

Validation:

```powershell
pnpm run typecheck
pnpm run test
pnpm run build
```

Run these commands from `apps/desktop`. The app retains its own pnpm lockfile during the consolidation stage.

## Security

- Keep renderer access behind the typed preload bridge.
- Store secrets with Electron safeStorage when supported; fail closed if unavailable.
- Never log tokens or raw secret material.
- Local APIs bind to loopback by default.
- External provider requests require visible, explicit egress authorization.

## Source and design documentation

- `SPEC.md` — product requirements and acceptance criteria.
- `docs/screens/` — 25 screen specifications.
- `docs/architecture/` — system, provider, GitHub and security architecture.
- `docs/adr/` — architectural decisions.
- `docs/reference/` — source blueprint preserved.
