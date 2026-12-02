# Local Platform Consolidation — Implementation Record

## Target repository
`Napse-Digital/Naf-Sdk`

## Working branch
`feat/napse-local-platform-consolidation`

## Source revisions
- NAF architecture baseline: `627bca9da7c0893a3faaf5adb8a0d0bc0c3092c7`.
- Desktop source snapshot: `Napse-Digital/napse-digital-desktop@589358edc82bd53215b51d5a0b3411083d0f20f1`.
- Chavess vendored source pin: `gabriel-slchaves/chavess@955bd03810764b572409bf86f80f49c11842c87a`.

## Migration approach
The NAF remains the base repository. Desktop is imported under `apps/desktop`; original source repositories remain intact. Chavess source is vendored at `tooling/chavess` as an optional engineering tool. The local `.chavess/` directory is generated, ignored and disposable; it is not a product or development prerequisite.

The Desktop pnpm lockfile and package metadata are preserved. Its CI/release workflows are moved to repository-root workflow files and run with `apps/desktop` as working directory.

## Product invariant
The platform runs locally. External API calls (GitHub, OpenRouter, Anthropic, OpenAI and configured runtimes) are optional outbound connections initiated by local processes. There is no hosted Napse execution mode.

## Scope intentionally not claimed as complete
This migration does not make the planned Desktop agent runtime, chat streaming, GitHub OAuth/PR operations, MCP client, policy engine, approval center, memory views or provider routing fully operational. The Desktop source status remains the source of truth for those gaps. The NAF coding-agent graph also needs real Codex/Claude Code workers and evaluator evidence before being marked operational.

## Validation record
No test result may be inferred from GitHub object creation. Record exact local commands, tool versions and exit codes after a real checkout with the optional Chavess dependencies installed, if validating that integration.
