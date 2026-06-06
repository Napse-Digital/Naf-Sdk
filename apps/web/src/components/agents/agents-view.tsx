"use client";

// Visão de Agentes: KPIs + filtro por estado de eval + tabela; clique na linha
// abre o detalhe do agente num Sheet lateral. Dados de lib/mocks/agents (tipados).
import { useMemo, useState } from "react";
import {
  AlertTriangle,
  Bot,
  ChevronRight,
  FlaskConical,
  Users,
  XCircle,
  type LucideIcon,
} from "lucide-react";

import { cn } from "@/lib/utils";
import {
  AGENT_STATUS_META,
  AGENTS,
  agentKpis,
  type AgentDetailRow,
  type EvalDisplayState,
} from "@/lib/mocks/agents";
import { Card, CardContent } from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Sheet, SheetContent, SheetTitle } from "@/components/ui/sheet";
import { EvalBadge } from "./eval-badge";
import { AgentDetail } from "./agent-detail";

const STATUS_TONE: Record<string, string> = {
  success: "bg-success/10 text-success",
  warning: "bg-warning/10 text-warning",
  muted: "bg-muted text-muted-foreground",
};

type FilterKey = "all" | EvalDisplayState;

const FILTERS: { key: FilterKey; label: string }[] = [
  { key: "all", label: "Todos" },
  { key: "pass", label: "PASS" },
  { key: "blocked", label: "BLOCKED" },
  { key: "missing_baseline", label: "Sem baseline" },
  { key: "missing_manifest", label: "Sem manifesto" },
];

function KpiCard({
  icon: Icon,
  label,
  value,
  tone,
}: {
  icon: LucideIcon;
  label: string;
  value: number;
  tone: string;
}) {
  return (
    <Card>
      <CardContent className="flex items-center justify-between">
        <div>
          <p className="text-sm text-muted-foreground">{label}</p>
          <p className="mt-1 text-2xl font-semibold tracking-tight text-foreground">{value}</p>
        </div>
        <span className={cn("flex size-10 items-center justify-center rounded-xl", tone)}>
          <Icon className="size-5" />
        </span>
      </CardContent>
    </Card>
  );
}

export function AgentsView() {
  const [filter, setFilter] = useState<FilterKey>("all");
  const [selected, setSelected] = useState<AgentDetailRow | null>(null);

  const kpis = useMemo(() => agentKpis(AGENTS), []);
  const counts = useMemo(() => {
    const c: Record<FilterKey, number> = {
      all: AGENTS.length,
      pass: 0,
      blocked: 0,
      missing_baseline: 0,
      missing_manifest: 0,
    };
    for (const a of AGENTS) c[a.evalState] += 1;
    return c;
  }, []);

  const rows = useMemo(
    () => (filter === "all" ? AGENTS : AGENTS.filter((a) => a.evalState === filter)),
    [filter]
  );

  return (
    <div className="space-y-6">
      {/* KPIs */}
      <section className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <KpiCard icon={Bot} label="Agentes ativos" value={kpis.active} tone="bg-accent text-accent-foreground" />
        <KpiCard icon={AlertTriangle} label="Bloqueados por eval" value={kpis.blockedByEval} tone="bg-warning/10 text-warning" />
        <KpiCard icon={FlaskConical} label="Em teste" value={kpis.inTest} tone="bg-info/10 text-info" />
        <KpiCard icon={XCircle} label="Falhas recentes" value={kpis.recentFailures} tone="bg-danger/10 text-danger" />
      </section>

      {/* Filtro por estado de eval */}
      <div className="flex flex-wrap gap-2">
        {FILTERS.map((f) => (
          <button
            key={f.key}
            type="button"
            onClick={() => setFilter(f.key)}
            className={cn(
              "inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-sm font-medium transition-colors",
              filter === f.key
                ? "border-primary/30 bg-accent text-accent-foreground"
                : "border-border bg-card text-muted-foreground hover:text-foreground"
            )}
          >
            {f.label}
            <span className="text-xs opacity-70">{counts[f.key]}</span>
          </button>
        ))}
      </div>

      {/* Tabela */}
      <Card className="py-0">
        {rows.length === 0 ? (
          <div className="flex flex-col items-center gap-2 px-4 py-16 text-center">
            <Users className="size-7 text-muted-foreground" />
            <p className="text-sm text-muted-foreground">Nenhum agente neste filtro.</p>
          </div>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="px-4">Agente</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Eval</TableHead>
                <TableHead className="hidden md:table-cell">Workflow</TableHead>
                <TableHead className="hidden text-right sm:table-cell">Execuções</TableHead>
                <TableHead className="hidden text-right sm:table-cell">Sucesso</TableHead>
                <TableHead className="px-4" aria-label="Abrir" />
              </TableRow>
            </TableHeader>
            <TableBody>
              {rows.map((agent) => {
                const status = AGENT_STATUS_META[agent.status];
                return (
                  <TableRow
                    key={agent.id}
                    className="cursor-pointer"
                    onClick={() => setSelected(agent)}
                  >
                    <TableCell className="px-4">
                      <div className="flex items-center gap-3">
                        <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-accent text-xs font-semibold text-accent-foreground">
                          {agent.name.split(" ").slice(0, 2).map((w) => w[0]).join("").toUpperCase()}
                        </span>
                        <div className="min-w-0">
                          <p className="truncate font-medium text-foreground">{agent.name}</p>
                          <p className="truncate text-xs text-muted-foreground">{agent.role}</p>
                        </div>
                      </div>
                    </TableCell>
                    <TableCell>
                      <span className={cn("rounded-full px-2 py-0.5 text-xs font-medium", STATUS_TONE[status.tone])}>
                        {status.label}
                      </span>
                    </TableCell>
                    <TableCell>
                      <EvalBadge state={agent.evalState} />
                    </TableCell>
                    <TableCell className="hidden text-muted-foreground md:table-cell">
                      {agent.workflow?.name ?? "—"}
                    </TableCell>
                    <TableCell className="hidden text-right tabular-nums sm:table-cell">
                      {agent.runsToday > 0 ? agent.runsToday.toLocaleString("pt-BR") : "—"}
                    </TableCell>
                    <TableCell className="hidden text-right tabular-nums sm:table-cell">
                      {agent.runsToday > 0 ? `${(agent.successRate * 100).toFixed(1)}%` : "—"}
                    </TableCell>
                    <TableCell className="px-4 text-right">
                      <ChevronRight className="inline size-4 text-muted-foreground" />
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        )}
      </Card>

      {/* Detalhe */}
      <Sheet open={!!selected} onOpenChange={(open) => !open && setSelected(null)}>
        <SheetContent side="right" className="w-full gap-0 p-0 sm:max-w-lg">
          <SheetTitle className="sr-only">Detalhe do agente</SheetTitle>
          {selected && <AgentDetail agent={selected} />}
        </SheetContent>
      </Sheet>
    </div>
  );
}
