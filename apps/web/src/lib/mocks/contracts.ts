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

export interface NafEvent {
  id: string;
  eventType: EventType;
  subjectId: string;
  message: string;
  correlationId: string | null;
  createdAt: string;
}
