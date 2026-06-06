// Dados mockados da página Chat (/chat) do control plane Napse.
// Projeção de frontend; pendente de contrato canônico do Codex (Message/ChatThread/ChatTurn)
// — trocar por client /v1/chat/* quando existir. Mock é ponte, não invenção.

export type ChatRole = "agent" | "user";

export interface PlanStep {
  id: string;
  label: string;
  detail: string;
  status: "done" | "running" | "pending";
}

export interface ChatMessage {
  id: string;
  role: ChatRole;
  content: string;
  createdAt: string;
  plan?: PlanStep[];
}

export interface ContextItem {
  id: string;
  label: string;
  value: string;
  source: string;
}

export interface RunningAction {
  id: string;
  label: string;
  status: "running" | "queued" | "done";
}

// Conversa de exemplo (espelha chat.png): saudação do agente, pergunta do usuário,
// resposta com "Plano de execução sugerido" (Pesquisa / Processamento / Revisão).
export const THREAD: ChatMessage[] = [
  {
    id: "msg_1",
    role: "agent",
    content:
      "Olá! Sou o Agente Generalista. Posso analisar dados, executar fluxos e acionar integrações pela operação. Como posso ajudar hoje?",
    createdAt: "2026-06-06T15:38:00Z",
  },
  {
    id: "msg_2",
    role: "user",
    content:
      "Preciso de um resumo dos atendimentos de ontem com os principais motivos de contato.",
    createdAt: "2026-06-06T15:38:42Z",
  },
  {
    id: "msg_3",
    role: "agent",
    content:
      "Perfeito. Posso montar esse resumo para você. Aqui está o plano que vou seguir:",
    createdAt: "2026-06-06T15:38:55Z",
    plan: [
      {
        id: "step_1",
        label: "Pesquisa",
        detail: "Coletar atendimentos de ontem no CRM e no WhatsApp.",
        status: "done",
      },
      {
        id: "step_2",
        label: "Processamento",
        detail: "Agrupar por motivo de contato e calcular volumes.",
        status: "running",
      },
      {
        id: "step_3",
        label: "Revisão",
        detail: "Validar os números e formatar o resumo final.",
        status: "pending",
      },
    ],
  },
  {
    id: "msg_4",
    role: "user",
    content: "Ótimo. Pode incluir também a taxa de resolução no primeiro contato?",
    createdAt: "2026-06-06T15:39:20Z",
  },
  {
    id: "msg_5",
    role: "agent",
    content:
      "Sim, vou incluir a taxa de resolução no primeiro contato no resumo. Já estou consolidando os dados.",
    createdAt: "2026-06-06T15:39:31Z",
  },
  {
    id: "msg_6",
    role: "user",
    content: "Perfeito, fico no aguardo.",
    createdAt: "2026-06-06T15:39:48Z",
  },
  {
    id: "msg_7",
    role: "agent",
    content:
      "Resumo pronto: 248 atendimentos ontem, sendo os principais motivos segunda via (32%), suporte técnico (27%) e dúvidas de cobrança (19%). A resolução no primeiro contato ficou em 92%.",
    createdAt: "2026-06-06T15:40:05Z",
  },
];

// Sugestões rápidas (chips) acima do input.
export const SUGGESTIONS: string[] = [
  "Resumir atendimentos de ontem",
  "Listar agentes bloqueados por eval",
  "Status das integrações agora",
  "Próximos eventos da agenda",
];

// Itens de memória/contexto visíveis no painel lateral direito.
export const CONTEXT_ITEMS: ContextItem[] = [
  {
    id: "ctx_1",
    label: "Tenant",
    value: "Napse Digital Solutions",
    source: "Sessão",
  },
  {
    id: "ctx_2",
    label: "Canal preferido",
    value: "WhatsApp",
    source: "Memória do tenant",
  },
  {
    id: "ctx_3",
    label: "Última conversa",
    value: "Conciliação de cobrança",
    source: "Histórico",
  },
  {
    id: "ctx_4",
    label: "Política ativa",
    value: "Atendimento omnichannel v1.2",
    source: "Workflow",
  },
];

// Ações que o agente está executando agora (mock de observabilidade).
export const RUNNING_ACTIONS: RunningAction[] = [
  { id: "act_1", label: "Consultando CRM", status: "running" },
  { id: "act_2", label: "Agrupando motivos de contato", status: "running" },
  { id: "act_3", label: "Gerando resumo final", status: "queued" },
];
