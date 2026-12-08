# Requirements — NAF Deep Agents Adoption

## Introduction

These requirements define the migration of NAF from a custom/fragmented agent-harness approach to the Deep Agents Python SDK. They prioritize business ownership, repeatable operational capability and measurable outcomes over framework adoption for its own sake.

## Glossary

- **Business capability:** A repeatable operation delivered to solve a defined business problem and measured by an agreed outcome.
- **Harness:** The agent-level execution environment that provides planning, context management, delegation and tool orchestration.
- **Runtime:** The execution substrate that runs graphs, state transitions, checkpoints and interrupts.
- **NAF execution:** The canonical NAF-owned record of one agent/workflow operation.
- **Harness state:** Transient framework-specific messages, tool state and internal checkpoint data.
- **NAF Memory:** Tenant-governed durable MemoryItems and retrieval services.
- **Outcome:** The business result accepted under the capability's criteria.

## Requirements

### Requirement 1: Business ownership

**User story:** As Napse, I want the business capability and its outcome to remain independent of the chosen agent harness, so that the implementation technology does not become the product contract.

#### Acceptance Criteria
1. WHEN a capability is initiated, THE NAF Domain and Governance SHALL identify its tenant, scope, objective, acceptance criteria and outcome owner independently of the harness.
2. WHEN the harness is replaced, THE Napse Business Capability SHALL preserve the same business input/output contract and outcome measurement.

### Requirement 2: Runtime contract independence

**User story:** As a NAF integrator, I want a stable execution contract, so that framework-specific types do not leak into NAF interfaces.

#### Acceptance Criteria
1. THE NAF Runtime Contract SHALL expose typed start, resume, interrupt, cancel, status and normalized-event operations.
2. THE NAF Runtime Contract SHALL NOT expose Deep Agents, LangChain message, middleware, backend or checkpoint implementation types in public NAF contracts.

### Requirement 3: Deep Agents harness adoption

**User story:** As a NAF agent builder, I want Deep Agents to provide the standard agent harness, so that NAF does not maintain a duplicate general-purpose harness.

#### Acceptance Criteria
1. WHEN an agent is configured for agentic multi-step work, THE Deep Agents Adapter SHALL construct and invoke Deep Agents using NAF-resolved dependencies.
2. THE Deep Agents Adapter SHALL be replaceable without changing NAF business/domain contracts or deterministic workflow definitions.

### Requirement 4: Deterministic workflow preservation

**User story:** As a workflow owner, I want deterministic operations to remain deterministic, so that business rules are not unnecessarily delegated to autonomous reasoning.

#### Acceptance Criteria
1. THE LangGraph Workflow Runtime SHALL preserve all six existing NAF workflow builders and the pattern-driven compiler.
2. WHEN a workflow step is deterministic, THE NAF Domain and Governance SHALL execute it through explicit NAF workflow/tool contracts rather than requiring an autonomous Deep Agents loop.

### Requirement 5: Durable state and checkpoint separation

**User story:** As an operator, I want resumable execution without confusing transient state with business records.

#### Acceptance Criteria
1. THE NAF Checkpoint Adapter SHALL persist and resume harness state using a tenant-scoped namespace and stable NAF execution identifier.
2. THE NAF Domain and Governance SHALL keep business state, approvals and outcomes authoritative outside framework checkpoint state.

### Requirement 6: Memory ownership

**User story:** As a tenant data owner, I want durable memory to remain governed by NAF, so that a framework change does not fragment knowledge or isolation.

#### Acceptance Criteria
1. THE NAF Memory Adapter SHALL route retrieval and writes through existing NAF Memory services and tenant/trust filters.
2. THE Deep Agents Adapter SHALL NOT enable an independent long-term memory store unless it is explicitly backed by NAF Memory and passes tenant-isolation tests.

### Requirement 7: Policy and human approval

**User story:** As a business operator, I want sensitive actions to remain under NAF policy and approval, so that the harness cannot authorize itself.

#### Acceptance Criteria
1. WHEN a tool action requires approval, THE NAF Domain and Governance SHALL verify an explicit NAF approval record before dispatch.
2. WHEN Deep Agents pauses for human-in-the-loop review, THE Deep Agents Adapter SHALL map the interrupt to an NAF approval lifecycle and resume only after the NAF decision is recorded.

### Requirement 8: Tenant isolation

**User story:** As a tenant, I want complete isolation of context, tools, memory, checkpoints and files.

#### Acceptance Criteria
1. THE Deep Agents Adapter SHALL bind each execution to an immutable tenant and workspace context.
2. THE NAF Execution Backend, NAF Memory Adapter and NAF Checkpoint Adapter SHALL reject cross-tenant access, including forged path, namespace and tool identifiers.

### Requirement 9: Secure execution backend

**User story:** As a platform operator, I want agent file and code execution constrained to an approved workspace.

#### Acceptance Criteria
1. THE NAF Execution Backend SHALL NOT expose host-shell execution by default.
2. WHEN code execution is enabled, THE NAF Execution Backend SHALL use an isolated sandbox with explicit filesystem, process, network and resource boundaries.
3. THE Deep Agents Adapter SHALL remove or disable execution tools when no compliant sandbox backend is configured.

### Requirement 10: Local-first model execution

**User story:** As a Napse operator, I want local execution to remain the default and external APIs to be explicit.

#### Acceptance Criteria
1. THE NAF Model Resolver SHALL support configured local and external model adapters without embedding provider credentials in agent definitions.
2. WHEN external egress is not explicitly authorized, THE NAF Model Resolver SHALL fail closed and SHALL NOT silently fall back to a hosted provider.

### Requirement 11: Audit and observability

**User story:** As an auditor, I want every consequential execution action traceable in NAF.

#### Acceptance Criteria
1. THE NAF Audit and Evaluation component SHALL persist normalized lifecycle, tool, approval, policy, error and outcome events in the NAF EventStore.
2. WHEN external tracing is disabled, THE NAF Audit and Evaluation component SHALL remain operational without LangSmith or any hosted observability service.
3. THE NAF Audit and Evaluation component SHALL preserve Langfuse as the configured platform observability standard; LangSmith SHALL NOT silently replace or become a mandatory hosted dependency.

### Requirement 12: Migration and rollback

**User story:** As a maintainer, I want the migration staged and reversible, so that a framework upgrade cannot destabilize all NAF capabilities at once.

#### Acceptance Criteria
1. THE migration SHALL introduce Deep Agents behind the NAF Runtime Contract and migrate one representative capability before broader rollout.
2. THE migration SHALL preserve a tested rollback path to the pre-migration runtime until acceptance evidence is approved.

### Requirement 13: Dependency compatibility

**User story:** As a maintainer, I want a reproducible compatible dependency set, so that upgrades are intentional and testable.

#### Acceptance Criteria
1. THE dependency update SHALL pin the initial Deep Agents release and resolve compatible LangChain, LangGraph and LangSmith versions in `uv.lock`.
2. THE CI pipeline SHALL run the full NAF quality gates against the resolved dependency set and reject incompatible or unpinned transitive changes.

### Requirement 14: Business outcome evaluation

**User story:** As Napse, I want to compare the new harness by business outcome rather than model-call speed.

#### Acceptance Criteria
1. THE NAF Audit and Evaluation component SHALL compare old and new implementations on the same fixtures, tools, policies, model settings and acceptance rubric.
2. THE evaluation SHALL measure correctness, human intervention, recovery, latency and total cost per approved outcome.
3. THE migration SHALL demonstrate at least one reusable capability outside coding before claiming the harness is the default for all business domains.

### Requirement 15: Chavess capability disposition

**User story:** As a maintainer, I want to retire duplicated harness features without losing Napse-specific engineering capabilities.

#### Acceptance Criteria
1. THE cleanup work SHALL classify every Chavess capability as retain, translate into NAF, replace with Deep Agents or retire, with code/test evidence.
2. THE migration SHALL NOT remove Chavess source or adapters until equivalent NAF behavior and regression tests pass for each retained capability.

### Requirement 16: External egress governance

**User story:** As a tenant and operator, I want external model/tool calls explicitly governed.

#### Acceptance Criteria
1. THE NAF Domain and Governance SHALL record the provider, destination class, tenant, purpose and approval context for external egress.
2. WHEN external egress is denied or unavailable, THE execution SHALL fail closed without switching providers or sending data elsewhere.


### Requirement 17: Skill semantics and capability ownership

**User story:** As a NAF capability owner, I want NAF executable skills to remain distinct from Deep Agents' instruction-loading feature, so that prompt instructions cannot silently become permissions or replace auditable capabilities.

#### Acceptance Criteria
1. THE NAF Tool Resolver SHALL keep NAF Skills as typed, policy-governed executable capabilities; Deep Agents skill files SHALL NOT replace their execution contracts.
2. WHEN Deep Agents skills are enabled, THE Deep Agents Adapter SHALL load only reviewed, trusted, tenant/agent-scoped instruction sources, and SHALL NOT treat instruction content as authorization.
3. THE NAF SDK SHALL keep runtime skills in `packages/core`, Napse Core build-time skills in `packages/napse-core`, and Deep Agents instruction skills as separate concepts with separate ownership.


### Requirement 18: Per-agent evaluation contract

**User story:** As a platform owner, I want every agent change evaluated against a versioned contract and baseline, so that no agent is activated or released based only on a successful demo.

#### Acceptance Criteria
1. THE NAF Audit and Evaluation component SHALL require a manifest at `.napse/evals/agents/<agent-id>.yaml`, executable cases at `tests/evals/agents/<agent-id>/`, and a versioned baseline at `.napse/evals/baselines/<agent-id>/`.
2. WHEN prompts, tools, policies, models, memory or workflows change, THE NAF Audit and Evaluation component SHALL invalidate and rerun affected eval suites.
3. THE NAF Domain and Governance SHALL block activation/release unless the agent's required eval contract returns PASS for the evaluated commit/configuration.

### Requirement 19: Provider and coding-runtime separation

**User story:** As a NAF operator, I want model providers and coding runtimes represented separately, so that an execution CLI is not mistaken for an inference provider.

#### Acceptance Criteria
1. THE NAF Model Resolver SHALL resolve only model-provider settings (for example Ollama, OpenRouter, Anthropic and OpenAI) and SHALL NOT treat Codex or Claude Code as model providers.
2. THE NAF Domain and Governance SHALL keep coding-runtime process configuration, permissions, worktree, credentials and egress policy separate from model-provider configuration.
