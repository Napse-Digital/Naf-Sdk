"use client";

// Visão de Logs / Auditoria: KPIs + busca (mensagem/assunto) + chips de filtro por
// EventType (com contagem) + tabela de eventos. Clique na linha seleciona o evento;
// o detalhe abre em coluna fixa (xl+) ou num Sheet (telas menores, via matchMedia).
// Dados de lib/mocks/logs (espelham GET /events — Event canônico).
import { useEffect, useMemo, useState } from "react";
import {
  ChevronRight,
  ScrollText,
  Search,
  SearchX,
  ShieldCheck,
  FlaskConical,
  GitPullRequestArrow,
  type LucideIcon,
} from "lucide-react";

import { cn } from "@/lib/utils";
import { EVENTS, EVENT_TYPE_META, LOG_KPIS } from "@/lib/mocks/logs";
import type { EventType } from "@/lib/mocks/contracts";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Sheet, SheetContent, SheetTitle } from "@/components/ui/sheet";
import { EventDetail } from "./event-detail";

const TYPE_TONE: Record<string, string> = {
  success: "bg-success/10 text-success",
  info: "bg-info/10 text-info",
  warning: "bg-warning/10 text-warning",
  danger: "bg-danger/10 text-danger",
  muted: "bg-muted text-muted-foreground",
  primary: "bg-accent text-accent-foreground",
};

type TypeFilter = "all" | EventType;

// Ordem canônica dos EventType para os chips (apenas os presentes são exibidos).
const TYPE_ORDER: EventType[] = [
  "agent",
  "workflow",
  "tool_call",
  "memory",
  "gate",
  "eval",
  "checkpoint",
  "audit",
];

// Formata createdAt com timeZone São Paulo para evitar mismatch SSR/CSR.
function formatTimestamp(iso: string): string {
  return new Date(iso).toLocaleString("pt-BR", {
    timeZone: "America/Sao_Paulo",
    day: "2-digit",
    month: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function KpiCard({
  icon: Icon,
  label,
  value,
  tone,
}: {
  icon: LucideIcon;
  label: string;
  value: string | number;
  tone: string;
}) {
  return (
    <Card>
      <CardContent className="flex items-center justify-between">
        <div>
          <p className="text-sm text-muted-foreground">{label}</p>
          <p className="mt-1 text-2xl font-semibold tracking-tight text-foreground">
            {value}
          </p>
        </div>
        <span
          className={cn(
            "flex size-10 items-center justify-center rounded-xl",
            tone
          )}
        >
          <Icon className="size-5" />
        </span>
      </CardContent>
    </Card>
  );
}

export function LogsView() {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState<TypeFilter>("all");
  // Em xl+ o detalhe é coluna fixa; abaixo disso, abre num Sheet (matchMedia).
  const [isWide, setIsWide] = useState(false);

  useEffect(() => {
    const mql = window.matchMedia("(min-width: 1280px)");
    const update = () => setIsWide(mql.matches);
    update();
    mql.addEventListener("change", update);
    return () => mql.removeEventListener("change", update);
  }, []);

  // Contagem por tipo (para os chips). Só geramos chips dos tipos presentes.
  const typeCounts = useMemo(() => {
    const c = {} as Record<EventType, number>;
    for (const e of EVENTS) c[e.eventType] = (c[e.eventType] ?? 0) + 1;
    return c;
  }, []);

  const chips = useMemo(() => {
    const present = TYPE_ORDER.filter((t) => (typeCounts[t] ?? 0) > 0);
    return [
      { key: "all" as TypeFilter, label: "Todos", count: EVENTS.length },
      ...present.map((t) => ({
        key: t as TypeFilter,
        label: EVENT_TYPE_META[t].label,
        count: typeCounts[t],
      })),
    ];
  }, [typeCounts]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return EVENTS.filter((e) => {
      const byType = filter === "all" || e.eventType === filter;
      const byQuery =
        q === "" ||
        e.message.toLowerCase().includes(q) ||
        e.subjectId.toLowerCase().includes(q);
      return byType && byQuery;
    });
  }, [query, filter]);

  const selected = useMemo(
    () => EVENTS.find((e) => e.id === selectedId) ?? null,
    [selectedId]
  );

  return (
    <div className="flex gap-6">
      {/* Coluna principal */}
      <div className="min-w-0 flex-1 space-y-6">
        {/* KPIs */}
        <section className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <KpiCard
            icon={ScrollText}
            label="Total de eventos"
            value={LOG_KPIS.total.toLocaleString("pt-BR")}
            tone="bg-accent text-accent-foreground"
          />
          <KpiCard
            icon={ShieldCheck}
            label="Eventos de auditoria"
            value={LOG_KPIS.audit}
            tone="bg-muted text-muted-foreground"
          />
          <KpiCard
            icon={FlaskConical}
            label="Eventos de eval"
            value={LOG_KPIS.evals}
            tone="bg-info/10 text-info"
          />
          <KpiCard
            icon={GitPullRequestArrow}
            label="Eventos de gate"
            value={LOG_KPIS.gates}
            tone="bg-warning/10 text-warning"
          />
        </section>

        {/* Eventos */}
        <Card className="py-0">
          <div className="flex flex-col gap-3 px-4 pt-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-base font-semibold text-foreground">
                Eventos do control plane
              </h2>
            </div>
            <div className="relative w-full sm:w-64">
              <Search className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                type="search"
                placeholder="Buscar por mensagem ou assunto…"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                className="h-9 pl-9"
              />
            </div>
          </div>

          {/* Filtro por tipo de evento */}
          <div className="flex flex-wrap gap-2 px-4 pt-3">
            {chips.map((c) => (
              <button
                key={c.key}
                type="button"
                onClick={() => setFilter(c.key)}
                className={cn(
                  "inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-sm font-medium transition-colors",
                  filter === c.key
                    ? "border-primary/30 bg-accent text-accent-foreground"
                    : "border-border bg-card text-muted-foreground hover:text-foreground"
                )}
              >
                {c.label}
                <span className="text-xs opacity-70">{c.count}</span>
              </button>
            ))}
          </div>

          {filtered.length === 0 ? (
            <div className="flex flex-col items-center gap-2 px-4 py-16 text-center">
              <SearchX className="size-7 text-muted-foreground" />
              <p className="text-sm text-muted-foreground">
                Nenhum evento corresponde aos filtros.
              </p>
            </div>
          ) : (
            <div className="mt-3">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="px-4">Tipo</TableHead>
                    <TableHead>Assunto</TableHead>
                    <TableHead className="hidden md:table-cell">
                      Mensagem
                    </TableHead>
                    <TableHead className="hidden lg:table-cell">
                      Correlação
                    </TableHead>
                    <TableHead className="hidden text-right sm:table-cell">
                      Criado em
                    </TableHead>
                    <TableHead className="px-4" aria-label="Abrir" />
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filtered.map((event) => {
                    const meta = EVENT_TYPE_META[event.eventType];
                    return (
                      <TableRow
                        key={event.id}
                        className="cursor-pointer"
                        onClick={() => setSelectedId(event.id)}
                      >
                        <TableCell className="px-4">
                          <span
                            className={cn(
                              "rounded-full px-2 py-0.5 text-xs font-medium",
                              TYPE_TONE[meta.tone]
                            )}
                          >
                            {meta.label}
                          </span>
                        </TableCell>
                        <TableCell className="font-medium text-foreground">
                          {event.subjectId}
                        </TableCell>
                        <TableCell className="hidden text-muted-foreground md:table-cell">
                          <p className="max-w-md truncate">{event.message}</p>
                        </TableCell>
                        <TableCell className="hidden lg:table-cell">
                          <p className="max-w-[12rem] truncate text-muted-foreground">
                            {event.correlationId ?? "—"}
                          </p>
                        </TableCell>
                        <TableCell className="hidden text-right tabular-nums text-muted-foreground sm:table-cell">
                          {formatTimestamp(event.createdAt)}
                        </TableCell>
                        <TableCell className="px-4 text-right">
                          <ChevronRight className="inline size-4 text-muted-foreground" />
                        </TableCell>
                      </TableRow>
                    );
                  })}
                </TableBody>
              </Table>
            </div>
          )}
        </Card>
      </div>

      {/* Detalhe — coluna fixa em xl+ */}
      <aside className="hidden w-80 shrink-0 xl:flex">
        <Card className="h-fit w-full overflow-hidden py-0">
          <EventDetail event={selected} />
        </Card>
      </aside>

      {/* Detalhe — Sheet em telas menores que xl */}
      <Sheet
        open={!!selected && !isWide}
        onOpenChange={(open) => !open && setSelectedId(null)}
      >
        <SheetContent side="right" className="w-full gap-0 p-0 sm:max-w-md">
          <SheetTitle className="sr-only">Detalhe do evento</SheetTitle>
          {selected && <EventDetail event={selected} />}
        </SheetContent>
      </Sheet>
    </div>
  );
}
