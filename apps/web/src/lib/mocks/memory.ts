// Mocks da Memória (/memory) do control plane Napse.
// Fonte de verdade dos shapes: packages/core/src/naf_sdk/contracts/models.py
// (MemoryScope, MemoryItem) e packages/core/src/naf_sdk/memory/services.py
// (MemoryBackend, planned_memory_backends — arquitetura de 4 stores).
// Ponte para o frontend; trocar por client real (GET /memory/backends e o futuro
// read model de MemoryItem) sem mudar estes shapes.

import type {
  MemoryBackend,
  MemoryItem,
  MemoryScope,
} from "./contracts";

// Os 4 backends reais (mirror exato de planned_memory_backends()).
// Espelha GET /memory/backends (list_memory_backends).
export const MEMORY_BACKENDS: MemoryBackend[] = [
  {
    id: "postgres",
    engine: "PostgreSQL",
    role: "source_of_truth",
    responsibilities: ["MemoryItem", "agents", "sessions", "workflows", "events"],
  },
  {
    id: "redis",
    engine: "Redis",
    role: "short_lived_state",
    responsibilities: ["session cache", "locks", "rate limit", "light queue"],
  },
  {
    id: "qdrant",
    engine: "Qdrant",
    role: "semantic_retrieval",
    responsibilities: ["embeddings", "vector search", "semantic memory"],
  },
  {
    id: "neo4j",
    engine: "Neo4j",
    role: "relationship_context",
    responsibilities: ["relations", "GraphRAG", "connected context"],
  },
];

// Rótulos pt-BR Napse-facing para os papéis dos backends (role -> label).
export const BACKEND_ROLE_LABEL: Record<string, string> = {
  source_of_truth: "Fonte da verdade",
  short_lived_state: "Estado efêmero",
  semantic_retrieval: "Recuperação semântica",
  relationship_context: "Contexto de relações",
};

// Itens por store (plausível) — usado como chip/hint no grafo e no detalhe.
export const backendStats: Record<string, number> = {
  postgres: 1840,
  redis: 642,
  qdrant: 1200,
  neo4j: 386,
};

// ~8 itens variados. Sem read model de MemoryItem ainda no backend — projeção;
// trocar por client quando existir. createdAt em ISO (UTC) como o Python created_at.
export const MEMORY_ITEMS: MemoryItem[] = [
  {
    id: "mem-01",
    scope: "tenant",
    content:
      "Cliente prefere atendimento por WhatsApp no período da tarde e pediu para não receber ligações.",
    source: "WhatsApp",
    metadata: { contact: "+55 11 9xxxx-1234", channel: "whatsapp", intent: "preference" },
    createdAt: "2026-06-05T17:42:00Z",
  },
  {
    id: "mem-02",
    scope: "tenant",
    content:
      "Oportunidade movida para 'Proposta enviada' no CRM; valor estimado R$ 12.400 com fechamento previsto para julho.",
    source: "CRM",
    metadata: { dealId: "DEAL-8821", stage: "proposal", value: 12400 },
    createdAt: "2026-06-05T14:10:00Z",
  },
  {
    id: "mem-03",
    scope: "system",
    content:
      "Política de tom de voz: respostas cordiais, objetivas e em português do Brasil; evitar jargão interno.",
    source: "sistema",
    metadata: { policy: "tone_of_voice", locale: "pt-BR" },
    createdAt: "2026-06-04T09:00:00Z",
  },
  {
    id: "mem-04",
    scope: "tenant",
    content:
      "Resumo da sessão: cliente solicitou segunda via do boleto e confirmação de prazo de entrega.",
    source: "sessão",
    metadata: { sessionId: "ses-4471", turns: 6, resolved: true },
    createdAt: "2026-06-05T16:05:00Z",
  },
  {
    id: "mem-05",
    scope: "tenant",
    content:
      "Workflow de triagem classificou o ticket como 'financeiro' e encaminhou ao agente de cobrança.",
    source: "workflow",
    metadata: { workflowId: "wf-triagem", label: "financeiro" },
    createdAt: "2026-06-05T11:27:00Z",
  },
  {
    id: "mem-06",
    scope: "system",
    content:
      "Conhecimento do produto: o plano Pro inclui 10 mil mensagens/mês e integração com Notion.",
    source: "sistema",
    metadata: { topic: "pricing", plan: "pro" },
    createdAt: "2026-06-03T13:20:00Z",
  },
  {
    id: "mem-07",
    scope: "tenant",
    content:
      "Contato relacionado à conta master da empresa Acme; vincular interações futuras ao mesmo grupo.",
    source: "CRM",
    metadata: { account: "Acme", relation: "parent_account" },
    createdAt: "2026-06-04T18:55:00Z",
  },
  {
    id: "mem-08",
    scope: "tenant",
    content:
      "Cliente relatou insatisfação com o tempo de resposta anterior; priorizar SLA reduzido neste atendimento.",
    source: "WhatsApp",
    metadata: { sentiment: "negative", priority: "high" },
    createdAt: "2026-06-05T19:30:00Z",
  },
];

// KPIs da página — contados/plausíveis a partir de MEMORY_ITEMS + projeção de stores.
const tenantCount = MEMORY_ITEMS.filter((m) => m.scope === "tenant").length;
const systemCount = MEMORY_ITEMS.filter((m) => m.scope === "system").length;
const sourceCount = new Set(MEMORY_ITEMS.map((m) => m.source)).size;

export const MEMORY_KPIS = {
  total: 1840,
  tenant: 1200 + tenantCount,
  system: 386 + systemCount,
  sources: sourceCount,
};

// Políticas de retenção — projeção; cada uma com janela e escopo.
export interface RetentionPolicy {
  id: string;
  label: string;
  scope: MemoryScope;
  window: string;
  store: string;
}

export const RETENTION_POLICIES: RetentionPolicy[] = [
  {
    id: "ret-session",
    label: "Cache de sessão",
    scope: "tenant",
    window: "24 horas",
    store: "Redis",
  },
  {
    id: "ret-conversation",
    label: "Memória de conversa",
    scope: "tenant",
    window: "90 dias",
    store: "PostgreSQL",
  },
  {
    id: "ret-semantic",
    label: "Memória semântica",
    scope: "tenant",
    window: "180 dias",
    store: "Qdrant",
  },
  {
    id: "ret-system",
    label: "Conhecimento de sistema",
    scope: "system",
    window: "Permanente",
    store: "PostgreSQL",
  },
];

// Eventos recentes de memória (criada / atualizada / expirada).
export type MemoryEventKind = "created" | "updated" | "expired";

export interface MemoryEvent {
  id: string;
  kind: MemoryEventKind;
  message: string;
  store: string;
  createdAt: string; // ISO (UTC)
}

export const MEMORY_EVENT_META: Record<
  MemoryEventKind,
  { label: string; tone: "success" | "info" | "muted" }
> = {
  created: { label: "Criada", tone: "success" },
  updated: { label: "Atualizada", tone: "info" },
  expired: { label: "Expirada", tone: "muted" },
};

export const MEMORY_EVENTS: MemoryEvent[] = [
  {
    id: "evt-01",
    kind: "created",
    message: "Nova memória de preferência do cliente registrada via WhatsApp.",
    store: "PostgreSQL",
    createdAt: "2026-06-05T19:31:00Z",
  },
  {
    id: "evt-02",
    kind: "updated",
    message: "Embedding de memória semântica reindexado após edição de conteúdo.",
    store: "Qdrant",
    createdAt: "2026-06-05T18:12:00Z",
  },
  {
    id: "evt-03",
    kind: "expired",
    message: "Cache de sessão expirado pela política de 24 horas.",
    store: "Redis",
    createdAt: "2026-06-05T17:00:00Z",
  },
  {
    id: "evt-04",
    kind: "created",
    message: "Relação 'conta master' vinculada no grafo de contexto.",
    store: "Neo4j",
    createdAt: "2026-06-04T18:56:00Z",
  },
  {
    id: "evt-05",
    kind: "updated",
    message: "Estágio do negócio atualizado a partir do CRM.",
    store: "PostgreSQL",
    createdAt: "2026-06-05T14:11:00Z",
  },
];

// Rótulo + tom por escopo (Tenant / Sistema).
export const MEMORY_SCOPE_META: Record<
  MemoryScope,
  { label: string; tone: "info" | "muted" }
> = {
  tenant: { label: "Tenant", tone: "info" },
  system: { label: "Sistema", tone: "muted" },
};
