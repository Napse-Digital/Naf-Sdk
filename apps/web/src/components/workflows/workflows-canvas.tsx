"use client";

// Orquestrador do canvas de Fluxos (/workflows). Layout em 3 colunas:
//  - esquerda: paleta de blocos (clicar adiciona um passo do kind ao fluxo ativo);
//  - centro: <ReactFlow> com nós customizados, derivados do PADRÃO do fluxo
//    (deriveFlow — arestas são render-only, nunca persistidas);
//  - direita: <NodeConfigPanel> do nó selecionado.
// Cabeçalho: troca o fluxo ativo (Select) + badge do padrão + KPIs.
// O estado (fluxo ativo, nó selecionado, nós/arestas locais) vive aqui.
import { useCallback, useMemo, useState } from "react";
import {
  Background,
  BackgroundVariant,
  Controls,
  MiniMap,
  ReactFlow,
  type Edge,
  type Node,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import {
  Activity,
  CheckCircle2,
  Layers,
  Plus,
  Timer,
  type LucideIcon,
} from "lucide-react";

import { cn } from "@/lib/utils";
import type { WorkflowStepKind } from "@/lib/mocks/contracts";
import {
  deriveFlow,
  PALETTE,
  PATTERN_META,
  STEP_KIND_META,
  WORKFLOW_KPIS,
  WORKFLOWS,
  type FlowNodeData,
} from "@/lib/mocks/workflows";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { FlowNode } from "./flow-node";
import { NodeConfigPanel, type NodeConfig } from "./node-config-panel";

// Memoizado em módulo: exigido pelo React Flow (evita warning de re-criação).
const nodeTypes = { flowNode: FlowNode };

type FlowNodeT = Node<FlowNodeData>;

// Converte a saída de deriveFlow em shapes de Node/Edge do xyflow.
function buildGraph(workflowId: string): { nodes: FlowNodeT[]; edges: Edge[] } {
  const def = WORKFLOWS.find((w) => w.id === workflowId) ?? WORKFLOWS[0];
  const { nodes, edges } = deriveFlow(def);
  return {
    nodes: nodes as FlowNodeT[],
    edges: edges.map((e) => ({
      id: e.id,
      source: e.source,
      target: e.target,
      type: "smoothstep",
      animated: true,
      style: { stroke: "#10b981", strokeWidth: 2 },
    })),
  };
}

function KpiPill({
  icon: Icon,
  label,
  value,
}: {
  icon: LucideIcon;
  label: string;
  value: string;
}) {
  return (
    <div className="flex items-center gap-2 rounded-lg border border-border bg-card px-3 py-1.5">
      <span className="flex size-7 items-center justify-center rounded-md bg-accent text-accent-foreground">
        <Icon className="size-3.5" aria-hidden />
      </span>
      <div className="leading-tight">
        <p className="text-sm font-semibold tabular-nums text-foreground">
          {value}
        </p>
        <p className="text-[11px] text-muted-foreground">{label}</p>
      </div>
    </div>
  );
}

export function WorkflowsCanvas() {
  const [activeId, setActiveId] = useState<string>(WORKFLOWS[0].id);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [graph, setGraph] = useState(() => buildGraph(WORKFLOWS[0].id));
  // Patches de config por nó (nome, modelo, temperatura, fallback…).
  const [configs, setConfigs] = useState<Record<string, Partial<NodeConfig>>>(
    {}
  );
  // Contador estável para ids de novos passos (sem random/Date.now em render).
  const [addCount, setAddCount] = useState(0);

  const activeDef = useMemo(
    () => WORKFLOWS.find((w) => w.id === activeId) ?? WORKFLOWS[0],
    [activeId]
  );

  // Troca o fluxo ativo: re-deriva o grafo e limpa a seleção (sem useEffect —
  // evita cascading renders; a topologia segue o padrão do novo fluxo).
  const onWorkflowChange = useCallback((id: string) => {
    setActiveId(id);
    setGraph(buildGraph(id));
    setSelectedId(null);
  }, []);

  const onNodeClick = useCallback(
    (_: unknown, node: FlowNodeT) => setSelectedId(node.id),
    []
  );

  // Adiciona um passo do kind à frente do fluxo ativo e re-deriva a topologia.
  // Reconstrói a partir de uma definição estendida para que as arestas sigam
  // o padrão (continuam render-only, nunca persistidas).
  const addBlock = useCallback(
    (kind: WorkflowStepKind) => {
      const newId = `${activeDef.id}_added_${addCount}`;
      setAddCount((c) => c + 1);
      const extendedDef = {
        ...activeDef,
        steps: [
          ...activeDef.steps,
          { id: newId, name: STEP_KIND_META[kind].label, kind },
        ],
      };
      const { nodes, edges } = deriveFlow(extendedDef);
      setGraph({
        nodes: nodes as FlowNodeT[],
        edges: edges.map((e) => ({
          id: e.id,
          source: e.source,
          target: e.target,
          type: "smoothstep",
          animated: true,
          style: { stroke: "#10b981", strokeWidth: 2 },
        })),
      });
      setSelectedId(newId);
    },
    [activeDef, addCount]
  );

  // Config do nó selecionado (merge dos dados do grafo + patches locais).
  const selectedConfig: NodeConfig | null = useMemo(() => {
    if (!selectedId) return null;
    const n = graph.nodes.find((node) => node.id === selectedId);
    if (!n) return null;
    const patch = configs[selectedId] ?? {};
    return {
      id: n.id,
      name: patch.name ?? n.data.label,
      kind: patch.kind ?? n.data.kind,
      model: patch.model ?? "gpt-4o-mini",
      temperature: patch.temperature ?? 0.2,
      fallback: patch.fallback ?? false,
    };
  }, [selectedId, graph.nodes, configs]);

  // Aplica um patch de config; reflete nome/kind nos dados do nó no canvas.
  const onConfigChange = useCallback(
    (patch: Partial<NodeConfig>) => {
      if (!selectedId) return;
      setConfigs((prev) => ({
        ...prev,
        [selectedId]: { ...prev[selectedId], ...patch },
      }));
      if (patch.name !== undefined || patch.kind !== undefined) {
        setGraph((prev) => ({
          ...prev,
          nodes: prev.nodes.map((node) =>
            node.id === selectedId
              ? {
                  ...node,
                  data: {
                    ...node.data,
                    label: patch.name ?? node.data.label,
                    kind: patch.kind ?? node.data.kind,
                  },
                }
              : node
          ),
        }));
      }
    },
    [selectedId]
  );

  // Realça o nó selecionado para o estilo `selected` do React Flow.
  const renderedNodes = useMemo(
    () =>
      graph.nodes.map((n) => ({ ...n, selected: n.id === selectedId })),
    [graph.nodes, selectedId]
  );

  return (
    <div className="flex h-[calc(100svh-4rem)] flex-col">
      {/* Cabeçalho: troca de fluxo + padrão + KPIs */}
      <div className="flex flex-wrap items-center gap-3 border-b border-border/70 px-4 py-3">
        <Select
          value={activeId}
          onValueChange={(value) => onWorkflowChange(value as string)}
          items={Object.fromEntries(WORKFLOWS.map((w) => [w.id, w.name]))}
        >
          <SelectTrigger className="min-w-56">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {WORKFLOWS.map((w) => (
              <SelectItem key={w.id} value={w.id}>
                {w.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <span className="inline-flex items-center gap-1.5 rounded-full border border-primary/30 bg-accent px-2.5 py-1 text-xs font-medium text-accent-foreground">
          {PATTERN_META[activeDef.pattern].label}
        </span>
        <span className="hidden text-xs text-muted-foreground sm:inline">
          v{activeDef.version}
        </span>

        <div className="ml-auto hidden flex-wrap items-center gap-2 lg:flex">
          <KpiPill
            icon={Activity}
            label="Execuções"
            value={WORKFLOW_KPIS.executions.toLocaleString("pt-BR")}
          />
          <KpiPill
            icon={CheckCircle2}
            label="Taxa de sucesso"
            value={`${(WORKFLOW_KPIS.successRate * 100).toFixed(1)}%`}
          />
          <KpiPill
            icon={Timer}
            label="Tempo médio"
            value={WORKFLOW_KPIS.avgDurationLabel}
          />
          <KpiPill
            icon={Layers}
            label="Fluxos ativos"
            value={String(WORKFLOW_KPIS.activeWorkflows)}
          />
        </div>
      </div>

      {/* 3 colunas */}
      <div className="flex min-h-0 flex-1">
        {/* Paleta */}
        <aside className="hidden w-56 shrink-0 flex-col border-r border-border/70 md:flex">
          <div className="border-b border-border/70 px-4 py-3">
            <p className="text-sm font-semibold text-foreground">Blocos</p>
            <p className="text-xs text-muted-foreground">
              Clique para adicionar ao fluxo
            </p>
          </div>
          <div className="flex-1 space-y-1.5 overflow-y-auto p-3">
            {PALETTE.map((block) => (
              <button
                key={block.kind}
                type="button"
                onClick={() => addBlock(block.kind)}
                className={cn(
                  "group flex w-full items-center gap-2.5 rounded-lg border border-border bg-card px-3 py-2 text-left text-sm font-medium text-foreground transition-colors",
                  "hover:border-primary/40 hover:bg-accent"
                )}
              >
                <span className="flex size-7 shrink-0 items-center justify-center rounded-md bg-accent text-accent-foreground group-hover:bg-primary group-hover:text-primary-foreground">
                  <Plus className="size-3.5" aria-hidden />
                </span>
                {block.label}
              </button>
            ))}
          </div>
        </aside>

        {/* Canvas */}
        <div className="bg-dotgrid relative min-w-0 flex-1">
          <ReactFlow
            nodes={renderedNodes}
            edges={graph.edges}
            nodeTypes={nodeTypes}
            onNodeClick={onNodeClick}
            onPaneClick={() => setSelectedId(null)}
            fitView
            fitViewOptions={{ padding: 0.2 }}
            proOptions={{ hideAttribution: true }}
            nodesDraggable
            nodesConnectable={false}
            elementsSelectable
          >
            <Background variant={BackgroundVariant.Dots} gap={20} size={1} />
            <Controls showInteractive={false} />
            <MiniMap
              pannable
              zoomable
              nodeColor="#10b981"
              maskColor="rgba(15,23,42,0.06)"
            />
          </ReactFlow>
        </div>

        {/* Config do nó */}
        <aside className="hidden w-80 shrink-0 border-l border-border/70 lg:block">
          <NodeConfigPanel config={selectedConfig} onChange={onConfigChange} />
        </aside>
      </div>
    </div>
  );
}
