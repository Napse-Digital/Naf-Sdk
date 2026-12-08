# Architectural Blueprint — NAF Deep Agents Runtime

## 1. Core objective

Adopt Deep Agents as the default harness for NAF agents while keeping Napse's business capability, NAF domain contracts, policy, approvals, durable memory, audit, evaluation and outcome accounting under Napse control. Success means NAF can run an agent through a replaceable harness without changing the business contract or deterministic workflow definitions.

## 2. Business scope and boundaries

### In scope
- One NAF-owned execution contract that can host Deep Agents.
- Deep Agents as the standard harness for agentic, multi-step work.
- LangGraph for deterministic workflow patterns and the underlying durable runtime.
- NAF-owned model/tool resolution, tenant context, policy, memory, approval, audit and evaluation.
- A secure local-first execution backend, with no silent local-to-cloud fallback.
- Migration of one representative capability before broader rollout.
- Capability-equivalence review before Chavess retirement.

### Out of scope
- Managed Deep Agents or hosted LangGraph execution.
- Making LangSmith mandatory.
- Replacing all deterministic workflows with autonomous agents.
- Replacing NAF domain models with LangChain or Deep Agents state models.
- Removing Chavess code before equivalent NAF capabilities and regression evidence exist.
- Rewriting every existing agent in a single release.
- Exposing Deep Agents-specific types in public NAF API, MCP or persisted business records.

## 3. Business capability components

| Component | Single responsibility |
|---|---|
| **Napse Business Capability** | Defines the business problem, contracted scope, outcome, SLA and cost boundary. |
| **NAF Domain and Governance** | Owns agent identity, tenant, mission/workflow, policies, approval decisions, durable records and evaluation rules. |
| **NAF Runtime Contract** | Defines stable lifecycle operations and normalized execution events independent of a harness. |
| **Deep Agents Adapter** | Constructs and runs Deep Agents using NAF-provided model, tools, backend, context and checkpointer. |
| **LangGraph Workflow Runtime** | Executes deterministic NAF workflow patterns and explicit state transitions. |
| **NAF Model Resolver** | Resolves an approved model/provider configuration without embedding credentials in agent definitions. |
| **NAF Tool Resolver** | Exposes authorized NAF skills, connectors and MCP tools to the harness. |
| **NAF Memory Adapter** | Provides tenant-scoped retrieval and durable MemoryItems without a parallel memory authority. |
| **NAF Checkpoint Adapter** | Persists resumable execution state while mapping it to NAF execution identifiers. |
| **NAF Execution Backend** | Provides constrained filesystem and optional isolated code execution. |
| **NAF Audit and Evaluation** | Records decisions, tool calls, approvals, outcomes, quality and cost independently of the executor. |

## 4. High-level data flow

```mermaid
flowchart TD
    A[Business request / contracted capability] --> B[NAF Domain and Governance]
    B --> C[NAF policy and tenant authorization]
    C --> D[NAF Runtime Contract]
    D --> E[Deep Agents Adapter]
    D --> F[LangGraph Workflow Runtime]
    E --> G[NAF Model Resolver]
    E --> H[NAF Tool Resolver / MCP]
    E --> I[NAF Memory Adapter]
    E --> J[NAF Execution Backend]
    E --> K[NAF Checkpoint Adapter]
    F --> H
    F --> I
    E --> L[Normalized runtime events]
    F --> L
    L --> M[NAF Audit and Evaluation]
    M --> N[Outcome, cost, SLA and evidence]
    N --> O[Business capability result]
```

## 5. Integration and ownership rules

- Business request and outcome identifiers originate in NAF domain contracts.
- Tenant, trust, permissions, egress and approval are resolved before tool execution.
- Deep Agents receives only the run-scoped context and tools required for that operation.
- Deep Agents checkpoint/thread identifiers are implementation details; NAF execution IDs remain canonical.
- LangGraph checkpoints are resumable execution state, not NAF MemoryItems or business records.
- NAF Memory remains authoritative for durable knowledge; Deep Agents memory middleware is disabled unless it is explicitly backed by a NAF adapter and passes tenant-isolation evals.
- NAF EventStore remains the durable audit authority; LangSmith is opt-in telemetry.
- Deep Agents filesystem permissions do not replace backend-level isolation. The execution backend must enforce workspace boundaries itself.
- The six existing deterministic workflow builders remain owned by NAF and continue to compile from NAF WorkflowDefinition.

## 6. Deployment boundary

The first adoption target is the self-hosted/local NAF SDK. Models and tools are explicitly configured. External API egress is denied unless a NAF policy and approval record authorize it. No managed Deep Agents runtime or hosted fallback is introduced.
