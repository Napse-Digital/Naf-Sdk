# Napse Platform — Engineering Learnings

## Decisions
- Napse Digital is local-only; local execution does not preclude opt-in outgoing API connections.
- Provider adapters and coding-agent runtimes are distinct registries.
- NAF is the general agent framework. Chavess is the specialized engineering harness/toolkit.
- `.chavess/` governs implementation work; `.napse/` remains NAF's runtime/project operational contract.
- Never report a scaffold, mock or stub as a working integration.

## Reusable findings
- Desktop's pnpm project remains independently installable at `apps/desktop`; its GitHub Actions workflows must live under the repository root `.github/workflows`.
- The Chavess CLI is invoked as `pnpm chavess <command> --cwd <project>` from `tooling/chavess`.
