// Mocks de Configurações (/settings) — projeção do futuro ControlPlaneConfig.
// Decisão: .napse/decisions/0002-settings-control-plane-config.md (ADR-0002).
// /settings é read-only em F0. Onde há read model real, reusamos (datastores via
// lib/mocks/memory, conectores via lib/mocks/integrations, ModelSettings do contrato).
// As áreas SEM contrato (identidade do workspace, observabilidade, superfícies MCP,
// auth/RBAC, políticas) são PROJEÇÕES marcadas `pending` aqui — nunca shape paralelo
// em contracts.ts. Trocar por GET /v1/config (ControlPlaneConfig) sem mudar a IA.

import { MEMORY_BACKENDS, RETENTION_POLICIES, BACKEND_ROLE_LABEL } from "./memory";
import { CONNECTORS } from "./integrations";

// Reexports para a view montar as seções reais sem reimportar de vários módulos.
export { MEMORY_BACKENDS, RETENTION_POLICIES, BACKEND_ROLE_LABEL };

// Estado honesto por seção (DESIGN §9): valor real | projeção | não construído.
export type ConfigSectionState = "ready" | "pending" | "soon";

export const SECTION_STATE_META: Record<
  ConfigSectionState,
  { label: string; tone: "success" | "info" | "muted" }
> = {
  ready: { label: "Ativo", tone: "success" },
  pending: { label: "Projeção", tone: "info" },
  soon: { label: "Em breve", tone: "muted" },
};

// Índice de seções (ordem da página). `state` reflete a disponibilidade real.
export interface ConfigSectionMeta {
  id: string;
  label: string;
  state: ConfigSectionState;
}

export const CONFIG_SECTIONS: ConfigSectionMeta[] = [
  { id: "workspace", label: "Workspace", state: "pending" },
  { id: "modelos", label: "Modelos & Provedores", state: "ready" },
  { id: "dados", label: "Dados & Observabilidade", state: "ready" },
  { id: "conexoes", label: "Conexões", state: "ready" },
  { id: "acesso", label: "Acesso", state: "soon" },
  { id: "politicas", label: "Políticas", state: "ready" },
];

// Workspace — projeção. `branding`/`environment` espelham o real (GET /v1/status
// devolve frontend_branding="Napse"; o ambiente já aparece no topbar). Identidade
// (name/slug/plan) é projeção até existir GET /v1/config. Nunca expor `internal_name`.
export interface WorkspaceProfile {
  name: string;
  slug: string;
  plan: string;
  environment: string;
  branding: string;
}

export const WORKSPACE_PROFILE: WorkspaceProfile = {
  name: "Napse — Operações",
  slug: "napse-ops",
  plan: "Pro",
  environment: "Produção",
  branding: "Napse",
};

// Golden rule do produto (GET /v1/status -> rule). Exibível; não é nome interno.
export const GOLDEN_RULE = "NOF especifica · AgentCortex decide · Runtime executa";

// Defaults de modelo — espelham ModelSettings (contracts/models.py):
// provider "openrouter", model "openrouter/auto", temperature 0.2.
export interface ModelDefaults {
  provider: string;
  model: string;
  temperature: number;
  fallbacks: string[];
}

export const MODEL_DEFAULTS: ModelDefaults = {
  provider: "OpenRouter",
  model: "openrouter/auto",
  temperature: 0.2,
  fallbacks: ["anthropic/claude-sonnet", "openai/gpt-4o-mini"],
};

// Observabilidade — Langfuse é a decisão oficial (NAPSE-8). Read-only `ready`.
export interface ObservabilityConfig {
  provider: string;
  enabled: boolean;
  capabilities: string[];
}

export const OBSERVABILITY: ObservabilityConfig = {
  provider: "Langfuse",
  enabled: true,
  capabilities: ["Traces", "Métricas", "Custos", "Sessões"],
};

// Superfícies MCP de entrada (servidor Napse). interna/plataforma são conceitos
// reais dos descritores MCP; projeção até GET /v1/config detalhar.
export interface McpSurface {
  id: "interna" | "plataforma";
  label: string;
  description: string;
}

export const MCP_SURFACES: McpSurface[] = [
  {
    id: "interna",
    label: "Interna",
    description: "Control plane: progresso, gates, eventos e auditoria do framework.",
  },
  {
    id: "plataforma",
    label: "Plataforma",
    description: "Ferramentas de produto expostas a agentes e clientes.",
  },
];

// Resumo de conectores de saída (ToolingSkill) — contado de CONNECTORS (espelho
// de GET /connectors). O detalhe vive em /integrations.
export const CONNECTOR_SUMMARY = {
  total: CONNECTORS.length,
  connected: CONNECTORS.filter((c) => c.status === "connected").length,
  available: CONNECTORS.filter((c) => c.status === "available").length,
};

// Acesso (Auth & RBAC) — genuinamente não construído em F0. "planejado/em breve",
// nunca BlockedState (nada está quebrado; só não foi feito).
export interface PlannedArea {
  description: string;
  items: string[];
}

export const AUTH_RBAC: PlannedArea = {
  description:
    "Login próprio com RLS no Postgres e papéis por Workspace (decisão NAPSE-8). Ainda não disponível nesta fase.",
  items: [
    "Autenticação própria (GoTrue descartado)",
    "Isolamento por Workspace via RLS",
    "Papéis e permissões (RBAC)",
    "Convites e gestão de membros",
  ],
};

// Políticas de checkpoint — regras operacionais reais do framework (.napse/).
export const CHECKPOINT_POLICIES: string[] = [
  "Checkpoint de cache obrigatório ao fim de cada sessão (.napse/).",
  "Higiene de cache validada antes de qualquer limpeza.",
  "Worktree isolado por agente; um único escritor por task.",
];
