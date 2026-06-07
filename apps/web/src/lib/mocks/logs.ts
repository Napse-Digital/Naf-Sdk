// Espelha GET /events (list_events) — Event canônico; trocar por client quando ligar a API.
// Fonte de verdade dos shapes: packages/core/src/naf_sdk/contracts/models.py (Event)
// e dos fixtures: list_control_plane_events() (catalog.py do Codex). Ponte para o
// frontend; createdAt em ISO (UTC) como o Python created_at. Os 8 EventType cobertos.

import type { EventType, NafEvent } from "./contracts";

// ~12 eventos determinísticos cobrindo TODOS os 8 EventType, com payload realista,
// correlationId e createdAt variados recentes. Espelha os fixtures do catálogo
// (evt_audit_lock_created, evt_checkpoint_progress, evt_eval_financeiro_blocked,
// evt_tool_call_notion_fetch, evt_workflow_agenda_handoff) + extras.
export const EVENTS: NafEvent[] = [
  {
    id: "evt_audit_lock_created",
    eventType: "audit",
    subjectId: "F0-frontend-logs",
    message: "Lock de task criado: único escritor para F0-frontend-logs.",
    payload: { lock: "F0-frontend-logs.lock", actor: "claude", action: "acquire" },
    correlationId: "corr-audit-9f21",
    createdAt: "2026-06-07T08:02:00Z",
  },
  {
    id: "evt_checkpoint_progress",
    eventType: "checkpoint",
    subjectId: "F0-frontend-chat",
    message: "Checkpoint de progresso atualizado em .napse/progress.md.",
    payload: { file: ".napse/progress.md", stage: "F0", peer: "codex" },
    correlationId: "corr-ckpt-1a44",
    createdAt: "2026-06-07T07:48:00Z",
  },
  {
    id: "evt_eval_financeiro_blocked",
    eventType: "eval",
    subjectId: "agente-cobranca",
    message: "Liberação bloqueada: eval do agente de cobrança sem baseline aprovado.",
    payload: { manifest: "eval-cobranca", reason: "missing_baseline", gate: "release" },
    correlationId: "corr-eval-7c08",
    createdAt: "2026-06-07T07:31:00Z",
  },
  {
    id: "evt_tool_call_notion_fetch",
    eventType: "tool_call",
    subjectId: "notion.fetch",
    message: "Chamada de ferramenta Notion concluída (notion-fetch) em 412 ms.",
    payload: { tool: "notion-fetch", durationMs: 412, status: "ok", pages: 3 },
    correlationId: "corr-tool-3d19",
    createdAt: "2026-06-07T07:15:00Z",
  },
  {
    id: "evt_workflow_agenda_handoff",
    eventType: "workflow",
    subjectId: "wf-agenda-handoff",
    message: "Workflow de handoff de agenda concluído com sucesso.",
    payload: {
      pattern: "classify_and_act",
      runId: "run-8821",
      status: "succeeded",
      steps: 5,
    },
    correlationId: "corr-wf-5e72",
    createdAt: "2026-06-07T06:59:00Z",
  },
  {
    id: "evt_agent_activated",
    eventType: "agent",
    subjectId: "agente-triagem",
    message: "Agente de triagem ativado após PASS no eval.",
    payload: { agentId: "agente-triagem", from: "draft", to: "active" },
    correlationId: "corr-agent-b310",
    createdAt: "2026-06-07T06:40:00Z",
  },
  {
    id: "evt_memory_write",
    eventType: "memory",
    subjectId: "mem-01",
    message: "Memória de preferência do cliente escrita no PostgreSQL.",
    payload: { store: "postgres", scope: "tenant", source: "whatsapp" },
    correlationId: "corr-mem-2f87",
    createdAt: "2026-06-07T06:22:00Z",
  },
  {
    id: "evt_gate_pass",
    eventType: "gate",
    subjectId: "gate-tdd",
    message: "Gate TDD aprovado (PASS): testes verdes na suíte de cobrança.",
    payload: { gate: "tdd", result: "PASS", attempts: 1, suite: "cobranca" },
    correlationId: "corr-gate-44a1",
    createdAt: "2026-06-07T06:05:00Z",
  },
  {
    id: "evt_gate_failed",
    eventType: "gate",
    subjectId: "gate-grill-me",
    message: "Gate grill-me reprovado: plano sem critério de aceite definido.",
    payload: { gate: "grill-me", result: "FAIL", attempts: 2, missing: "acceptance" },
    correlationId: "corr-gate-90cd",
    createdAt: "2026-06-06T22:48:00Z",
  },
  {
    id: "evt_tool_call_crm_sync",
    eventType: "tool_call",
    subjectId: "crm.sync",
    message: "Sincronização com CRM degradada: 1 de 3 lotes com retry.",
    payload: { tool: "crm-sync", status: "degraded", batches: 3, retries: 1 },
    correlationId: "corr-tool-6b54",
    createdAt: "2026-06-06T21:30:00Z",
  },
  {
    id: "evt_eval_passing",
    eventType: "eval",
    subjectId: "agente-atendimento",
    message: "Eval do agente de atendimento PASS: 18/18 casos acima do baseline.",
    payload: { manifest: "eval-atendimento", cases: 18, passed: 18, status: "passing" },
    correlationId: "corr-eval-1ee2",
    createdAt: "2026-06-06T20:12:00Z",
  },
  {
    id: "evt_audit_settings_changed",
    eventType: "audit",
    subjectId: "tenant-acme",
    message: "Configuração de retenção alterada para 90 dias por um administrador.",
    payload: { setting: "retention_window", from: "30d", to: "90d", actor: "admin" },
    correlationId: "corr-audit-7710",
    createdAt: "2026-06-06T19:04:00Z",
  },
];

// Rótulo pt-BR + tom por tipo de evento (Napse-facing).
export const EVENT_TYPE_META: Record<
  EventType,
  { label: string; tone: "success" | "info" | "warning" | "danger" | "muted" | "primary" }
> = {
  agent: { label: "Agente", tone: "success" },
  workflow: { label: "Workflow", tone: "primary" },
  tool_call: { label: "Chamada de ferramenta", tone: "info" },
  memory: { label: "Memória", tone: "info" },
  gate: { label: "Gate", tone: "warning" },
  eval: { label: "Eval", tone: "info" },
  checkpoint: { label: "Checkpoint", tone: "muted" },
  audit: { label: "Auditoria", tone: "muted" },
};

// KPIs da página — contados a partir de EVENTS.
export const LOG_KPIS = {
  total: EVENTS.length,
  audit: EVENTS.filter((e) => e.eventType === "audit").length,
  evals: EVENTS.filter((e) => e.eventType === "eval").length,
  gates: EVENTS.filter((e) => e.eventType === "gate").length,
};
