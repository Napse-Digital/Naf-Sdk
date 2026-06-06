// Dados mockados da página Agentes (/agents).
// Tipados sobre os contratos (./contracts, espelho de naf_sdk.contracts.models).
// O "estado de eval da UI" é uma PROJEÇÃO derivada dos campos do contrato
// (AgentSpec.evalManifestId + EvalManifest.status/baselinePath/lastRunId),
// não um contrato novo. Mock é ponte: trocar por client /v1/* quando existir.

import type {
  AgentStatus,
  EvalManifest,
  ModelSettings,
  ToolConnectorStatus,
  WorkflowDefinition,
} from "./contracts";
import { CONNECTORS } from "./dashboard";

// Estados de eval exibidos na UI (derivados — ver deriveEvalState).
export type EvalDisplayState =
  | "pass"
  | "blocked"
  | "missing_baseline"
  | "missing_manifest";

export function deriveEvalState(
  evalManifestId: string | null,
  manifest: EvalManifest | null
): EvalDisplayState {
  if (!evalManifestId || !manifest) return "missing_manifest";
  if (manifest.status === "passing") return "pass";
  if (manifest.status === "blocked" || manifest.status === "failing") return "blocked";
  // status === "missing": eval não rodou
  if (!manifest.baselinePath || !manifest.lastRunId) return "missing_baseline";
  return "pass";
}

export const EVAL_STATE_META: Record<
  EvalDisplayState,
  { label: string; tone: "success" | "danger" | "warning" | "muted"; hint: string }
> = {
  pass: { label: "PASS", tone: "success", hint: "Último eval aprovado." },
  blocked: {
    label: "BLOCKED",
    tone: "danger",
    hint: "Eval falhou ou está bloqueado — agente não pode ativar.",
  },
  missing_baseline: {
    label: "SEM BASELINE",
    tone: "warning",
    hint: "Manifesto existe, mas falta baseline/último resultado.",
  },
  missing_manifest: {
    label: "SEM MANIFESTO",
    tone: "muted",
    hint: "Nenhum manifesto de eval declarado para este agente.",
  },
};

// ── Workflows vinculados (WorkflowDefinition) ────────────────────────────────
const WORKFLOWS: Record<string, WorkflowDefinition> = {
  wf_atendimento: {
    id: "wf_atendimento",
    name: "Atendimento omnichannel",
    pattern: "classify_and_act",
    version: "1.2.0",
    steps: [
      { id: "s1", name: "Entrada", kind: "input" },
      { id: "s2", name: "Classificação", kind: "classifier" },
      { id: "s3", name: "Agente", kind: "agent" },
      { id: "s4", name: "Saída", kind: "output" },
    ],
  },
  wf_vendas: {
    id: "wf_vendas",
    name: "Qualificação de leads",
    pattern: "generate_and_filter",
    version: "0.9.0",
    steps: [
      { id: "s1", name: "Entrada", kind: "input" },
      { id: "s2", name: "Planejamento", kind: "planner" },
      { id: "s3", name: "Agente", kind: "agent" },
      { id: "s4", name: "Validação", kind: "validation" },
    ],
  },
  wf_suporte: {
    id: "wf_suporte",
    name: "Suporte técnico N1",
    pattern: "classify_and_act",
    version: "1.0.0",
    steps: [
      { id: "s1", name: "Entrada", kind: "input" },
      { id: "s2", name: "Memória", kind: "memory" },
      { id: "s3", name: "Agente", kind: "agent" },
      { id: "s4", name: "Saída", kind: "output" },
    ],
  },
  wf_financeiro: {
    id: "wf_financeiro",
    name: "Conciliação financeira",
    pattern: "adversarial_verification",
    version: "0.4.0",
    steps: [
      { id: "s1", name: "Entrada", kind: "input" },
      { id: "s2", name: "Agente", kind: "agent" },
      { id: "s3", name: "Validação", kind: "validation" },
    ],
  },
};

// ── Manifestos de eval (EvalManifest) ────────────────────────────────────────
const MANIFESTS: Record<string, EvalManifest> = {
  eval_generalista: {
    id: "eval_generalista",
    agentId: "agt_generalista",
    status: "passing",
    casesPath: "tests/evals/agents/generalista",
    baselinePath: ".napse/evals/baselines/generalista",
    thresholds: { factual_grounding: 0.9, policy_compliance: 0.95 },
    lastRunId: "evalrun_5521",
  },
  eval_vendas: {
    id: "eval_vendas",
    agentId: "agt_vendas",
    status: "passing",
    casesPath: "tests/evals/agents/vendas",
    baselinePath: ".napse/evals/baselines/vendas",
    thresholds: { lead_quality: 0.85 },
    lastRunId: "evalrun_5498",
  },
  eval_suporte: {
    id: "eval_suporte",
    agentId: "agt_suporte",
    status: "passing",
    casesPath: "tests/evals/agents/suporte",
    baselinePath: ".napse/evals/baselines/suporte",
    thresholds: { resolution_rate: 0.8 },
    lastRunId: "evalrun_5470",
  },
  eval_financeiro: {
    id: "eval_financeiro",
    agentId: "agt_financeiro",
    status: "blocked",
    casesPath: "tests/evals/agents/financeiro",
    baselinePath: ".napse/evals/baselines/financeiro",
    thresholds: {},
    lastRunId: null,
  },
  eval_pesquisa: {
    id: "eval_pesquisa",
    agentId: "agt_pesquisa",
    status: "failing",
    casesPath: "tests/evals/agents/pesquisa",
    baselinePath: ".napse/evals/baselines/pesquisa",
    thresholds: { factual_grounding: 0.9 },
    lastRunId: "evalrun_5512",
  },
  eval_retencao: {
    id: "eval_retencao",
    agentId: "agt_retencao",
    status: "missing",
    casesPath: "tests/evals/agents/retencao",
    baselinePath: "",
    thresholds: {},
    lastRunId: null,
  },
};

// ── Linha de agente enriquecida para a tabela + detalhe ──────────────────────
export interface AgentDetailRow {
  id: string;
  name: string;
  description: string;
  role: string;
  status: AgentStatus;
  modelSettings: ModelSettings;
  runsToday: number;
  successRate: number;
  recentFailures: number;
  evalManifestId: string | null;
  manifest: EvalManifest | null;
  evalState: EvalDisplayState;
  lastEvalAt: string | null;
  workflow: WorkflowDefinition | null;
  connectors: { id: string; name: string; status: ToolConnectorStatus }[];
  memory: { scope: "tenant" | "system"; items: number; lastUpdated: string };
}

interface AgentSeed {
  id: string;
  name: string;
  description: string;
  role: string;
  status: AgentStatus;
  temperature: number;
  runsToday: number;
  successRate: number;
  recentFailures: number;
  workflowId: string | null;
  toolConnectorIds: string[];
  evalManifestId: string | null;
  lastEvalAt: string | null;
  memory: { scope: "tenant" | "system"; items: number; lastUpdated: string };
}

const SEEDS: AgentSeed[] = [
  {
    id: "agt_generalista",
    name: "Agente Generalista",
    description: "Roteia e resolve solicitações amplas de atendimento.",
    role: "Atendimento",
    status: "active",
    temperature: 0.2,
    runsToday: 312,
    successRate: 0.986,
    recentFailures: 1,
    workflowId: "wf_atendimento",
    toolConnectorIds: ["conn_whatsapp", "conn_crm"],
    evalManifestId: "eval_generalista",
    lastEvalAt: "2026-06-06T09:12:00Z",
    memory: { scope: "tenant", items: 1840, lastUpdated: "2026-06-06T15:20:00Z" },
  },
  {
    id: "agt_vendas",
    name: "Agente de Vendas",
    description: "Qualifica leads e agenda demonstrações.",
    role: "Comercial",
    status: "active",
    temperature: 0.3,
    runsToday: 184,
    successRate: 0.972,
    recentFailures: 0,
    workflowId: "wf_vendas",
    toolConnectorIds: ["conn_crm"],
    evalManifestId: "eval_vendas",
    lastEvalAt: "2026-06-05T18:40:00Z",
    memory: { scope: "tenant", items: 612, lastUpdated: "2026-06-06T14:05:00Z" },
  },
  {
    id: "agt_suporte",
    name: "Agente de Suporte",
    description: "Resolve dúvidas técnicas com base de conhecimento.",
    role: "Suporte",
    status: "active",
    temperature: 0.2,
    runsToday: 256,
    successRate: 0.949,
    recentFailures: 2,
    workflowId: "wf_suporte",
    toolConnectorIds: ["conn_whatsapp"],
    evalManifestId: "eval_suporte",
    lastEvalAt: "2026-06-05T11:02:00Z",
    memory: { scope: "tenant", items: 2310, lastUpdated: "2026-06-06T13:48:00Z" },
  },
  {
    id: "agt_pesquisa",
    name: "Agente de Pesquisa",
    description: "Sintetiza informações de múltiplas fontes.",
    role: "Conhecimento",
    status: "paused",
    temperature: 0.4,
    runsToday: 0,
    successRate: 0.81,
    recentFailures: 5,
    workflowId: "wf_suporte",
    toolConnectorIds: ["conn_crm"],
    evalManifestId: "eval_pesquisa",
    lastEvalAt: "2026-06-06T08:30:00Z",
    memory: { scope: "tenant", items: 940, lastUpdated: "2026-06-04T10:00:00Z" },
  },
  {
    id: "agt_financeiro",
    name: "Agente Financeiro",
    description: "Concilia cobranças e emite segunda via.",
    role: "Financeiro",
    status: "blocked",
    temperature: 0.1,
    runsToday: 0,
    successRate: 0,
    recentFailures: 0,
    workflowId: "wf_financeiro",
    toolConnectorIds: ["conn_erp"],
    evalManifestId: "eval_financeiro",
    lastEvalAt: null,
    memory: { scope: "tenant", items: 0, lastUpdated: "2026-06-03T17:00:00Z" },
  },
  {
    id: "agt_retencao",
    name: "Agente de Retenção",
    description: "Aborda cancelamentos com ofertas de retenção.",
    role: "Comercial",
    status: "draft",
    temperature: 0.3,
    runsToday: 0,
    successRate: 0,
    recentFailures: 0,
    workflowId: "wf_vendas",
    toolConnectorIds: ["conn_crm"],
    evalManifestId: "eval_retencao",
    lastEvalAt: null,
    memory: { scope: "tenant", items: 0, lastUpdated: "2026-06-06T12:00:00Z" },
  },
  {
    id: "agt_onboarding",
    name: "Agente de Onboarding",
    description: "Guia novos clientes nos primeiros passos.",
    role: "Sucesso do cliente",
    status: "draft",
    temperature: 0.3,
    runsToday: 0,
    successRate: 0,
    recentFailures: 0,
    workflowId: null,
    toolConnectorIds: [],
    evalManifestId: null,
    lastEvalAt: null,
    memory: { scope: "tenant", items: 0, lastUpdated: "2026-06-06T11:30:00Z" },
  },
];

function connectorsFor(ids: string[]) {
  return ids.map((id) => {
    const c = CONNECTORS.find((conn) => conn.id === id);
    return {
      id,
      name: c?.name ?? id,
      status: (c?.status ?? "available") as ToolConnectorStatus,
    };
  });
}

export const AGENTS: AgentDetailRow[] = SEEDS.map((seed) => {
  const manifest = seed.evalManifestId ? MANIFESTS[seed.evalManifestId] ?? null : null;
  return {
    id: seed.id,
    name: seed.name,
    description: seed.description,
    role: seed.role,
    status: seed.status,
    modelSettings: { provider: "openrouter", model: "openrouter/auto", temperature: seed.temperature },
    runsToday: seed.runsToday,
    successRate: seed.successRate,
    recentFailures: seed.recentFailures,
    evalManifestId: seed.evalManifestId,
    manifest,
    evalState: deriveEvalState(seed.evalManifestId, manifest),
    lastEvalAt: seed.lastEvalAt,
    workflow: seed.workflowId ? WORKFLOWS[seed.workflowId] ?? null : null,
    connectors: connectorsFor(seed.toolConnectorIds),
    memory: seed.memory,
  };
});

// Rótulos pt-BR para status operacional (AgentStatus).
export const AGENT_STATUS_META: Record<AgentStatus, { label: string; tone: "success" | "warning" | "muted" }> = {
  active: { label: "Ativo", tone: "success" },
  blocked: { label: "Bloqueado", tone: "warning" },
  paused: { label: "Pausado", tone: "muted" },
  draft: { label: "Rascunho", tone: "muted" },
  archived: { label: "Arquivado", tone: "muted" },
};

// KPIs derivados da lista (honestos: contados a partir de AGENTS).
export function agentKpis(rows: AgentDetailRow[]) {
  return {
    active: rows.filter((a) => a.status === "active").length,
    blockedByEval: rows.filter((a) => a.evalState !== "pass").length,
    inTest: rows.filter((a) => a.status === "draft").length,
    recentFailures: rows.reduce((sum, a) => sum + a.recentFailures, 0),
  };
}
