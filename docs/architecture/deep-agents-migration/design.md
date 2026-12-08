# Detailed Design — NAF Deep Agents Runtime

## 1. Design principles

1. NAF owns domain meaning; Deep Agents owns the agent harness mechanics.
2. LangGraph remains the graph runtime and deterministic workflow engine.
3. Public contracts remain framework-neutral.
4. NAF Postgres/EventStore and NAF Memory remain authoritative for business state and durable knowledge.
5. Checkpoint state is resumable execution state, not a second business database.
6. Local-only is a hard mode, not a preference with silent cloud fallback.
7. No host shell or unrestricted filesystem access is exposed to an agent.
8. Migrate one capability at a time; no flag-day rewrite.

## 2. Component specifications

### Component: Napse Business Capability
**Purpose:** Defines business problem, scope, acceptance rubric, outcome and unit economics.
**Location:** Outside this repository in Napse capability definitions and contracts.
**Interface:** Capability input/output schema, outcome ID, acceptance criteria, SLA and cost attribution.
**Dependencies:** NAF API/SDK contracts.
**Implements:** Requirements 1, 14 and 16.

### Component: NAF Domain and Governance
**Purpose:** Owns tenant, agent identity, business state, workflow/mission lifecycle, policy, approval and durable records.
**Location:** `packages/core/src/naf_sdk/contracts/`, `operational/`, `policies/`; `packages/napse-core/src/napse_core/` for build-time engineering governance.
**Interface:** Existing NAF contracts plus explicit authorization/approval services. Domain services must not import `deepagents` or `langchain` implementation types.
**Dependencies:** Postgres, NAF EventStore, policy services.
**Implements:** Requirements 1, 2, 7, 8 and 16.

### Component: NAF Runtime Contract
**Purpose:** Provides a stable lifecycle boundary for agentic execution.
**Location:** New module under `packages/core/src/naf_sdk/runtime/`.
**Interface (conceptual):**
```python
class AgentRuntime(Protocol):
    def start(self, request: RuntimeRequest) -> RuntimeHandle: ...
    def resume(self, handle: RuntimeHandle, input: RuntimeInput) -> RuntimeHandle: ...
    def interrupt(self, handle: RuntimeHandle, reason: str) -> None: ...
    def cancel(self, handle: RuntimeHandle) -> None: ...
    def status(self, handle: RuntimeHandle) -> RuntimeStatus: ...
    def events(self, handle: RuntimeHandle) -> Iterator[RuntimeEvent]: ...
```
The concrete shape must be validated against existing API/worker contracts before implementation; this is a design boundary, not permission to introduce redundant lifecycle abstractions.
**Dependencies:** NAF contracts, normalized event model.
**Implements:** Requirements 2, 3, 5 and 12.

### Component: Deep Agents Adapter
**Purpose:** Constructs and invokes Deep Agents using dependencies resolved by NAF.
**Location:** New module under `packages/core/src/naf_sdk/runtime/deep_agents/`.
**Interface:** Accept NAF RuntimeRequest and return normalized RuntimeHandle/events/results. Internally use `create_deep_agent`; never return Deep Agents-specific objects across NAF public boundaries.
**Dependencies:** `deepagents`, LangChain model/tool adapters, LangGraph.
**Implements:** Requirements 2, 3, 5, 7, 10 and 13.

### Component: LangGraph Workflow Runtime
**Purpose:** Runs deterministic patterns and explicit workflow transitions.
**Location:** Existing `packages/core/src/naf_sdk/runtime/patterns.py` and `compiler.py`.
**Interface:** Existing `WorkflowCompiler`, `WorkflowDefinition` and six graph builders.
**Dependencies:** LangGraph.
**Constraint:** No reimplementation of the six patterns inside Deep Agents.
**Implements:** Requirement 4.

### Component: NAF Model Resolver
**Purpose:** Resolves provider/model settings, credentials and egress policy.
**Location:** New or existing provider module under `packages/core/src/naf_sdk/`.
**Interface:** Resolves an approved LangChain chat model from NAF ModelSettings and tenant configuration. Provider objects stay inside runtime adapters.
**Dependencies:** Explicit provider integrations (Ollama, OpenRouter, Anthropic, OpenAI and other approved providers).
**Constraint:** Keep Model Provider Registry separate from Coding Agent Runtime Registry. Codex and Claude Code are local coding runtimes, not model providers. Do not add silent fallback or embed secrets in AgentSpec.
**Implements:** Requirements 10, 13 and 16.

### Component: NAF Tool Resolver
**Purpose:** Exposes NAF skills, connectors and MCP tools according to tenant permissions.
**Location:** `packages/connectors/`, `packages/core/src/naf_sdk/skills/` and runtime adapter.
**Interface:** Converts authorized NAF capabilities to tools accepted by Deep Agents. Tool metadata must preserve tenant, trust, scope and audit context.
**Dependencies:** Connector registry, MCP and policy.
**Implements:** Requirements 7, 8 and 16.

### NAF Skills versus Deep Agents skills
**Purpose:** Preserve the semantic boundary between NAF capability contracts and harness-loaded procedural instructions.
**Location:** NAF skill definitions under `packages/core/src/naf_sdk/skills/` (verify exact current path during cleanup); reviewed instruction bundles may be exposed through the Deep Agents backend.
**Interface:** NAF Skills remain typed capabilities/tools resolved by NAF Tool Resolver. Deep Agents skills are optional, reviewed instruction documents loaded from trusted paths; they do not grant permissions or replace NAF skill execution contracts.
**Constraint:** Never translate an NAF capability into a prompt-only skill when it performs an auditable action or requires policy enforcement. Napse Core build-time skills (`packages/napse-core`) remain distinct from NAF SDK runtime skills (`packages/core`) and Deep Agents instruction files.
**Implements:** Requirements 17.1, 17.2 and 17.3.

### Component: NAF Memory Adapter
**Purpose:** Gives the harness access to NAF durable memory without creating a competing store.
**Location:** Existing `packages/core/src/naf_sdk/memory/` plus adapter.
**Interface:** NAF-controlled retrieval/write operations. Deep Agents long-term memory middleware stays disabled until it can be backed by NAF Memory and tested.
**Dependencies:** Postgres, Redis, Qdrant, Neo4j and existing hybrid search.
**Implements:** Requirement 6.

### Component: NAF Checkpoint Adapter
**Purpose:** Persists resumable graph state and maps it to NAF execution IDs.
**Location:** New runtime persistence module; use existing Postgres deployment and supported LangGraph checkpointer.
**Interface:** Tenant-scoped thread/checkpoint namespace; checkpoint ID is private runtime metadata.
**Dependencies:** LangGraph checkpoint packages and Postgres.
**Implements:** Requirements 5 and 8.

### Component: NAF Execution Backend
**Purpose:** Enforces workspace and process boundaries for filesystem/code execution.
**Location:** New backend adapter under `packages/core/src/naf_sdk/runtime/deep_agents/` or dedicated infrastructure package after ownership review.
**Interface:** Deep Agents backend protocol with explicit read/write root, process limits, network policy and sandbox lifecycle.
**Dependencies:** Local isolated worktree and a sandbox provider (initial candidate: Docker-backed local sandbox, subject to security validation).
**Constraint:** Do not expose host-shell execution; remove/disable execute when sandbox unavailable.
**Implements:** Requirements 8 and 9.

### Component: NAF Audit and Evaluation
**Purpose:** Records normalized events and independently evaluates results and business outcomes.
**Location:** Existing `packages/core/src/naf_sdk/observability/events.py`, `observability/trace.py`, eval contracts and tests.
**Interface:** Normalized runtime event mapping, EventStore append, eval manifest and outcome metrics.
**Dependencies:** Postgres EventStore; Langfuse as the configured platform observability service; optional LangSmith adapter only when explicitly enabled.
**Constraint:** Do not substitute LangSmith for the Langfuse platform decision in the master prompt. Audit persistence must remain available when either tracing provider is unavailable.
**Implements:** Requirements 11, 12, 14, 15 and 18.

## 3. Execution lifecycle

1. NAF receives a business request and creates/loads the canonical execution record.
2. NAF resolves tenant, scope, tools, model, egress, memory and policy.
3. NAF checks whether the action requires approval; an approval record must exist before dispatch.
4. NAF Runtime Contract selects the configured harness adapter.
5. Deep Agents executes with the NAF-resolved context, tools, backend and checkpointer.
6. Runtime events are normalized and appended to the NAF EventStore.
7. Interrupts are mapped to NAF approval states; resume requires an approved NAF decision.
8. Final output is validated by an independent evaluator.
9. NAF persists outcome, cost, quality, evidence and final execution status.

## 4. Dependency policy

Initial integration target: pin `deepagents==0.7.46` and resolve a compatible lockfile. Do not copy all Deep Agents' optional provider integrations into NAF's direct dependencies. Its current published dependency set includes required provider integration packages; the lockfile and supply-chain review must capture them. Keep NAF's direct dependencies only where NAF source imports them or where an explicit integration is part of the product contract.

Initial compatibility floors to validate against the exact release:
- `langchain>=1.5.2,<2.0.0`
- `langchain-core>=1.9.2,<2.0.0`
- `langgraph>=1.2.25,<2.0.0`
- `langsmith>=0.16.9`

The lockfile is the actual resolved truth; do not assume these lower bounds alone prove compatibility.

## 5. Security profile

- Filesystem access must be rooted to a per-execution workspace and tenant.
- Shell/code execution is absent unless the sandbox backend is present and security-evaluated.
- Network egress is denied by default; allowlists require NAF policy and approval.
- Credentials are resolved at runtime and never passed through prompts or persisted in checkpoints.
- Subagents inherit only explicitly permitted tools, context and permissions.
- NAF approval records authorize actions; framework interrupts are pause/resume mechanics, not authorization.
- Backend-level path and tenant checks are mandatory; framework filesystem permissions alone are insufficient.

## 6. Migration and rollback

- Cleanup branch establishes baseline, ownership matrix, NAF runtime contract and characterization tests.
- Runtime branch adds the pinned Deep Agents adapter and migrates one capability.
- Both runtimes may coexist temporarily behind an explicit configuration flag.
- Rollback switches the adapter selection; it must not delete NAF execution records or memory.
- Chavess retirement is a separate disposition per capability, not a blanket deletion.
