# Chavess — Vendored Upstream Snapshot

- Upstream repository: https://github.com/gabriel-slchaves/chavess
- Source commit: 955bd03810764b572409bf86f80f49c11842c87a
- Vendored on: 2026-12-01
- Destination: tooling/chavess/

This directory contains the upstream Chavess Engineering CLI, runner, evaluator,
database package, MCP integration, UI, tests and reference documents.

The upstream .chavess example project state is intentionally not copied.
Napse has its own clean project contract in the repository-root .chavess/.
The upstream demo mission/task history is not part of this project.

Optional VPS/reverse-tunnel scripts and their deployment walkthroughs are not
included. Napse Digital is a local-only execution product; external APIs are
outbound connections initiated by local processes, not remote Napse execution.

To update the vendored harness, compare the upstream source commit, review the
diff independently, update this file, and run the Chavess CI/gates. Do not copy
an unreviewed upstream .chavess task database into the Napse project.
