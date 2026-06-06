// Dados mockados da página Agenda (/agenda): eventos operacionais do calendário.
// Tipados sobre os contratos (./contracts, espelho de naf_sdk.contracts.models).
// Shape compatível com GET /v1/agenda/events — mock é ponte: trocar por client /v1/* quando existir.

import type { AgendaEvent, AgendaEventStatus } from "./contracts";

// Rótulo pt-BR + tom semântico + cor (hex) por status — usado na legenda e no calendário.
export const AGENDA_STATUS_META: Record<
  AgendaEventStatus,
  { label: string; tone: "info" | "primary" | "success" | "warning" | "danger"; hex: string }
> = {
  scheduled: { label: "Agendado", tone: "info", hex: "#0ea5e9" },
  running: { label: "Em execução", tone: "primary", hex: "#10b981" },
  blocked: { label: "Bloqueado", tone: "warning", hex: "#f59e0b" },
  succeeded: { label: "Concluído", tone: "success", hex: "#059669" },
  failed: { label: "Falhou", tone: "danger", hex: "#ef4444" },
};

// Eventos espalhados pela semana de 2026-06-08..2026-06-13, cobrindo todos os status.
export const AGENDA_EVENTS: AgendaEvent[] = [
  {
    id: "evt_0001",
    title: "Triagem de atendimento — turno manhã",
    status: "running",
    startsAt: "2026-06-08T08:00:00-03:00",
    endsAt: "2026-06-08T12:00:00-03:00",
    agentId: "agent_atendimento",
    workflowId: "wf_atendimento",
    metadata: { canal: "WhatsApp", tickets: 142, prioridade: "alta" },
  },
  {
    id: "evt_0002",
    title: "Qualificação de leads — campanha junho",
    status: "scheduled",
    startsAt: "2026-06-08T14:00:00-03:00",
    endsAt: "2026-06-08T15:30:00-03:00",
    agentId: "agent_vendas",
    workflowId: "wf_vendas",
    metadata: { origem: "landing", leads: 58 },
  },
  {
    id: "evt_0003",
    title: "Conciliação financeira diária",
    status: "blocked",
    startsAt: "2026-06-08T18:00:00-03:00",
    endsAt: "2026-06-08T19:00:00-03:00",
    agentId: "agent_financeiro",
    workflowId: "wf_financeiro",
    metadata: { motivo: "eval sem baseline", gate: "eval_obrigatorio" },
  },
  {
    id: "evt_0004",
    title: "Resumo de conversas — diário",
    status: "succeeded",
    startsAt: "2026-06-09T09:00:00-03:00",
    endsAt: "2026-06-09T09:45:00-03:00",
    agentId: "agent_atendimento",
    workflowId: "wf_atendimento",
    metadata: { resumos: 312, tokens: 184000 },
  },
  {
    id: "evt_0005",
    title: "Follow-up de propostas comerciais",
    status: "scheduled",
    startsAt: "2026-06-09T13:00:00-03:00",
    endsAt: "2026-06-09T16:00:00-03:00",
    agentId: "agent_vendas",
    workflowId: "wf_vendas",
    metadata: { propostas: 24, valor_total: 187500 },
  },
  {
    id: "evt_0006",
    title: "Fechamento financeiro do dia",
    status: "failed",
    startsAt: "2026-06-09T20:00:00-03:00",
    endsAt: "2026-06-09T20:30:00-03:00",
    agentId: "agent_financeiro",
    workflowId: "wf_financeiro",
    metadata: { erro: "timeout no conector ERP", tentativas: 3 },
  },
  {
    id: "evt_0007",
    title: "Atendimento — turno tarde",
    status: "running",
    startsAt: "2026-06-10T13:00:00-03:00",
    endsAt: "2026-06-10T18:00:00-03:00",
    agentId: "agent_atendimento",
    workflowId: "wf_atendimento",
    metadata: { canal: "Chat web", agentes: 2 },
  },
  {
    id: "evt_0008",
    title: "Revisão de carteira de vendas",
    status: "succeeded",
    startsAt: "2026-06-11T10:00:00-03:00",
    endsAt: "2026-06-11T11:30:00-03:00",
    agentId: "agent_vendas",
    workflowId: "wf_vendas",
    metadata: { contas: 96, recomendacoes: 12 },
  },
  {
    id: "evt_0009",
    title: "Conciliação financeira semanal",
    status: "scheduled",
    startsAt: "2026-06-12T18:00:00-03:00",
    endsAt: "2026-06-12T19:30:00-03:00",
    agentId: "agent_financeiro",
    workflowId: "wf_financeiro",
    metadata: { periodo: "semana 24", lancamentos: 1840 },
  },
  {
    id: "evt_0010",
    title: "Mutirão de atendimento — sábado",
    status: "scheduled",
    startsAt: "2026-06-13T09:00:00-03:00",
    endsAt: "2026-06-13T13:00:00-03:00",
    agentId: "agent_atendimento",
    workflowId: "wf_atendimento",
    metadata: { canal: "Multicanal", meta_tickets: 200 },
  },
];
