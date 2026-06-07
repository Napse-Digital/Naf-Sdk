"use client";

// Visão de Memória: KPIs + arquitetura de memória (grafo radial dos 4 stores) +
// memórias recentes (tabela com busca e filtro de escopo) + políticas de retenção
// e eventos de memória. Seleção (store ou item) abre detalhe em coluna fixa (xl+)
// ou Sheet (telas menores). Dados de lib/mocks/memory (tipados sobre o contrato).
import { useEffect, useMemo, useState } from "react";
import {
  Boxes,
  Brain,
  Building2,
  Cpu,
  Database,
  Search,
  SearchX,
  ChevronRight,
  type LucideIcon,
} from "lucide-react";

import { cn } from "@/lib/utils";
import {
  MEMORY_BACKENDS,
  MEMORY_EVENT_META,
  MEMORY_EVENTS,
  MEMORY_ITEMS,
  MEMORY_KPIS,
  MEMORY_SCOPE_META,
  RETENTION_POLICIES,
} from "@/lib/mocks/memory";
import type { MemoryScope } from "@/lib/mocks/contracts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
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
import { MemoryArchitecture } from "./memory-architecture";
import { MemoryDetail } from "./memory-detail";

const SCOPE_TONE: Record<string, string> = {
  info: "bg-info/10 text-info",
  muted: "bg-muted text-muted-foreground",
};

const EVENT_TONE: Record<string, string> = {
  success: "bg-success/10 text-success",
  info: "bg-info/10 text-info",
  muted: "bg-muted text-muted-foreground",
};

type ScopeFilter = "all" | MemoryScope;

const SCOPE_FILTERS: { key: ScopeFilter; label: string }[] = [
  { key: "all", label: "Todas" },
  { key: "tenant", label: "Tenant" },
  { key: "system", label: "Sistema" },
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

export function MemoryView() {
  // Seleção mutuamente exclusiva: um item OU um backend.
  const [selectedItemId, setSelectedItemId] = useState<string | null>(null);
  const [selectedBackendId, setSelectedBackendId] = useState<string | null>(
    null
  );
  const [query, setQuery] = useState("");
  const [scope, setScope] = useState<ScopeFilter>("all");
  // Em xl+ o detalhe é coluna fixa; abaixo disso, abre num Sheet (matchMedia).
  const [isWide, setIsWide] = useState(false);

  useEffect(() => {
    const mql = window.matchMedia("(min-width: 1280px)");
    const update = () => setIsWide(mql.matches);
    update();
    mql.addEventListener("change", update);
    return () => mql.removeEventListener("change", update);
  }, []);

  const counts = useMemo(() => {
    const c: Record<ScopeFilter, number> = {
      all: MEMORY_ITEMS.length,
      tenant: 0,
      system: 0,
    };
    for (const item of MEMORY_ITEMS) c[item.scope] += 1;
    return c;
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return MEMORY_ITEMS.filter((item) => {
      const byScope = scope === "all" || item.scope === scope;
      const byQuery =
        q === "" ||
        item.content.toLowerCase().includes(q) ||
        item.source.toLowerCase().includes(q);
      return byScope && byQuery;
    });
  }, [query, scope]);

  const selectedItem = useMemo(
    () => MEMORY_ITEMS.find((m) => m.id === selectedItemId) ?? null,
    [selectedItemId]
  );
  const selectedBackend = useMemo(
    () => MEMORY_BACKENDS.find((b) => b.id === selectedBackendId) ?? null,
    [selectedBackendId]
  );

  const hasSelection = !!selectedItem || !!selectedBackend;

  function selectItem(id: string) {
    setSelectedBackendId(null);
    setSelectedItemId(id);
  }
  function selectBackend(id: string) {
    setSelectedItemId(null);
    setSelectedBackendId(id);
  }
  function clearSelection() {
    setSelectedItemId(null);
    setSelectedBackendId(null);
  }

  return (
    <div className="flex gap-6">
      {/* Coluna principal */}
      <div className="min-w-0 flex-1 space-y-6">
        {/* KPIs */}
        <section className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <KpiCard
            icon={Brain}
            label="Total de memórias"
            value={MEMORY_KPIS.total.toLocaleString("pt-BR")}
            tone="bg-accent text-accent-foreground"
          />
          <KpiCard
            icon={Building2}
            label="Memórias de tenant"
            value={MEMORY_KPIS.tenant.toLocaleString("pt-BR")}
            tone="bg-info/10 text-info"
          />
          <KpiCard
            icon={Cpu}
            label="Memórias de sistema"
            value={MEMORY_KPIS.system.toLocaleString("pt-BR")}
            tone="bg-success/10 text-success"
          />
          <KpiCard
            icon={Boxes}
            label="Fontes ativas"
            value={MEMORY_KPIS.sources}
            tone="bg-warning/10 text-warning"
          />
        </section>

        {/* Arquitetura de memória (grafo radial) */}
        <MemoryArchitecture
          backends={MEMORY_BACKENDS}
          selectedId={selectedBackendId}
          onSelect={selectBackend}
        />

        {/* Memórias recentes */}
        <Card className="py-0">
          <div className="flex flex-col gap-3 px-4 pt-4 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-base font-semibold text-foreground">
                Memórias recentes
              </h2>
            </div>
            <div className="relative w-full sm:w-64">
              <Search className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                type="search"
                placeholder="Buscar por conteúdo ou fonte…"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                className="h-9 pl-9"
              />
            </div>
          </div>

          {/* Filtro por escopo */}
          <div className="flex flex-wrap gap-2 px-4 pt-3">
            {SCOPE_FILTERS.map((f) => (
              <button
                key={f.key}
                type="button"
                onClick={() => setScope(f.key)}
                className={cn(
                  "inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-sm font-medium transition-colors",
                  scope === f.key
                    ? "border-primary/30 bg-accent text-accent-foreground"
                    : "border-border bg-card text-muted-foreground hover:text-foreground"
                )}
              >
                {f.label}
                <span className="text-xs opacity-70">{counts[f.key]}</span>
              </button>
            ))}
          </div>

          {filtered.length === 0 ? (
            <div className="flex flex-col items-center gap-2 px-4 py-16 text-center">
              <SearchX className="size-7 text-muted-foreground" />
              <p className="text-sm text-muted-foreground">
                Nenhuma memória corresponde aos filtros.
              </p>
            </div>
          ) : (
            <div className="mt-3">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="px-4">Conteúdo</TableHead>
                    <TableHead>Escopo</TableHead>
                    <TableHead className="hidden md:table-cell">Fonte</TableHead>
                    <TableHead className="hidden text-right sm:table-cell">
                      Criada em
                    </TableHead>
                    <TableHead className="px-4" aria-label="Abrir" />
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filtered.map((item) => {
                    const scopeMeta = MEMORY_SCOPE_META[item.scope];
                    return (
                      <TableRow
                        key={item.id}
                        className="cursor-pointer"
                        onClick={() => selectItem(item.id)}
                      >
                        <TableCell className="px-4">
                          <p className="max-w-md truncate font-medium text-foreground">
                            {item.content}
                          </p>
                        </TableCell>
                        <TableCell>
                          <span
                            className={cn(
                              "rounded-full px-2 py-0.5 text-xs font-medium",
                              SCOPE_TONE[scopeMeta.tone]
                            )}
                          >
                            {scopeMeta.label}
                          </span>
                        </TableCell>
                        <TableCell className="hidden text-muted-foreground md:table-cell">
                          {item.source}
                        </TableCell>
                        <TableCell className="hidden text-right tabular-nums text-muted-foreground sm:table-cell">
                          {formatTimestamp(item.createdAt)}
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

        {/* Políticas de retenção + Eventos de memória */}
        <section className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* Políticas de retenção */}
          <Card>
            <CardHeader>
              <CardTitle>Políticas de retenção</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {RETENTION_POLICIES.map((policy) => {
                const scopeMeta = MEMORY_SCOPE_META[policy.scope];
                return (
                  <div
                    key={policy.id}
                    className="flex items-center justify-between gap-3 rounded-lg border border-border bg-card px-3 py-2.5"
                  >
                    <div className="flex min-w-0 items-center gap-2.5">
                      <span className="flex size-8 shrink-0 items-center justify-center rounded-lg bg-accent text-accent-foreground">
                        <Database className="size-4" />
                      </span>
                      <div className="min-w-0">
                        <p className="truncate text-sm font-medium text-foreground">
                          {policy.label}
                        </p>
                        <p className="truncate text-xs text-muted-foreground">
                          {policy.store}
                        </p>
                      </div>
                    </div>
                    <div className="flex shrink-0 items-center gap-2">
                      <span
                        className={cn(
                          "rounded-full px-2 py-0.5 text-xs font-medium",
                          SCOPE_TONE[scopeMeta.tone]
                        )}
                      >
                        {scopeMeta.label}
                      </span>
                      <span className="rounded-full border border-border px-2 py-0.5 text-xs text-muted-foreground">
                        {policy.window}
                      </span>
                    </div>
                  </div>
                );
              })}
            </CardContent>
          </Card>

          {/* Eventos de memória */}
          <Card>
            <CardHeader>
              <CardTitle>Eventos de memória</CardTitle>
            </CardHeader>
            <CardContent className="space-y-2">
              {MEMORY_EVENTS.map((event) => {
                const meta = MEMORY_EVENT_META[event.kind];
                return (
                  <div
                    key={event.id}
                    className="flex items-start justify-between gap-3 rounded-lg border border-border bg-card px-3 py-2.5"
                  >
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <span
                          className={cn(
                            "rounded-full px-2 py-0.5 text-xs font-medium",
                            EVENT_TONE[meta.tone]
                          )}
                        >
                          {meta.label}
                        </span>
                        <span className="text-xs text-muted-foreground">
                          {event.store}
                        </span>
                      </div>
                      <p className="mt-1 text-sm text-foreground">
                        {event.message}
                      </p>
                    </div>
                    <span className="shrink-0 text-xs tabular-nums text-muted-foreground">
                      {formatTimestamp(event.createdAt)}
                    </span>
                  </div>
                );
              })}
            </CardContent>
          </Card>
        </section>
      </div>

      {/* Detalhe — coluna fixa em xl+ */}
      <aside className="hidden w-80 shrink-0 xl:flex">
        <Card className="h-fit w-full overflow-hidden py-0">
          {hasSelection ? (
            <MemoryDetail item={selectedItem} backend={selectedBackend} />
          ) : (
            <div className="flex flex-col items-center gap-2 px-4 py-16 text-center">
              <Brain className="size-7 text-muted-foreground" />
              <p className="text-sm font-medium text-foreground">
                Detalhes da memória
              </p>
              <p className="text-sm text-muted-foreground">
                Selecione um store na arquitetura ou uma memória na lista.
              </p>
            </div>
          )}
        </Card>
      </aside>

      {/* Detalhe — Sheet em telas menores que xl */}
      <Sheet
        open={hasSelection && !isWide}
        onOpenChange={(open) => !open && clearSelection()}
      >
        <SheetContent side="right" className="w-full gap-0 p-0 sm:max-w-md">
          <SheetTitle className="sr-only">Detalhe da memória</SheetTitle>
          {hasSelection && (
            <MemoryDetail item={selectedItem} backend={selectedBackend} />
          )}
        </SheetContent>
      </Sheet>
    </div>
  );
}
