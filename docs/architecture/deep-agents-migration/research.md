# Verified Research — Deep Agents Adoption

## 1. Core problem analysis

NAF currently combines deterministic LangGraph workflow execution, a custom coding-agent coordinator, NAF-owned memory and audit services, and an optional Chavess engineering harness. The business requirement is not to own another general-purpose agent harness; it is to deliver reusable, governed operational capabilities with measurable cost and quality. Deep Agents is adopted to replace duplicated harness responsibilities, not to become the owner of Napse's business processes.

## 2. Current NAF evidence

Baseline inspected: `main` at `fe3ae8d26c13768bf4592abfe0fd3162bd6883ea`.

| Evidence | Observed state | Migration implication |
|---|---|---|
| `packages/core/pyproject.toml` | Direct dependencies include LangGraph, LangChain Core, LangSmith, Pydantic and psycopg. | The ecosystem is already foundational, not a greenfield dependency. |
| `uv.lock` | Locked versions: langchain-core 1.4.0, langgraph 1.2.4, langsmith 0.8.9. | These are below the current Deep Agents dependency floors. |
| `runtime/patterns.py` | Six deterministic LangGraph builders exist. | Preserve them; they are not harness duplication. |
| `runtime/compiler.py` | WorkflowDefinition compiles through injected adapters into the six builders. | Keep workflow topology and NAF contracts owned by NAF. |
| `runtime/coding_agent/graph.py` | A NAF-owned coordinator handles scope, repository understanding, memory retrieval, context packs, routing, execution and evaluation. | Preserve NAF policy/context/memory ownership; replace only agent-loop/harness responsibilities where justified. |
| `coding_agent/runtimes.py` | Local Codex/Claude CLI adapters enforce worktree, permission, egress and credential checks. | Treat these as execution adapters; do not assume Deep Agents automatically replaces every capability. |
| `napse_core/chavess_adapter.py` and `tooling/chavess/` | Chavess is an optional, allowlisted engineering CLI integration with separately vendored source. | Inventory capability equivalence before retirement. |
| `observability/trace.py` | Current implementation has a vendor-neutral trace contract with opt-in LangSmith client; the master prompt locks Langfuse as the platform observability stack and Compose includes Langfuse services. | Reconcile the implementation with the canonical Langfuse decision; LangSmith must not silently replace it. NAF EventStore remains audit authority. |
| `observability/events.py` | NAF EventStore supports tenant-scoped durable events. | Harness traces cannot replace NAF audit records. |

The repository's remote default branch is currently `codex/backend-cli-mcp-ci-memory`, while the canonical `main` branch is 91 commits ahead and has diverged. This plan deliberately uses `main`; it does not change repository settings.

## 3. Verified Deep Agents facts

1. The current Deep Agents Python package manifest identifies version `0.7.46`, Python `>=3.11`, and the project classifies the package as Beta. Its dependency floors include `langchain>=1.5.2,<2.0.0`, `langchain-core>=1.9.2,<2.0.0`, `langgraph>=1.2.25,<2.0.0`, and `langsmith>=0.16.9`; it also declares `langchain-anthropic>=1.9.0,<2.0.0` and `langchain-google-genai>=4.4.3,<5.0.0` as required dependencies. [cite:1]
2. Deep Agents is an open-source, model-agnostic harness layered on LangChain and LangGraph. It provides planning, context management, filesystem operations, subagent delegation, skills, memory and human-in-the-loop capabilities. [cite:2]
3. The documented `create_deep_agent` API supports injected tools, backends, filesystem permissions, interrupts, checkpointers, stores and middleware. Its default tool surface includes filesystem tools, `execute` and `task`; `execute` requires a backend implementing `SandboxBackendProtocol`. [cite:3]
4. Deep Agents' architecture describes LangGraph as the runtime for state, checkpoints, streaming and interrupts; LangChain provides the agent abstraction; Deep Agents assembles the opinionated harness and middleware. [cite:4]
5. LangGraph 1.2.25 is published as a production/stable package and requires LangChain Core >=1.4.7. Deep Agents' higher dependency floor therefore governs the compatible set. [cite:5]
6. Release notes show Deep Agents 0.7.46 was released on 2026-12-07 and continues to receive dependency-floor and bug-fix changes. Pinning and regression evaluation are appropriate during initial adoption. [cite:6]

## 4. Technology decision

| Technology / pattern | Decision | Evidence-based rationale |
|---|---|---|
| Deep Agents Python SDK | Adopt as the standard agent harness. | Provides the long-horizon agent loop, context management, delegation and extensible backends. [cite:2] |
| LangChain | Retain as the agent/model/tool abstraction beneath Deep Agents. | Deep Agents uses LangChain's agent construction layer. [cite:4] |
| LangGraph | Retain. | It remains the execution substrate for Deep Agents and the existing deterministic NAF workflows. [cite:4][cite:5] |
| NAF Runtime Adapter | Build and own. | Protects NAF contracts, policy and persistence from framework-specific types. This is a NAF design requirement, not a capability supplied automatically by Deep Agents. |
| NAF Memory and EventStore | Retain as authoritative. | Current NAF already has tenant-scoped memory and durable events; duplicate stores would fragment business truth. |
| Langfuse / LangSmith | Langfuse remains the NAF platform observability standard; LangSmith remains optional and must not be enabled implicitly. | The master prompt specifies Langfuse, while current `trace.py` uses opt-in LangSmith. Cleanup must resolve this implementation/documentation gap. NAF EventStore remains the durable audit authority. |
| Chavess | Retire only after capability mapping and evidence. | Current Chavess is optional and specialized; some of its task/gate semantics are NAF-owned and must be retained independently. |

## 5. Business and operational risks

- **Value displacement:** faster agent construction is not equivalent to lower cost per approved business outcome.
- **Vendor coupling:** exposing Deep Agents or LangChain objects in NAF contracts would make business operations depend on framework internals.
- **State fragmentation:** Deep Agents memory, LangGraph checkpoints, NAF MemoryItems and NAF domain records must not become competing sources of truth.
- **Security:** filesystem permissions govern built-in filesystem tools; they are not a substitute for backend isolation. Shell execution must not run on the host by default. [cite:3]
- **Tenant leakage:** every tool, backend, memory resolver and checkpoint namespace must be tenant-scoped.
- **Beta churn:** the current SDK is Beta and its dependency floors move. Pin the initial integration and test upgrades deliberately. [cite:1][cite:6]
- **Over-agentification:** deterministic eligibility, approval, status, accounting and transaction steps remain deterministic NAF operations.

## 6. Verified sources

- [1] https://github.com/langchain-ai/deepagents/blob/main/libs/deepagents/pyproject.toml — current package version, Python support, dependency floors and Beta classifier.
- [2] https://docs.langchain.com/oss/python/deepagents/overview — Deep Agents capabilities, SDK deployment model and relationship to LangChain/LangGraph.
- [3] https://reference.langchain.com/python/deepagents/graph/create_deep_agent — API surface, default tools, backend, permissions, interrupts and checkpointer behavior.
- [4] https://github.com/langchain-ai/deepagents/blob/main/libs/ARCHITECTURE.md — ownership of harness, agent abstraction and runtime layers.
- [5] https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/pyproject.toml — LangGraph current package metadata and dependencies.
- [6] https://github.com/langchain-ai/deepagents/releases — release history, current version and recent dependency changes.
- [7] https://github.com/Napse-Digital/Naf-Sdk/tree/fe3ae8d26c13768bf4592abfe0fd3162bd6883ea — NAF baseline commit.
- [8] https://github.com/Napse-Digital/Naf-Sdk/blob/fe3ae8d26c13768bf4592abfe0fd3162bd6883ea/docs/adr/ADR-0006-langgraph-coding-agent.md — accepted historical decision to defer Deep Agents.
- [9] https://github.com/Napse-Digital/Naf-Sdk/blob/fe3ae8d26c13768bf4592abfe0fd3162bd6883ea/packages/core/src/naf_sdk/runtime/patterns.py — six deterministic builders.
- [10] https://github.com/Napse-Digital/Naf-Sdk/blob/fe3ae8d26c13768bf4592abfe0fd3162bd6883ea/packages/core/src/naf_sdk/runtime/coding_agent/graph.py — NAF coding-agent coordinator.
- [11] https://github.com/Napse-Digital/Naf-Sdk/blob/fe3ae8d26c13768bf4592abfe0fd3162bd6883ea/packages/core/src/naf_sdk/coding_agent/runtimes.py — local coding CLI execution and policy controls.
- [12] https://github.com/Napse-Digital/Naf-Sdk/blob/fe3ae8d26c13768bf4592abfe0fd3162bd6883ea/packages/napse-core/src/napse_core/chavess_adapter.py — optional Chavess adapter.
- [13] https://github.com/Napse-Digital/Naf-Sdk/blob/fe3ae8d26c13768bf4592abfe0fd3162bd6883ea/packages/core/src/naf_sdk/observability/events.py — NAF durable EventStore.
- [14] https://github.com/Napse-Digital/Naf-Sdk/blob/fe3ae8d26c13768bf4592abfe0fd3162bd6883ea/docs/prompts/NAF_SDK_MASTER_PROMPT.md — canonical repo policy, locked stack, Langfuse observability, provider/runtime separation and per-agent eval gates.
- [15] https://github.com/Napse-Digital/Naf-Sdk/blob/fe3ae8d26c13768bf4592abfe0fd3162bd6883ea/.napse/evals/README.md — mandatory agent eval manifest, cases, baseline and PASS contract.
- [16] https://github.com/Napse-Digital/Naf-Sdk/blob/fe3ae8d26c13768bf4592abfe0fd3162bd6883ea/.napse/evals/agents/knowledge-management.yaml — existing blocked agent eval manifest.

## 7. Evidence limitations

- Notion canonical PRD and technical specification were not retrievable in this session; the workspace search returned only the default Welcome page. No Notion state was changed.
- No Linear connector is available in this session; Linear issue comments and project status were not verified or updated.
- GitHub repository inspection is remote. Local worktrees, uncommitted changes and local Chavess SQLite state were not inspected.
- Package metadata and official documentation are current at research time; compatibility must be confirmed by resolving the lockfile and running the repository CI.
