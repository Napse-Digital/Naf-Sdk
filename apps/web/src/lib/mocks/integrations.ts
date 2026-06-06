// Espelha GET /connectors (list_tool_connectors); superset de demonstração do registry atual (4 conectores) — trocar por client real quando ligado.
// Shape camelCase compatível com o endpoint backend GET /connectors
// (operation_id="list_tool_connectors"), que devolve
// { connectors: [{ id, name, status, category, implementation_status, capabilities[], surfaces[] }] }.
// O registry real hoje tem 4 conectores (whatsapp-business, slack, notion,
// postgresql); o restante abaixo é superset de demonstração shape-compatível.

import type { ToolConnectorStatus } from "./contracts";

export type ConnectorCategory =
  | "communication"
  | "productivity"
  | "data"
  | "crm"
  | "payments"
  | "calendar";

export interface ConnectorListItem {
  id: string;
  name: string;
  short: string; // crachá de 2-3 letras para o chip de ícone
  status: ToolConnectorStatus;
  category: ConnectorCategory;
  implementationStatus: string;
  capabilities: string[];
  surfaces: string[];
}

// ~14 conectores. Os 4 primeiros refletem o registry real (planned_adapter);
// os demais são demonstração com status/implementationStatus variados.
export const CONNECTORS: ConnectorListItem[] = [
  {
    id: "whatsapp-business",
    name: "WhatsApp Business",
    short: "WA",
    status: "connected",
    category: "communication",
    implementationStatus: "planned_adapter",
    capabilities: ["send_message", "receive_message", "templates", "media"],
    surfaces: ["chat", "agente"],
  },
  {
    id: "slack",
    name: "Slack",
    short: "SL",
    status: "connected",
    category: "communication",
    implementationStatus: "planned_adapter",
    capabilities: ["post_message", "channels", "threads", "notify"],
    surfaces: ["chat", "alertas"],
  },
  {
    id: "notion",
    name: "Notion",
    short: "NO",
    status: "available",
    category: "productivity",
    implementationStatus: "planned_adapter",
    capabilities: ["read_pages", "write_pages", "databases", "search"],
    surfaces: ["memória", "agente"],
  },
  {
    id: "postgresql",
    name: "PostgreSQL",
    short: "PG",
    status: "connected",
    category: "data",
    implementationStatus: "planned_adapter",
    capabilities: ["query", "write", "schema_introspect"],
    surfaces: ["dados", "memória"],
  },
  {
    id: "gmail",
    name: "Gmail",
    short: "GM",
    status: "connected",
    category: "communication",
    implementationStatus: "connected",
    capabilities: ["send_email", "read_inbox", "labels", "attachments"],
    surfaces: ["chat", "agente"],
  },
  {
    id: "google-drive",
    name: "Google Drive",
    short: "GD",
    status: "available",
    category: "productivity",
    implementationStatus: "available",
    capabilities: ["list_files", "read_file", "upload", "share"],
    surfaces: ["memória", "agente"],
  },
  {
    id: "google-calendar",
    name: "Google Calendar",
    short: "GC",
    status: "connected",
    category: "calendar",
    implementationStatus: "available",
    capabilities: ["list_events", "create_event", "update_event", "free_busy"],
    surfaces: ["agenda", "agente"],
  },
  {
    id: "hubspot",
    name: "HubSpot",
    short: "HS",
    status: "degraded",
    category: "crm",
    implementationStatus: "available",
    capabilities: ["contacts", "deals", "pipelines", "notes"],
    surfaces: ["agente", "dados"],
  },
  {
    id: "salesforce",
    name: "Salesforce",
    short: "SF",
    status: "available",
    category: "crm",
    implementationStatus: "planned_adapter",
    capabilities: ["leads", "opportunities", "accounts", "soql"],
    surfaces: ["agente", "dados"],
  },
  {
    id: "telegram",
    name: "Telegram",
    short: "TG",
    status: "available",
    category: "communication",
    implementationStatus: "available",
    capabilities: ["send_message", "receive_message", "bots", "groups"],
    surfaces: ["chat", "agente"],
  },
  {
    id: "instagram",
    name: "Instagram",
    short: "IG",
    status: "error",
    category: "communication",
    implementationStatus: "planned_adapter",
    capabilities: ["direct_messages", "comments", "media"],
    surfaces: ["chat"],
  },
  {
    id: "stripe",
    name: "Stripe",
    short: "ST",
    status: "connected",
    category: "payments",
    implementationStatus: "connected",
    capabilities: ["charges", "subscriptions", "invoices", "webhooks"],
    surfaces: ["agente", "dados"],
  },
  {
    id: "qdrant",
    name: "Qdrant",
    short: "QD",
    status: "connected",
    category: "data",
    implementationStatus: "connected",
    capabilities: ["vector_search", "upsert", "collections"],
    surfaces: ["memória"],
  },
  {
    id: "redis",
    name: "Redis",
    short: "RD",
    status: "degraded",
    category: "data",
    implementationStatus: "available",
    capabilities: ["cache", "pubsub", "rate_limit"],
    surfaces: ["memória", "dados"],
  },
];

// Rótulos pt-BR por categoria.
export const CATEGORY_META: Record<ConnectorCategory, { label: string }> = {
  communication: { label: "Mensageria" },
  productivity: { label: "Produtividade" },
  data: { label: "Dados" },
  crm: { label: "CRM" },
  payments: { label: "Pagamentos" },
  calendar: { label: "Agenda" },
};

// Rótulos pt-BR + tom por status operacional (ToolConnectorStatus).
export const STATUS_META: Record<
  ToolConnectorStatus,
  { label: string; tone: "success" | "muted" | "warning" | "danger" }
> = {
  connected: { label: "Conectado", tone: "success" },
  available: { label: "Disponível", tone: "muted" },
  degraded: { label: "Degradado", tone: "warning" },
  disabled: { label: "Desativado", tone: "muted" },
  error: { label: "Erro", tone: "danger" },
};

// KPIs derivados da lista (honestos: contados a partir de CONNECTORS).
// `uptime` é um indicador de demonstração (sem fonte de telemetria ainda).
export const INTEGRATION_KPIS = {
  connected: CONNECTORS.filter((c) => c.status === "connected").length,
  available: CONNECTORS.filter((c) => c.status === "available").length,
  uptime: "99,5%",
  errors: CONNECTORS.filter((c) => c.status === "error").length,
};
