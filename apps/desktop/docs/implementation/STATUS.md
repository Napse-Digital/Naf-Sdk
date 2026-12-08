# Implementation Status — Imported Desktop Baseline

> This status describes the source snapshot imported from
> `Napse-Digital/napse-digital-desktop@589358edc82bd53215b51d5a0b3411083d0f20f1`.
> Moving files into the NAF monorepo does not mark features as complete.

| Module | Status | Evidence / limitation |
|---|---|---|
| Electron shell | Partial | Main, Preload, Renderer and electron-vite scaffold |
| Navigation | Partial | Sidebar and screen shells exist |
| Local Git workspace | Basic implemented | Select repo and persist local workspace |
| `.napse/` initialization | Basic implemented | Workspace service |
| Todo Markdown/YAML | Basic implemented | Create/list/update status |
| Git status | Basic implemented | Local Git service |
| Provider settings and health checks | Basic implemented | Settings and connectivity checks; not full model routing |
| Local secret vault | Basic implemented | Electron safeStorage when supported; fail closed if unavailable |
| GitHub Device Flow authentication | Migrated; pending CI validation | Device Flow, refresh-token lifecycle, encrypted token storage, profile and installed-repository listing are wired through Main/Preload/Renderer. No live OAuth test was performed. |
| GitHub Issues / PR operations | Not implemented | Authentication does not yet create or mutate Issues, Project items, branches or PRs. |
| Review Center | Not implemented | Spec and screen docs only |
| MCP client runtime | Not implemented | Dependency/spec; integration still pending |
| Agent runtime / CLI / PTY | Not implemented | Contracts and docs only |
| Chat / streaming | Not implemented | Requires a real runtime and provider router |
| NAF intake preview bridge | Desktop adapter migrated; backend pending | Typed IPC, strict request/response validation and loopback-only `POST /v1/intake/preview`; endpoint not found in current NAF main. |
| NAF intake preview bridge | Desktop adapter migrated; backend pending | Typed IPC, strict request/response validation and loopback-only `POST /v1/intake/preview`; endpoint not found in current NAF main. |
| Missions / workflows | Not implemented | Screens and product spec only |
| Policy Engine / approvals | Not implemented | Normative docs only |
| Knowledge / context / memory UI | Not implemented | Spec only |
| Finance / quality / asset promotion | Not implemented | Spec only |

## Local product invariant

The Desktop is a local application. The local NAF API, workers, persistence,
agent processes and coding runtimes are expected to run on the user's machine.
GitHub, OpenRouter, Anthropic/Claude and OpenAI are optional outbound APIs
accessed by local processes. Ollama is local. Codex and Claude Code are local
coding-agent runtimes. This is not a remote Napse execution product.

## Migration status

- [x] Desktop source snapshot copied under `apps/desktop`.
- [x] Original `SPEC.md`, 25 screen specs, docs, Electron services, pnpm lockfile and tests preserved.
- [x] Root-level CI/release workflow definitions added for the nested app.
- [ ] Desktop checks re-run from the consolidated checkout.
- [x] GitHub Device Flow and NAF intake preview adapter code migrated from the former Desktop repository.
- [ ] NAF `/v1/intake/preview` endpoint implemented and contract-tested in NAF API.
- [x] GitHub Device Flow and NAF intake preview adapter code migrated from the former Desktop repository.
- [ ] NAF `/v1/intake/preview` endpoint implemented and contract-tested in NAF API.
- [ ] Local API supervisor lifecycle and authenticated intake endpoint implemented.
- [ ] GitHub Issue/Project write adapter, MCP, chat, approval and provider routing integrations implemented.
- [ ] Shared UI package connected to both `apps/desktop` and `apps/web`.

## Toolchain

- Node.js 24 recommended.
- pnpm 12.24.0, pinned in `apps/desktop/package.json`.
- Run `pnpm install --frozen-lockfile`, `pnpm run typecheck`,
  `pnpm run test` and `pnpm run build` from `apps/desktop`.

## Validation policy

A module becomes implemented only when code, real integration, tests, screen
documentation and acceptance criteria are demonstrated. Record exact command,
environment and exit code. Connectivity checks do not prove inference,
tool-calling or streaming.
