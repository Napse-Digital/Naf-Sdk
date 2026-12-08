# ADR-0009: Adopt Deep Agents as the NAF Agent Harness

- **Status:** accepted — business decision authorized 2026-12-08; implementation pending
- **Date:** 2026-12-08
- **Decision owner:** Napse
- **Supersedes:** the Deep Agents deferral in ADR-0006 only; it does not supersede LangGraph workflow ownership.

## Context

NAF already uses LangGraph for six deterministic workflow patterns and a coding-agent coordinator. It also has NAF-owned memory, policy, event/audit and local execution adapters. Chavess is currently an optional engineering harness. Maintaining a proprietary general-purpose harness would duplicate capabilities now available in the Deep Agents SDK.

The current NAF lockfile is below the dependency floors of the current Deep Agents release. The published Deep Agents 0.7.46 package is Beta and requires a coordinated LangChain/LangGraph/LangSmith upgrade.

## Decision

1. Adopt the Deep Agents Python SDK as the standard harness for agentic, multi-step NAF work.
2. Keep LangGraph as the underlying runtime and as the engine for deterministic NAF workflows.
3. Keep LangChain as the agent/model/tool abstraction required by Deep Agents.
4. Build a framework-neutral NAF Runtime Contract and a Deep Agents adapter.
5. Keep Napse/NAF ownership of business capability, identity, tenant, policy, approval, durable memory, audit, evaluation, cost and outcome.
6. Keep NAF Memory as the durable knowledge authority. Do not introduce a parallel memory store by default.
7. Keep LangGraph checkpoints separate from NAF domain records and MemoryItems.
8. Keep Langfuse as the configured NAF platform observability standard, as required by the master prompt. LangSmith remains optional and must not silently replace Langfuse; NAF EventStore remains authoritative for audit.
9. Local-only execution is the default. No managed Deep Agents service or silent cloud fallback.
10. Host shell and unrestricted filesystem access are disabled unless an isolated sandbox backend passes security tests.
11. Keep NAF SDK runtime skills, Napse Core build-time skills and Deep Agents instruction skills as separate concepts; instruction files do not grant authorization.
12. Keep Model Provider Registry separate from Coding Agent Runtime Registry; Codex and Claude Code are local coding runtimes, not model providers.
13. Require a per-agent manifest, executable eval cases, versioned baseline and PASS gate before activation/release.
14. Chavess is retired only capability-by-capability after equivalence and regression evidence. Unique Napse engineering policies, gates and governance remain in NAF.

## Consequences

- The NAF dependency set must be upgraded and pinned against a tested Deep Agents release.
- The current `trace.py` LangSmith adapter must be reconciled with the canonical Langfuse observability decision.
- Framework-specific types stay inside the adapter/runtime implementation.
- NAF must map interrupts to its own approval lifecycle; an interrupt is not authorization.
- NAF must map framework events to its EventStore and execution IDs.
- The first migration is staged: cleanup/runtime boundary first, Deep Agents integration second.
- Business success is measured by total cost per approved outcome, quality, intervention and recovery, not agent-call speed alone.

## Alternatives considered

- **Continue a custom general-purpose harness:** rejected because it duplicates mature harness functionality and diverts capacity from business capabilities.
- **Replace LangGraph with Deep Agents:** rejected because Deep Agents itself uses LangGraph and NAF already has deterministic LangGraph workflows.
- **Use Managed Deep Agents:** rejected for the current local-first/self-hosted boundary.
- **Remove Chavess immediately:** rejected because capability equivalence has not been demonstrated.
- **Let Deep Agents own NAF memory, approval or audit:** rejected because these are NAF business/governance responsibilities.

## Rollout

- Branch A: `refactor/deep-agents-cleanup`, issue #19.
- Branch B: `feat/deep-agents-runtime`, issue #20, dependent on Branch A merge.
- Initial dependency pin target: `deepagents==0.7.46`; resolve and validate the exact compatible transitive set before release.
- Initial pilot: one non-coding business capability plus coding-agent regression.
- Rollback remains available until all acceptance evidence is approved.
