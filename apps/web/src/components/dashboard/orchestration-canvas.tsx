// Pré-visualização do canvas de orquestração (motivo node-graph da marca).
// Versão presentacional/estática para a Visão geral; o canvas editável usa
// @xyflow/react na página /workflows. Passos vêm de CANVAS_STEPS (WorkflowStep).
import {
  Bot,
  LogIn,
  Send,
  ShieldCheck,
  Sparkles,
  Wrench,
  type LucideIcon,
} from "lucide-react";

import type { WorkflowStepKind } from "@/lib/mocks/contracts";
import { LogoMark } from "@/components/brand/logo";

interface CanvasNode {
  id: string;
  name: string;
  kind: WorkflowStepKind;
  x: number;
  y: number;
  primary?: boolean;
}

// Coordenadas no espaço do SVG (880 x 300). Cards são sobrepostos no mesmo ponto.
const NODES: CanvasNode[] = [
  { id: "step_input", name: "Entrada", kind: "input", x: 70, y: 150 },
  { id: "step_agent", name: "Agente Generalista", kind: "agent", x: 255, y: 150, primary: true },
  { id: "step_tool", name: "Ferramentas", kind: "tool", x: 480, y: 68 },
  { id: "step_memory", name: "Memória", kind: "memory", x: 480, y: 232 },
  { id: "step_validation", name: "Validação", kind: "validation", x: 670, y: 150 },
  { id: "step_output", name: "Saída", kind: "output", x: 810, y: 150 },
];

const EDGES = [
  "M70 150 C 160 150, 175 150, 255 150",
  "M255 150 C 370 150, 390 68, 480 68",
  "M255 150 C 370 150, 390 232, 480 232",
  "M480 68 C 590 68, 580 150, 670 150",
  "M480 232 C 590 232, 580 150, 670 150",
  "M670 150 C 740 150, 750 150, 810 150",
];

const ICONS: Record<WorkflowStepKind, LucideIcon> = {
  input: LogIn,
  classifier: ShieldCheck,
  planner: Sparkles,
  agent: Bot,
  tool: Wrench,
  memory: Sparkles,
  validation: ShieldCheck,
  synthesis: Sparkles,
  output: Send,
};

export function OrchestrationCanvas() {
  return (
    <div className="bg-dotgrid overflow-x-auto rounded-xl border border-border/70">
      <div className="relative h-[300px] min-w-[880px]">
        <svg
          viewBox="0 0 880 300"
          className="absolute inset-0 h-full w-full"
          fill="none"
          aria-hidden
        >
          <defs>
            <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#cbd5e1" />
              <stop offset="100%" stopColor="#10b981" />
            </linearGradient>
            <marker
              id="arrow"
              viewBox="0 0 10 10"
              refX="8"
              refY="5"
              markerWidth="6"
              markerHeight="6"
              orient="auto-start-reverse"
            >
              <path d="M0 0 L10 5 L0 10 z" fill="#10b981" />
            </marker>
          </defs>
          {EDGES.map((d) => (
            <path
              key={d}
              d={d}
              stroke="url(#edge)"
              strokeWidth={2}
              markerEnd="url(#arrow)"
              strokeLinecap="round"
            />
          ))}
        </svg>

        {/* Marca central, sutil, atrás dos nós */}
        <LogoMark className="pointer-events-none absolute top-1/2 left-1/2 size-24 -translate-x-1/2 -translate-y-1/2 opacity-[0.06]" />

        {NODES.map((node) => {
          const Icon = ICONS[node.kind];
          return (
            <div
              key={node.id}
              className="absolute"
              style={{
                left: `${(node.x / 880) * 100}%`,
                top: `${(node.y / 300) * 100}%`,
                transform: "translate(-50%, -50%)",
              }}
            >
              <div
                className={
                  "flex items-center gap-2.5 rounded-xl border bg-card px-3 py-2.5 shadow-sm " +
                  (node.primary
                    ? "border-primary/40 ring-2 ring-primary/15"
                    : "border-border")
                }
              >
                <span
                  className={
                    "flex size-8 shrink-0 items-center justify-center rounded-lg " +
                    (node.primary
                      ? "bg-primary text-primary-foreground"
                      : "bg-accent text-accent-foreground")
                  }
                >
                  <Icon className="size-4" />
                </span>
                <div className="leading-tight">
                  <p className="text-sm font-medium text-foreground whitespace-nowrap">
                    {node.name}
                  </p>
                  {node.primary && (
                    <p className="text-xs text-muted-foreground">passo central</p>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
