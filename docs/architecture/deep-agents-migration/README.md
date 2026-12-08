# NAF Deep Agents Migration

This specification governs the approved adoption of the Deep Agents Python SDK as the NAF agent harness.

## Documents
1. [Verified research](research.md)
2. [Architectural blueprint](blueprint.md)
3. [Requirements](requirements.md)
4. [Detailed design](design.md)
5. [Implementation tasks](tasks.md)
6. [Traceability and validation](validation.md)

## Execution branches
- Cleanup and runtime boundary: `refactor/deep-agents-cleanup` — GitHub issue #19.
- Deep Agents integration: `feat/deep-agents-runtime` — GitHub issue #20; created early from the cleanup planning commit `0f535436c8efe923c219ef724d841bdd56b5730a`. Merge/rebase the completed cleanup branch into it before implementation.

## Baseline
- Repository: `Napse-Digital/Naf-Sdk`
- Canonical base: `main`
- Baseline commit: `fe3ae8d26c13768bf4592abfe0fd3162bd6883ea`
- Do not use the remote default branch `codex/backend-cli-mcp-ci-memory` as a base: it is 91 commits behind and diverged from `main`.

## Governing principle
Napse owns the business capability, policies, durable domain state, approvals, audit, evaluation, and outcome measurement. Deep Agents supplies the agent harness. LangGraph remains the execution runtime for deterministic workflows and the underlying durable graph runtime.
