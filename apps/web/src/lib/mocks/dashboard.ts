// Dados mockados da Visão geral (dashboard).
// Tipados sobre os contratos em ./contracts (espelho de naf_sdk.contracts.models).
// Mock é ponte, não invenção: ao ligar a API real, substituir por client /v1/*.

import type {
  AgentSpec,
  ToolConnector,
  WorkflowRun,
  WorkflowRunStatus,
  WorkflowStep,
} from "./contracts";

// ── Agentes ativos (AgentSpec + campos de exibição derivados) ────────────────
export interface AgentRow extends AgentSpec {
  role: string;
  runsToday: number;
  successRate: number;
}

export const AGENTS: AgentRow[] = [
  {
    id: "agt_generalista",
    name: "Agente Generalista",
    description: "Roteia e resolve solicitações amplas.",
    status: "active",
    role: "Atendimento",
    runsToday: 312,
    successRate: 0.986,
    modelSettings: { provider: "openrouter", model: "openrouter/auto", temperature: 0.2 },
    workflowId: "wf_atendimento",
    toolConnectorIds: ["conn_whatsapp", "conn_crm"],
    evalManifestId: "eval_generalista",
  },
  {
    id: "agt_vendas",
    name: "Agente de Vendas",
    description: "Qualifica leads e agenda demonstrações.",
    status: "active",
    role: "Comercial",
    runsToday: 184,
    successRate: 0.972,
    modelSettings: { provider: "openrouter", model: "openrouter/auto", temperature: 0.3 },
    workflowId: "wf_vendas",
    toolConnectorIds: ["conn_crm"],
    evalManifestId: "eval_vendas",
  },
  {
    id: "agt_suporte",
    name: "Agente de Suporte",
    description: "Resolve dúvidas técnicas com base de conhecimento.",
    status: "active",
    role: "Suporte",
    runsToday: 256,
    successRate: 0.949,
    modelSettings: { provider: "openrouter", model: "openrouter/auto", temperature: 0.2 },
    workflowId: "wf_suporte",
    toolConnectorIds: ["conn_whatsapp"],
    evalManifestId: "eval_suporte",
  },
  {
    id: "agt_financeiro",
    name: "Agente Financeiro",
    description: "Concilia cobranças e emite segunda via.",
    status: "blocked",
    role: "Financeiro",
    runsToday: 0,
    successRate: 0,
    modelSettings: { provider: "openrouter", model: "openrouter/auto", temperature: 0.1 },
    workflowId: "wf_financeiro",
    toolConnectorIds: ["conn_erp"],
    evalManifestId: null,
  },
];

// ── Execuções em tempo real (WorkflowRun + rótulos de exibição) ──────────────
export interface ExecutionRow extends WorkflowRun {
  agentName: string;
  label: string;
  durationLabel: string;
}

export const EXECUTIONS: ExecutionRow[] = [
  {
    id: "run_8842",
    workflowId: "wf_atendimento",
    status: "running",
    currentStepId: "step_exec",
    startedAt: "2026-06-06T15:41:10Z",
    finishedAt: null,
    agentName: "Agente Generalista",
    label: "Triagem de novo contato",
    durationLabel: "agora",
  },
  {
    id: "run_8841",
    workflowId: "wf_vendas",
    status: "succeeded",
    currentStepId: "step_output",
    startedAt: "2026-06-06T15:39:02Z",
    finishedAt: "2026-06-06T15:39:48Z",
    agentName: "Agente de Vendas",
    label: "Qualificação de lead",
    durationLabel: "46s",
  },
  {
    id: "run_8840",
    workflowId: "wf_suporte",
    status: "succeeded",
    currentStepId: "step_output",
    startedAt: "2026-06-06T15:37:22Z",
    finishedAt: "2026-06-06T15:37:51Z",
    agentName: "Agente de Suporte",
    label: "Reset de senha",
    durationLabel: "29s",
  },
  {
    id: "run_8839",
    workflowId: "wf_financeiro",
    status: "blocked",
    currentStepId: "step_validation",
    startedAt: "2026-06-06T15:35:00Z",
    finishedAt: null,
    agentName: "Agente Financeiro",
    label: "Conciliação de cobrança",
    durationLabel: "eval ausente",
  },
  {
    id: "run_8838",
    workflowId: "wf_atendimento",
    status: "failed",
    currentStepId: "step_tool",
    startedAt: "2026-06-06T15:33:11Z",
    finishedAt: "2026-06-06T15:33:39Z",
    agentName: "Agente Generalista",
    label: "Consulta ao ERP",
    durationLabel: "timeout",
  },
];

// ── Integrações conectadas (ToolConnector) ───────────────────────────────────
export interface ConnectorRow extends ToolConnector {
  short: string;
}

export const CONNECTORS: ConnectorRow[] = [
  { id: "conn_whatsapp", name: "WhatsApp", short: "WA", status: "connected", capabilities: ["messaging"], tenantScoped: true },
  { id: "conn_instagram", name: "Instagram", short: "IG", status: "connected", capabilities: ["messaging"], tenantScoped: true },
  { id: "conn_telegram", name: "Telegram", short: "TG", status: "connected", capabilities: ["messaging"], tenantScoped: true },
  { id: "conn_crm", name: "CRM", short: "CRM", status: "connected", capabilities: ["records"], tenantScoped: true },
  { id: "conn_erp", name: "ERP", short: "ERP", status: "degraded", capabilities: ["records"], tenantScoped: true },
  { id: "conn_email", name: "E-mail", short: "@", status: "available", capabilities: ["messaging"], tenantScoped: true },
];

// ── Passos do fluxo exibido no canvas de orquestração (WorkflowStep) ─────────
export const CANVAS_STEPS: WorkflowStep[] = [
  { id: "step_input", name: "Entrada", kind: "input" },
  { id: "step_agent", name: "Agente Generalista", kind: "agent" },
  { id: "step_tool", name: "Seleção de ferramentas", kind: "tool" },
  { id: "step_memory", name: "Memória", kind: "memory" },
  { id: "step_validation", name: "Validação", kind: "validation" },
  { id: "step_output", name: "Saída", kind: "output" },
];

// ── KPIs do topo (Visão geral) ───────────────────────────────────────────────
export interface Kpi {
  id: string;
  label: string;
  value: string;
  delta: string;
  trend: "up" | "down" | "flat";
  positive: boolean;
}

export const KPIS: Kpi[] = [
  { id: "agents", label: "Agentes ativos", value: "24", delta: "+3 na semana", trend: "up", positive: true },
  { id: "runs", label: "Execuções hoje", value: "1.243", delta: "+12,4%", trend: "up", positive: true },
  { id: "success", label: "Taxa de sucesso", value: "98,6%", delta: "+0,8 p.p.", trend: "up", positive: true },
  { id: "latency", label: "Tempo médio", value: "1,9s", delta: "-0,4s", trend: "down", positive: true },
];

// ── Banda de impacto (rodapé do dashboard) ───────────────────────────────────
export interface ImpactStat {
  id: string;
  value: string;
  label: string;
}

export const IMPACT: ImpactStat[] = [
  { id: "resolution", value: "+92%", label: "Resolução no primeiro contato" },
  { id: "cost", value: "-68%", label: "Custo operacional por atendimento" },
  { id: "throughput", value: "+3.1x", label: "Volume atendido por equipe" },
  { id: "uptime", value: "24/7", label: "Disponibilidade dos agentes" },
];

// Rótulos pt-BR para status de execução (WorkflowRunStatus → texto).
export const RUN_STATUS_LABEL: Record<WorkflowRunStatus, string> = {
  pending: "Na fila",
  running: "Em execução",
  blocked: "Bloqueada",
  succeeded: "Concluída",
  failed: "Falhou",
  cancelled: "Cancelada",
};
