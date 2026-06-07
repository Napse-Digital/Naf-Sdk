// Mock tipado dos Fluxos (canvas /workflows) do control plane Napse.
// Espelha o contrato canônico `WorkflowDefinition` (ver lib/mocks/contracts.ts →
// packages/core/src/naf_sdk/contracts/models.py). DECISÃO TRAVADA: a topologia do
// grafo é DERIVADA do `pattern` (o runtime tem 6 builders determinísticos), e
// NÃO de arestas armazenadas. O contrato não tem `edges` — elas são render-only,
// calculadas por `deriveFlow` a partir do padrão. Mock é ponte, não invenção.

import type {
  WorkflowDefinition,
  WorkflowPattern,
  WorkflowStepKind,
} from "@/lib/mocks/contracts";

// --- Tipos de apresentação (somente UI, não fazem parte do contrato) ----------

// Dados que viajam dentro de cada nó do React Flow (campo `data`).
export interface FlowNodeData {
  label: string; // nome do passo
  kind: WorkflowStepKind; // determina ícone/chip e sublabel
  [key: string]: unknown; // exigido pela tipagem de Node<T> do xyflow
}

// Aresta derivada (somente render). Nunca persistida no contrato.
export interface FlowEdgeData {
  id: string;
  source: string;
  target: string;
}

// --- Metadados por kind (rótulos pt-BR Napse-facing) --------------------------

export const STEP_KIND_META: Record<
  WorkflowStepKind,
  { label: string; icon?: string }
> = {
  input: { label: "Entrada", icon: "log-in" },
  classifier: { label: "Classificador", icon: "shield-check" },
  planner: { label: "Planejador", icon: "sparkles" },
  agent: { label: "Agente", icon: "bot" },
  tool: { label: "Ferramenta", icon: "wrench" },
  memory: { label: "Memória", icon: "database" },
  validation: { label: "Validação", icon: "shield-check" },
  synthesis: { label: "Síntese", icon: "git-merge" },
  output: { label: "Saída", icon: "send" },
};

// Paleta de blocos do painel esquerdo: todos os 9 kinds, em ordem de pipeline.
export const PALETTE: { kind: WorkflowStepKind; label: string }[] = [
  { kind: "input", label: "Entrada" },
  { kind: "classifier", label: "Classificador" },
  { kind: "planner", label: "Planejador" },
  { kind: "agent", label: "Agente" },
  { kind: "tool", label: "Ferramenta" },
  { kind: "memory", label: "Memória" },
  { kind: "validation", label: "Validação" },
  { kind: "synthesis", label: "Síntese" },
  { kind: "output", label: "Saída" },
];

// Rótulos pt-BR dos 6 padrões de fluxo (builders determinísticos do runtime).
export const PATTERN_META: Record<WorkflowPattern, { label: string }> = {
  classify_and_act: { label: "Classificar e agir" },
  fanout_and_synthesize: { label: "Distribuir e sintetizar" },
  adversarial_verification: { label: "Verificação adversarial" },
  generate_and_filter: { label: "Gerar e filtrar" },
  tournament: { label: "Torneio" },
  loop_until_done: { label: "Repetir até concluir" },
};

// --- Mocks de fluxos (~3 padrões) ---------------------------------------------

export const WORKFLOWS: WorkflowDefinition[] = [
  {
    id: "wf_atendimento",
    name: "Atendimento ao cliente",
    pattern: "classify_and_act",
    version: "1.4.0",
    steps: [
      { id: "wf_atendimento_in", name: "Mensagem recebida", kind: "input" },
      { id: "wf_atendimento_cls", name: "Classificar intenção", kind: "classifier" },
      { id: "wf_atendimento_ag", name: "Agente de suporte", kind: "agent" },
      { id: "wf_atendimento_tool", name: "Consultar pedido", kind: "tool" },
      { id: "wf_atendimento_val", name: "Validar resposta", kind: "validation" },
      { id: "wf_atendimento_out", name: "Responder cliente", kind: "output" },
    ],
  },
  {
    id: "wf_vendas",
    name: "Qualificação de vendas",
    pattern: "fanout_and_synthesize",
    version: "2.1.0",
    steps: [
      { id: "wf_vendas_in", name: "Lead recebido", kind: "input" },
      { id: "wf_vendas_planner", name: "Planejar abordagem", kind: "planner" },
      { id: "wf_vendas_enrich", name: "Enriquecer dados", kind: "tool" },
      { id: "wf_vendas_score", name: "Pontuar lead", kind: "agent" },
      { id: "wf_vendas_history", name: "Histórico do cliente", kind: "memory" },
      { id: "wf_vendas_synth", name: "Sintetizar proposta", kind: "synthesis" },
      { id: "wf_vendas_out", name: "Encaminhar ao vendedor", kind: "output" },
    ],
  },
  {
    id: "wf_financeiro",
    name: "Conciliação financeira",
    pattern: "loop_until_done",
    version: "1.0.3",
    steps: [
      { id: "wf_financeiro_in", name: "Lote de lançamentos", kind: "input" },
      { id: "wf_financeiro_ag", name: "Agente conciliador", kind: "agent" },
      { id: "wf_financeiro_tool", name: "Conferir extrato", kind: "tool" },
      { id: "wf_financeiro_val", name: "Checar divergências", kind: "validation" },
      { id: "wf_financeiro_out", name: "Fechar conciliação", kind: "output" },
    ],
  },
];

// --- KPIs do topo da página (plausíveis) --------------------------------------

export const WORKFLOW_KPIS: {
  executions: number;
  successRate: number; // 0..1
  avgDurationLabel: string;
  activeWorkflows: number;
} = {
  executions: 1248,
  successRate: 0.985,
  avgDurationLabel: "1m 42s",
  activeWorkflows: 24,
};

// --- Layout determinístico do grafo -------------------------------------------

// Geometria fixa (sem random/Date.now). Coordenadas em px no espaço do canvas.
const COL = 240; // distância horizontal entre colunas
const ROW = 130; // distância vertical entre linhas (fan-out)
const X0 = 80; // origem x
const Y_MID = 220; // linha central (eixo)

function node(
  step: { id: string; name: string; kind: WorkflowStepKind },
  x: number,
  y: number
): { id: string; type: "flowNode"; position: { x: number; y: number }; data: FlowNodeData } {
  return {
    id: step.id,
    type: "flowNode",
    position: { x, y },
    data: { label: step.name, kind: step.kind },
  };
}

function edge(source: string, target: string): FlowEdgeData {
  return { id: `${source}->${target}`, source, target };
}

// Cadeia linear: passos em sequência, conectados 1→2→3…
function chain(def: WorkflowDefinition) {
  const nodes = def.steps.map((s, i) => node(s, X0 + i * COL, Y_MID));
  const edges: FlowEdgeData[] = [];
  for (let i = 0; i < def.steps.length - 1; i += 1) {
    edges.push(edge(def.steps[i].id, def.steps[i + 1].id));
  }
  return { nodes, edges };
}

// Fan-out + convergência: primeiro passo → distribui para os do meio →
// converge no último (síntese). Usado por fanout_and_synthesize.
function fanout(def: WorkflowDefinition) {
  const steps = def.steps;
  // Degenera para cadeia se não houver "meio" suficiente.
  if (steps.length < 3) return chain(def);

  const first = steps[0];
  const last = steps[steps.length - 1];
  const middle = steps.slice(1, -1);

  const nodes = [node(first, X0, Y_MID)];
  // Espalha os passos do meio verticalmente na coluna central.
  const top = Y_MID - ((middle.length - 1) * ROW) / 2;
  middle.forEach((s, i) => {
    nodes.push(node(s, X0 + COL, top + i * ROW));
  });
  nodes.push(node(last, X0 + 2 * COL, Y_MID));

  const edges: FlowEdgeData[] = [];
  for (const s of middle) edges.push(edge(first.id, s.id));
  for (const s of middle) edges.push(edge(s.id, last.id));
  return { nodes, edges };
}

// Gerar e filtrar: gerador → ramos paralelos de geração → filtro/validação final.
// Variante de fan-out onde a convergência é um filtro (penúltimo) antes da saída.
function generateAndFilter(def: WorkflowDefinition) {
  const steps = def.steps;
  if (steps.length < 4) return fanout(def);

  const first = steps[0];
  const filter = steps[steps.length - 2];
  const out = steps[steps.length - 1];
  const generators = steps.slice(1, -2);

  const nodes = [node(first, X0, Y_MID)];
  const top = Y_MID - ((generators.length - 1) * ROW) / 2;
  generators.forEach((s, i) => {
    nodes.push(node(s, X0 + COL, top + i * ROW));
  });
  nodes.push(node(filter, X0 + 2 * COL, Y_MID));
  nodes.push(node(out, X0 + 3 * COL, Y_MID));

  const edges: FlowEdgeData[] = [];
  for (const s of generators) edges.push(edge(first.id, s.id));
  for (const s of generators) edges.push(edge(s.id, filter.id));
  edges.push(edge(filter.id, out.id));
  return { nodes, edges };
}

// Verificação adversarial: gerador e crítico em par, com reconciliação.
// Layout em "diamante": entrada → {gerador, crítico} → reconciliação → saída.
function adversarial(def: WorkflowDefinition) {
  const steps = def.steps;
  if (steps.length < 4) return chain(def);

  const first = steps[0];
  const last = steps[steps.length - 1];
  const pair = steps.slice(1, -1);

  const nodes = [node(first, X0, Y_MID)];
  const top = Y_MID - ((pair.length - 1) * ROW) / 2;
  pair.forEach((s, i) => {
    nodes.push(node(s, X0 + COL, top + i * ROW));
  });
  nodes.push(node(last, X0 + 2 * COL, Y_MID));

  const edges: FlowEdgeData[] = [];
  for (const s of pair) edges.push(edge(first.id, s.id));
  for (const s of pair) edges.push(edge(s.id, last.id));
  return { nodes, edges };
}

// Torneio: competidores em paralelo, eliminados rumo a um vencedor (síntese).
// Layout: entrada → competidores (coluna) → final → saída.
function tournament(def: WorkflowDefinition) {
  return generateAndFilter(def);
}

// Helper puro: deriva nós + arestas do fluxo a partir do `pattern`.
// classify_and_act / loop_until_done = cadeia linear;
// fanout_and_synthesize = fan-out + convergência;
// generate_and_filter / tournament = ramos paralelos + filtro;
// adversarial_verification = diamante (par gerador/crítico);
// default = cadeia linear.
export function deriveFlow(def: WorkflowDefinition): {
  nodes: ReturnType<typeof node>[];
  edges: FlowEdgeData[];
} {
  switch (def.pattern) {
    case "fanout_and_synthesize":
      return fanout(def);
    case "generate_and_filter":
      return generateAndFilter(def);
    case "tournament":
      return tournament(def);
    case "adversarial_verification":
      return adversarial(def);
    case "classify_and_act":
    case "loop_until_done":
    default:
      return chain(def);
  }
}
