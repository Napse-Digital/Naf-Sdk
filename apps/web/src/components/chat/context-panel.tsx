// Painel de contexto do Chat (/chat): card do agente, Memória/Contexto, Integrações
// (reusa CONNECTORS) e Ações em execução. Reutilizável como coluna fixa (xl+) e
// dentro do Sheet em telas menores. Presentacional. Napse-facing.
import { Bot, Loader2 } from "lucide-react";

import { cn } from "@/lib/utils";
import { CONNECTORS } from "@/lib/mocks/dashboard";
import type { ToolConnectorStatus } from "@/lib/mocks/contracts";
import { AGENTS } from "@/lib/mocks/agents";
import { CONTEXT_ITEMS, RUNNING_ACTIONS, type RunningAction } from "@/lib/mocks/chat";
import { SoonButton } from "@/components/app-shell/soon-button";
import { Separator } from "@/components/ui/separator";

// Agente em foco no chat (reusa o primeiro de AGENTS — Agente Generalista).
const AGENT = AGENTS[0];

// Tom do "dot" de status da integração (mesma convenção das demais páginas).
const CONNECTOR_DOT: Record<ToolConnectorStatus, string> = {
  connected: "bg-success",
  available: "bg-muted-foreground/40",
  degraded: "bg-warning",
  disabled: "bg-muted-foreground/40",
  error: "bg-danger",
};

const CONNECTOR_LABEL: Record<ToolConnectorStatus, string> = {
  connected: "Conectado",
  available: "Disponível",
  degraded: "Degradado",
  disabled: "Desativado",
  error: "Erro",
};

const ACTION_META: Record<RunningAction["status"], { dot: string; label: string }> = {
  running: { dot: "bg-primary", label: "Em execução" },
  queued: { dot: "bg-muted-foreground/40", label: "Na fila" },
  done: { dot: "bg-success", label: "Concluída" },
};

function SectionTitle({ children }: { children: React.ReactNode }) {
  return (
    <p className="text-xs font-semibold tracking-tight text-muted-foreground uppercase">
      {children}
    </p>
  );
}

export function ContextPanel() {
  return (
    <div className="flex h-full flex-col gap-5 overflow-y-auto p-4">
      {/* Card do agente */}
      <div className="rounded-xl border border-border bg-card p-4">
        <div className="flex items-center gap-3">
          <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-accent text-accent-foreground">
            <Bot className="size-5" />
          </span>
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold text-foreground">{AGENT.name}</p>
            <p className="truncate text-xs text-muted-foreground">{AGENT.role}</p>
          </div>
        </div>
        <div className="mt-3">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-success/10 px-2 py-0.5 text-xs font-medium text-success">
            <span className="size-1.5 rounded-full bg-success" />
            Online
          </span>
        </div>
      </div>

      <Separator />

      {/* Memória / Contexto */}
      <section className="space-y-3">
        <SectionTitle>Memória / Contexto</SectionTitle>
        <ul className="space-y-2.5">
          {CONTEXT_ITEMS.map((item) => (
            <li key={item.id} className="flex items-start justify-between gap-3">
              <div className="min-w-0">
                <p className="text-sm font-medium text-foreground">{item.value}</p>
                <p className="truncate text-xs text-muted-foreground">{item.label}</p>
              </div>
              <span className="shrink-0 rounded-full bg-muted px-2 py-0.5 text-[10px] font-medium text-muted-foreground">
                {item.source}
              </span>
            </li>
          ))}
        </ul>
        <SoonButton
          message="Contexto completo — em breve"
          variant="outline"
          size="sm"
          className="w-full"
        >
          Ver contexto completo
        </SoonButton>
      </section>

      <Separator />

      {/* Integrações */}
      <section className="space-y-3">
        <SectionTitle>Integrações</SectionTitle>
        <ul className="space-y-2">
          {CONNECTORS.map((conn) => (
            <li key={conn.id} className="flex items-center justify-between gap-3">
              <div className="flex min-w-0 items-center gap-2.5">
                <span className="flex size-7 shrink-0 items-center justify-center rounded-lg bg-muted text-[10px] font-semibold text-muted-foreground">
                  {conn.short}
                </span>
                <span className="truncate text-sm text-foreground">{conn.name}</span>
              </div>
              <span className="flex shrink-0 items-center gap-1.5 text-xs text-muted-foreground">
                <span className={cn("size-1.5 rounded-full", CONNECTOR_DOT[conn.status])} />
                {CONNECTOR_LABEL[conn.status]}
              </span>
            </li>
          ))}
        </ul>
      </section>

      <Separator />

      {/* Ações em execução */}
      <section className="space-y-3">
        <SectionTitle>Ações em execução</SectionTitle>
        <ul className="space-y-2">
          {RUNNING_ACTIONS.map((action) => {
            const meta = ACTION_META[action.status];
            return (
              <li
                key={action.id}
                className="flex items-center justify-between gap-3 rounded-lg border border-border bg-card px-3 py-2"
              >
                <div className="flex min-w-0 items-center gap-2">
                  {action.status === "running" && (
                    <Loader2 className="size-3.5 shrink-0 animate-spin text-primary" />
                  )}
                  <span className="truncate text-sm text-foreground">{action.label}</span>
                </div>
                <span className="flex shrink-0 items-center gap-1.5 text-xs text-muted-foreground">
                  <span className={cn("size-1.5 rounded-full", meta.dot)} />
                  {meta.label}
                </span>
              </li>
            );
          })}
        </ul>
      </section>
    </div>
  );
}
