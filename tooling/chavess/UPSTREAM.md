# Chavess — Vendored Upstream Snapshot

- Upstream repository: https://github.com/gabriel-slchaves/chavess
- Source commit: 955bd03810764b572409bf86f80f49c11842c87a
- Vendored on: 2026-12-01
- Last checked against upstream main: 2026-12-02
- Role: optional software-engineering harness; not a NAF runtime dependency
- Destination: tooling/chavess/

This directory contains the upstream Chavess Engineering CLI, runner, evaluator,
database package, MCP integration, UI, tests and reference documents.

The upstream .chavess example project state is intentionally not copied.
Chavess generates a fresh, disposable .chavess/ workspace only when a developer
chooses to initialize the optional harness. No generated context or database is
a source of truth for NAF agents, product architecture, requirements or memory.

Optional VPS/reverse-tunnel scripts and their deployment walkthroughs are not
included. Napse Digital is a local-only execution product; external APIs are
outbound connections initiated by local processes, not remote Napse execution.

NAF SDK owns agent identity, construction, capabilities, configuration,
runtime, governance and persistent agent memory. Chavess is only an optional
engineering tool. NAF, Desktop, Web and their normal development workflows must
remain usable if Chavess is unavailable or removed.

To update the vendored harness, compare the upstream source commit, review the
diff independently, update this file, and run the Chavess CI/gates. Do not copy
an unreviewed upstream .chavess task database into the Napse project. The
scheduled upstream-check workflow only reports a candidate; it never copies
upstream code automatically.
