"use client";

// Visão de Integrações: KPIs + grafo radial do ecossistema + biblioteca (busca +
// filtro de categoria + grade de cards). Seleção abre detalhe em coluna fixa (xl+)
// ou Sheet (telas menores). Dados de lib/mocks/integrations (tipados sobre o contrato).
import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  CheckCircle2,
  PlugZap,
  Search,
  SearchX,
  XCircle,
  type LucideIcon,
} from "lucide-react";

import { cn } from "@/lib/utils";
import {
  CATEGORY_META,
  CONNECTORS,
  INTEGRATION_KPIS,
  STATUS_META,
  type ConnectorCategory,
  type ConnectorListItem,
} from "@/lib/mocks/integrations";
import { Card, CardContent } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Sheet, SheetContent, SheetTitle } from "@/components/ui/sheet";
import { EcosystemGraph } from "./ecosystem-graph";
import { ConnectorDetail } from "./connector-detail";

const STATUS_TONE: Record<string, string> = {
  success: "bg-success/10 text-success",
  muted: "bg-muted text-muted-foreground",
  warning: "bg-warning/10 text-warning",
  danger: "bg-danger/10 text-danger",
};

type CategoryFilter = "all" | ConnectorCategory;

const CATEGORY_ORDER: ConnectorCategory[] = [
  "communication",
  "productivity",
  "data",
  "crm",
  "payments",
  "calendar",
];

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

function ConnectorCard({
  connector,
  selected,
  onSelect,
}: {
  connector: ConnectorListItem;
  selected: boolean;
  onSelect: () => void;
}) {
  const status = STATUS_META[connector.status];
  return (
    <button
      type="button"
      onClick={onSelect}
      aria-pressed={selected}
      className={cn(
        "flex w-full flex-col gap-2 rounded-xl border bg-card p-3 text-left transition-colors",
        selected
          ? "border-primary/40 ring-2 ring-primary/15"
          : "border-border hover:border-primary/30 hover:bg-muted/40"
      )}
    >
      <div className="flex items-center gap-2.5">
        <span className="flex size-9 shrink-0 items-center justify-center rounded-lg bg-accent text-xs font-semibold text-accent-foreground">
          {connector.short}
        </span>
        <div className="min-w-0 flex-1">
          <p className="truncate text-sm font-medium text-foreground">
            {connector.name}
          </p>
          <p className="truncate text-xs text-muted-foreground">
            {CATEGORY_META[connector.category].label}
          </p>
        </div>
      </div>
      <span
        className={cn(
          "inline-flex w-fit items-center gap-1.5 rounded-full px-2 py-0.5 text-xs font-medium",
          STATUS_TONE[status.tone]
        )}
      >
        <span className="size-1.5 rounded-full bg-current" />
        {status.label}
      </span>
    </button>
  );
}

export function IntegrationsView() {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState<CategoryFilter>("all");
  // Em xl+ o detalhe é coluna fixa; abaixo disso, abre num Sheet. Acompanha o
  // breakpoint via matchMedia (efeito — sem impureza de render) para não abrir o
  // Sheet enquanto a coluna fixa já está visível.
  const [isWide, setIsWide] = useState(false);

  useEffect(() => {
    const mql = window.matchMedia("(min-width: 1280px)");
    const update = () => setIsWide(mql.matches);
    update();
    mql.addEventListener("change", update);
    return () => mql.removeEventListener("change", update);
  }, []);

  const counts = useMemo(() => {
    const c: Record<CategoryFilter, number> = {
      all: CONNECTORS.length,
      communication: 0,
      productivity: 0,
      data: 0,
      crm: 0,
      payments: 0,
      calendar: 0,
    };
    for (const conn of CONNECTORS) c[conn.category] += 1;
    return c;
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return CONNECTORS.filter((c) => {
      const byCategory = category === "all" || c.category === category;
      const byQuery =
        q === "" ||
        c.name.toLowerCase().includes(q) ||
        c.id.toLowerCase().includes(q) ||
        c.capabilities.some((cap) => cap.toLowerCase().includes(q));
      return byCategory && byQuery;
    });
  }, [query, category]);

  const selected = useMemo(
    () => CONNECTORS.find((c) => c.id === selectedId) ?? null,
    [selectedId]
  );

  return (
    <div className="flex gap-6">
      {/* Coluna principal */}
      <div className="min-w-0 flex-1 space-y-6">
        {/* KPIs */}
        <section className="grid grid-cols-2 gap-4 lg:grid-cols-4">
          <KpiCard
            icon={CheckCircle2}
            label="Conectadas"
            value={INTEGRATION_KPIS.connected}
            tone="bg-success/10 text-success"
          />
          <KpiCard
            icon={PlugZap}
            label="Disponíveis"
            value={INTEGRATION_KPIS.available}
            tone="bg-accent text-accent-foreground"
          />
          <KpiCard
            icon={Activity}
            label="Disponibilidade"
            value={INTEGRATION_KPIS.uptime}
            tone="bg-info/10 text-info"
          />
          <KpiCard
            icon={XCircle}
            label="Com erro"
            value={INTEGRATION_KPIS.errors}
            tone="bg-danger/10 text-danger"
          />
        </section>

        {/* Ecossistema (grafo radial) */}
        <EcosystemGraph
          connectors={CONNECTORS}
          selectedId={selectedId}
          onSelect={setSelectedId}
        />

        {/* Biblioteca */}
        <Card>
          <CardContent className="space-y-4">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <h2 className="text-base font-semibold text-foreground">
                Biblioteca de integrações
              </h2>
              <div className="relative w-full sm:w-64">
                <Search className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  type="search"
                  placeholder="Buscar integração…"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  className="h-9 pl-9"
                />
              </div>
            </div>

            {/* Filtro por categoria */}
            <div className="flex flex-wrap gap-2">
              <CategoryChip
                active={category === "all"}
                label="Todas"
                count={counts.all}
                onClick={() => setCategory("all")}
              />
              {CATEGORY_ORDER.map((cat) => (
                <CategoryChip
                  key={cat}
                  active={category === cat}
                  label={CATEGORY_META[cat].label}
                  count={counts[cat]}
                  onClick={() => setCategory(cat)}
                />
              ))}
            </div>

            {/* Grade de cards */}
            {filtered.length === 0 ? (
              <div className="flex flex-col items-center gap-2 px-4 py-16 text-center">
                <SearchX className="size-7 text-muted-foreground" />
                <p className="text-sm text-muted-foreground">
                  Nenhuma integração corresponde aos filtros.
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-2 gap-3 md:grid-cols-3">
                {filtered.map((c) => (
                  <ConnectorCard
                    key={c.id}
                    connector={c}
                    selected={selectedId === c.id}
                    onSelect={() => setSelectedId(c.id)}
                  />
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Detalhe — coluna fixa em xl+ */}
      <aside className="hidden w-80 shrink-0 xl:flex">
        <Card className="h-fit w-full overflow-hidden py-0">
          {selected ? (
            <ConnectorDetail connector={selected} />
          ) : (
            <div className="flex flex-col items-center gap-2 px-4 py-16 text-center">
              <PlugZap className="size-7 text-muted-foreground" />
              <p className="text-sm font-medium text-foreground">
                Detalhes da integração
              </p>
              <p className="text-sm text-muted-foreground">
                Selecione um nó no ecossistema ou um card na biblioteca.
              </p>
            </div>
          )}
        </Card>
      </aside>

      {/* Detalhe — Sheet em telas menores que xl */}
      <Sheet
        open={!!selected && !isWide}
        onOpenChange={(open) => !open && setSelectedId(null)}
      >
        <SheetContent side="right" className="w-full gap-0 p-0 sm:max-w-md">
          <SheetTitle className="sr-only">Detalhe da integração</SheetTitle>
          {selected && <ConnectorDetail connector={selected} />}
        </SheetContent>
      </Sheet>
    </div>
  );
}

function CategoryChip({
  active,
  label,
  count,
  onClick,
}: {
  active: boolean;
  label: string;
  count: number;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-sm font-medium transition-colors",
        active
          ? "border-primary/30 bg-accent text-accent-foreground"
          : "border-border bg-card text-muted-foreground hover:text-foreground"
      )}
    >
      {label}
      <span className="text-xs opacity-70">{count}</span>
    </button>
  );
}
