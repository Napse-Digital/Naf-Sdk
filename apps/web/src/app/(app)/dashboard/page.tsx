// Visão geral (dashboard) do control plane Napse.
// Referências: .temp/tela.png e .temp/orquestracao.png. Dados de lib/mocks
// (tipados sobre os contratos). Linguagem Napse-facing; estados explícitos.
import Image from "next/image";
import {
  Activity,
  ArrowUpRight,
  Bot,
  CheckCircle2,
  ChevronRight,
  Clock,
  Gauge,
  Loader2,
  Plus,
  TrendingDown,
  TrendingUp,
  XCircle,
  type LucideIcon,
} from "lucide-react";

import { cn } from "@/lib/utils";
import {
  AGENTS,
  CONNECTORS,
  EXECUTIONS,
  IMPACT,
  KPIS,
  RUN_STATUS_LABEL,
} from "@/lib/mocks/dashboard";
import type {
  AgentStatus,
  ToolConnectorStatus,
  WorkflowRunStatus,
} from "@/lib/mocks/contracts";
import { Topbar } from "@/components/app-shell/topbar";
import { SoonButton } from "@/components/app-shell/soon-button";
import { OrchestrationCanvas } from "@/components/dashboard/orchestration-canvas";
import {
  Card,
  CardAction,
  CardContent,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export const metadata = { title: "Visão geral" };

const KPI_ICONS: Record<string, LucideIcon> = {
  agents: Bot,
  runs: Activity,
  success: CheckCircle2,
  latency: Gauge,
};

const RUN_STYLES: Record<WorkflowRunStatus, string> = {
  running: "bg-info/10 text-info",
  succeeded: "bg-success/10 text-success",
  blocked: "bg-warning/10 text-warning",
  failed: "bg-danger/10 text-danger",
  pending: "bg-muted text-muted-foreground",
  cancelled: "bg-muted text-muted-foreground",
};

const RUN_ICONS: Record<WorkflowRunStatus, LucideIcon> = {
  running: Loader2,
  succeeded: CheckCircle2,
  blocked: Clock,
  failed: XCircle,
  pending: Clock,
  cancelled: XCircle,
};

const AGENT_STYLES: Record<AgentStatus, { label: string; cls: string }> = {
  active: { label: "Ativo", cls: "bg-success/10 text-success" },
  blocked: { label: "Bloqueado", cls: "bg-warning/10 text-warning" },
  paused: { label: "Pausado", cls: "bg-muted text-muted-foreground" },
  draft: { label: "Rascunho", cls: "bg-muted text-muted-foreground" },
  archived: { label: "Arquivado", cls: "bg-muted text-muted-foreground" },
};

const CONNECTOR_STYLES: Record<ToolConnectorStatus, { label: string; dot: string }> = {
  connected: { label: "Conectado", dot: "bg-success" },
  available: { label: "Disponível", dot: "bg-muted-foreground/50" },
  degraded: { label: "Instável", dot: "bg-warning" },
  disabled: { label: "Desativado", dot: "bg-muted-foreground/40" },
  error: { label: "Erro", dot: "bg-danger" },
};

function initials(name: string) {
  return name
    .split(" ")
    .slice(0, 2)
    .map((w) => w[0])
    .join("")
    .toUpperCase();
}

export default function DashboardPage() {
  return (
    <>
      <Topbar
        title="Visão geral"
        description="Estado dos agentes, execuções e integrações em tempo real."
        actions={
          <SoonButton message="Criar orquestração — em breve" className="btn-glow">
            <Plus className="size-4" />
            <span className="hidden sm:inline">Criar orquestração</span>
          </SoonButton>
        }
      />

      <main className="flex-1 space-y-6 p-4 sm:p-6">
        {/* Hero */}
        <section className="grain glow-mint relative overflow-hidden rounded-2xl border border-border bg-card">
          <div className="bg-mesh pointer-events-none absolute inset-0" />
          <div className="relative z-10 flex flex-col gap-6 p-6 sm:flex-row sm:items-center sm:justify-between sm:p-8">
            <div className="max-w-xl">
              <span className="inline-flex items-center gap-1.5 rounded-full border border-primary/20 bg-accent px-3 py-1 text-xs font-medium text-accent-foreground">
                <span className="size-1.5 rounded-full bg-primary" />
                Operação em dia
              </span>
              <h2 className="mt-4 text-2xl font-bold tracking-tight text-foreground sm:text-3xl">
                Orqueste agentes inteligentes com{" "}
                <span className="text-gradient-brand">controle total</span>
              </h2>
              <p className="mt-3 text-sm text-muted-foreground sm:text-base">
                Acompanhe a saúde da operação, abra novas orquestrações e
                intervenha onde houver bloqueio — sem sair do painel.
              </p>
              <div className="mt-5 flex flex-wrap gap-3">
                <SoonButton message="Criar agente — em breve" className="btn-glow">
                  <Plus className="size-4" />
                  Criar agente
                </SoonButton>
                <SoonButton message="Tour da orquestração — em breve" variant="outline">
                  Ver orquestração
                  <ArrowUpRight className="size-4" />
                </SoonButton>
              </div>
            </div>
            <div className="relative mx-auto shrink-0">
              <div className="glow-mint absolute inset-0 rounded-full bg-accent/40 blur-2xl" />
              <Image
                src="/brand/agent.png"
                alt=""
                aria-hidden
                width={260}
                height={260}
                priority
                className="relative h-40 w-40 object-contain sm:h-56 sm:w-56"
              />
            </div>
          </div>
        </section>

        {/* KPIs */}
        <section className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          {KPIS.map((kpi) => {
            const Icon = KPI_ICONS[kpi.id] ?? Activity;
            const TrendIcon = kpi.trend === "down" ? TrendingDown : TrendingUp;
            return (
              <Card key={kpi.id}>
                <CardContent className="flex items-start justify-between">
                  <div>
                    <p className="text-sm text-muted-foreground">{kpi.label}</p>
                    <p className="mt-1 text-2xl font-semibold tracking-tight text-foreground">
                      {kpi.value}
                    </p>
                    <p
                      className={cn(
                        "mt-1 inline-flex items-center gap-1 text-xs font-medium",
                        kpi.positive ? "text-success" : "text-danger"
                      )}
                    >
                      <TrendIcon className="size-3.5" />
                      {kpi.delta}
                    </p>
                  </div>
                  <span className="flex size-10 items-center justify-center rounded-xl bg-accent text-accent-foreground">
                    <Icon className="size-5" />
                  </span>
                </CardContent>
              </Card>
            );
          })}
        </section>

        {/* Canvas de orquestração */}
        <Card>
          <CardHeader className="border-b">
            <CardTitle className="flex items-center gap-2">
              <span className="flex size-7 items-center justify-center rounded-lg bg-accent text-accent-foreground">
                <Activity className="size-4" />
              </span>
              Canvas de orquestração
            </CardTitle>
            <CardAction>
              <SoonButton
                message="Abrir editor de fluxos — em breve"
                variant="ghost"
                size="sm"
              >
                Abrir editor
                <ChevronRight className="size-4" />
              </SoonButton>
            </CardAction>
          </CardHeader>
          <CardContent>
            <OrchestrationCanvas />
          </CardContent>
        </Card>

        {/* Agentes + Execuções */}
        <section className="grid gap-4 lg:grid-cols-2">
          {/* Agentes ativos */}
          <Card>
            <CardHeader className="border-b">
              <CardTitle>Agentes ativos</CardTitle>
              <CardAction>
                <SoonButton message="Ver todos os agentes — em breve" variant="ghost" size="sm">
                  Ver todos
                  <ChevronRight className="size-4" />
                </SoonButton>
              </CardAction>
            </CardHeader>
            <CardContent className="divide-y divide-border/70">
              {AGENTS.map((agent) => {
                const s = AGENT_STYLES[agent.status];
                return (
                  <div key={agent.id} className="flex items-center gap-3 py-3 first:pt-0 last:pb-0">
                    <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-accent text-xs font-semibold text-accent-foreground">
                      {initials(agent.name)}
                    </span>
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-medium text-foreground">{agent.name}</p>
                      <p className="truncate text-xs text-muted-foreground">{agent.role}</p>
                    </div>
                    <div className="hidden text-right sm:block">
                      <p className="text-sm font-medium text-foreground">
                        {agent.runsToday.toLocaleString("pt-BR")}
                      </p>
                      <p className="text-xs text-muted-foreground">execuções hoje</p>
                    </div>
                    <span className={cn("rounded-full px-2 py-0.5 text-xs font-medium", s.cls)}>
                      {s.label}
                    </span>
                  </div>
                );
              })}
            </CardContent>
          </Card>

          {/* Execuções em tempo real */}
          <Card>
            <CardHeader className="border-b">
              <CardTitle className="flex items-center gap-2">
                Execuções em tempo real
                <span className="flex size-2 rounded-full bg-success" />
              </CardTitle>
              <CardAction>
                <SoonButton message="Ver logs — em breve" variant="ghost" size="sm">
                  Ver logs
                  <ChevronRight className="size-4" />
                </SoonButton>
              </CardAction>
            </CardHeader>
            <CardContent className="divide-y divide-border/70">
              {EXECUTIONS.map((run) => {
                const Icon = RUN_ICONS[run.status];
                return (
                  <div key={run.id} className="flex items-center gap-3 py-3 first:pt-0 last:pb-0">
                    <span
                      className={cn(
                        "flex size-8 shrink-0 items-center justify-center rounded-lg",
                        RUN_STYLES[run.status]
                      )}
                    >
                      <Icon className={cn("size-4", run.status === "running" && "animate-spin")} />
                    </span>
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-medium text-foreground">{run.label}</p>
                      <p className="truncate text-xs text-muted-foreground">{run.agentName}</p>
                    </div>
                    <div className="flex flex-col items-end gap-0.5">
                      <span className={cn("rounded-full px-2 py-0.5 text-xs font-medium", RUN_STYLES[run.status])}>
                        {RUN_STATUS_LABEL[run.status]}
                      </span>
                      <span className="text-xs text-muted-foreground">{run.durationLabel}</span>
                    </div>
                  </div>
                );
              })}
            </CardContent>
          </Card>
        </section>

        {/* Integrações conectadas */}
        <Card>
          <CardHeader className="border-b">
            <CardTitle>Integrações conectadas</CardTitle>
            <CardAction>
              <SoonButton message="Gerenciar integrações — em breve" variant="ghost" size="sm">
                Gerenciar
                <ChevronRight className="size-4" />
              </SoonButton>
            </CardAction>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
              {CONNECTORS.map((conn) => {
                const s = CONNECTOR_STYLES[conn.status];
                return (
                  <div
                    key={conn.id}
                    className="flex items-center gap-2.5 rounded-xl border border-border bg-background/60 px-3 py-2.5"
                  >
                    <span className="flex size-9 shrink-0 items-center justify-center rounded-lg bg-accent text-xs font-semibold text-accent-foreground">
                      {conn.short}
                    </span>
                    <div className="min-w-0">
                      <p className="truncate text-sm font-medium text-foreground">{conn.name}</p>
                      <p className="flex items-center gap-1 text-xs text-muted-foreground">
                        <span className={cn("size-1.5 rounded-full", s.dot)} />
                        {s.label}
                      </p>
                    </div>
                  </div>
                );
              })}
            </div>
          </CardContent>
        </Card>

        {/* Banda de impacto */}
        <section className="grid grid-cols-2 gap-4 rounded-2xl border border-border bg-card p-6 lg:grid-cols-4">
          {IMPACT.map((stat) => (
            <div key={stat.id} className="text-center">
              <p className="text-3xl font-bold tracking-tight text-gradient-brand">{stat.value}</p>
              <p className="mt-1 text-xs text-muted-foreground sm:text-sm">{stat.label}</p>
            </div>
          ))}
        </section>
      </main>
    </>
  );
}
