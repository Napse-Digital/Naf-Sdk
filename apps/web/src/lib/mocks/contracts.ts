// Espelho TypeScript dos contratos canônicos do produto.
// Fonte de verdade: packages/core/src/naf_sdk/contracts/models.py
// Estes tipos são uma PONTE para o frontend consumir dados; ao integrar a API
// real (apps/api /v1/*), trocar os mocks por client sem mudar estes shapes.

export type AgentStatus =
  | "draft"
  | "blocked"
  | "active"
  | "paused"
  | "archived";

export type WorkflowStepKind =
  | "input"
  | "classifier"
  | "planner"
  | "agent"
  | "tool"
  | "memory"
  | "validation"
  | "synthesis"
  | "output";

export type WorkflowRunStatus =
  | "pending"
  | "running"
  | "blocked"
  | "succeeded"
  | "failed"
  | "cancelled";

export type ToolConnectorStatus =
  | "available"
  | "connected"
  | "degraded"
  | "disabled"
  | "error";

export type EvalStatus = "missing" | "blocked" | "passing" | "failing";

export type EventType =
  | "agent"
  | "workflow"
  | "tool_call"
  | "memory"
  | "gate"
  | "eval"
  | "checkpoint"
  | "audit";

export interface ModelSettings {
  provider: string;
  model: string;
  temperature: number;
}

export interface AgentSpec {
  id: string;
  name: string;
  description: string;
  status: AgentStatus;
  modelSettings: ModelSettings;
  workflowId: string | null;
  toolConnectorIds: string[];
  evalManifestId: string | null;
}

export interface WorkflowStep {
  id: string;
  name: string;
  kind: WorkflowStepKind;
}

export interface WorkflowRun {
  id: string;
  workflowId: string;
  status: WorkflowRunStatus;
  currentStepId: string | null;
  startedAt: string;
  finishedAt: string | null;
}

export interface ToolConnector {
  id: string;
  name: string;
  status: ToolConnectorStatus;
  capabilities: string[];
  tenantScoped: boolean;
}

// Espelha GET /events (list_events) — Event canônico
// (packages/core/src/naf_sdk/contracts/models.py).
export interface NafEvent {
  id: string;
  eventType: EventType;
  subjectId: string;
  message: string;
  payload: Record<string, unknown>;
  correlationId: string | null;
  createdAt: string;
}

export type WorkflowPattern =
  | "classify_and_act"
  | "fanout_and_synthesize"
  | "adversarial_verification"
  | "generate_and_filter"
  | "tournament"
  | "loop_until_done";

export interface WorkflowDefinition {
  id: string;
  name: string;
  pattern: WorkflowPattern;
  version: string;
  steps: WorkflowStep[];
}

export interface EvalManifest {
  id: string;
  agentId: string;
  status: EvalStatus;
  casesPath: string;
  baselinePath: string;
  thresholds: Record<string, number>;
  lastRunId: string | null;
}

// Eventos da Agenda (calendário operacional).
// DEVE permanecer compatível em shape com o endpoint backend GET /v1/agenda/events.
export type AgendaEventStatus =
  | "scheduled"
  | "running"
  | "blocked"
  | "succeeded"
  | "failed";

export interface AgendaEvent {
  id: string;
  title: string;
  status: AgendaEventStatus;
  startsAt: string; // ISO datetime (Python starts_at)
  endsAt: string; // ISO datetime (Python ends_at)
  agentId: string | null;
  workflowId: string | null;
  metadata: Record<string, unknown>;
}

// Memória — espelha contracts/models.py (MemoryScope, MemoryItem) e
// memory/services.py (MemoryBackend, planned_memory_backends).
export type MemoryScope = "system" | "tenant";

export interface MemoryItem {
  id: string;
  scope: MemoryScope;
  content: string;
  source: string;
  metadata: Record<string, unknown>;
  createdAt: string; // ISO (Python created_at)
}

// Espelha GET /memory/backends (list_memory_backends).
export interface MemoryBackend {
  id: string;
  engine: string;
  role: string;
  responsibilities: string[];
}
