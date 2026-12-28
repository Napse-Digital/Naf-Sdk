# NAF SDK — implementation continuity cache

This directory contains only rebuildable context for development agents working on this legacy repository.

- context/: cached summaries, repository understanding and source references.
- tasks/: local implementation notes and cached task context.
- memory/: development-agent learnings and session continuity only; not product-agent memory.
- progress.md: last implementation handoff.
- cache/ and locks/: disposable/generated coordination state when needed.

Historical decisions, missions, policies, eval definitions, configuration and original bootstrap scripts have been preserved outside this directory under docs/legacy/napse-workspace/. Do not recreate those directories in .napse/.

Normative Napse convention: https://github.com/Napse-Digital/napse/blob/main/docs/solution-engineering-architecture/implementation-continuity-cache.md
