"use client";

// Nó customizado do canvas de Fluxos (React Flow). Card branco rounded-xl com
// chip de ícone verde por kind, título + sublabel (rótulo do kind). Nó
// selecionado recebe anel verde. Handles de entrada/saída para as arestas
// derivadas do padrão. Motivo node-graph da marca (DESIGN.md §7).
import { memo } from "react";
import { Handle, Position, type NodeProps, type Node } from "@xyflow/react";
import {
  Bot,
  Database,
  GitMerge,
  LogIn,
  Send,
  ShieldCheck,
  Sparkles,
  Wrench,
  type LucideIcon,
} from "lucide-react";

import { cn } from "@/lib/utils";
import type { WorkflowStepKind } from "@/lib/mocks/contracts";
import { STEP_KIND_META, type FlowNodeData } from "@/lib/mocks/workflows";

const KIND_ICONS: Record<WorkflowStepKind, LucideIcon> = {
  input: LogIn,
  classifier: ShieldCheck,
  planner: Sparkles,
  agent: Bot,
  tool: Wrench,
  memory: Database,
  validation: ShieldCheck,
  synthesis: GitMerge,
  output: Send,
};

function FlowNodeImpl({ data, selected }: NodeProps<Node<FlowNodeData>>) {
  const Icon = KIND_ICONS[data.kind];
  const kindLabel = STEP_KIND_META[data.kind].label;

  return (
    <div
      className={cn(
        "flex w-[200px] items-center gap-2.5 rounded-xl border bg-card px-3 py-2.5 shadow-sm transition-colors",
        selected
          ? "border-primary/50 ring-2 ring-primary/25"
          : "border-border hover:border-primary/30"
      )}
    >
      <Handle
        type="target"
        position={Position.Left}
        className="!size-2 !border-2 !border-background !bg-primary/60"
      />
      <span
        className={cn(
          "flex size-8 shrink-0 items-center justify-center rounded-lg",
          selected
            ? "bg-primary text-primary-foreground"
            : "bg-accent text-accent-foreground"
        )}
      >
        <Icon className="size-4" aria-hidden />
      </span>
      <div className="min-w-0 leading-tight">
        <p className="truncate text-sm font-medium text-foreground">
          {data.label}
        </p>
        <p className="truncate text-xs text-muted-foreground">{kindLabel}</p>
      </div>
      <Handle
        type="source"
        position={Position.Right}
        className="!size-2 !border-2 !border-background !bg-primary/60"
      />
    </div>
  );
}

export const FlowNode = memo(FlowNodeImpl);
