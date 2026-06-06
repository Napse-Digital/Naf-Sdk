// Grafo radial do ecossistema de integrações: LogoMark no centro e conectores
// distribuídos em círculo (cos/sin), cada nó colorido por status e clicável.
"use client";

import { cn } from "@/lib/utils";
import {
  CATEGORY_META,
  STATUS_META,
  type ConnectorListItem,
} from "@/lib/mocks/integrations";
import { LogoMark } from "@/components/brand/logo";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface EcosystemGraphProps {
  connectors: ConnectorListItem[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}

// Espaço do SVG/posicionamento (quadrado virtual). Nós usam % para responsividade.
const VIEW = 100;
const CENTER = VIEW / 2;
const RADIUS = 38; // raio do círculo de nós em unidades do viewBox

// Tom do chip/anel por status (DESIGN.md §7: nó ativo com realce verde).
const NODE_TONE: Record<string, string> = {
  success: "bg-success/10 text-success ring-success/30",
  muted: "bg-muted text-muted-foreground ring-border",
  warning: "bg-warning/10 text-warning ring-warning/30",
  danger: "bg-danger/10 text-danger ring-danger/30",
};

const DOT_TONE: Record<string, string> = {
  success: "bg-success",
  muted: "bg-muted-foreground/50",
  warning: "bg-warning",
  danger: "bg-danger",
};

// Legenda (estática) — alinha com STATUS_META.
const LEGEND: { tone: string; label: string }[] = [
  { tone: "success", label: "Conectado" },
  { tone: "muted", label: "Disponível" },
  { tone: "warning", label: "Degradado" },
  { tone: "danger", label: "Erro" },
];

export function EcosystemGraph({
  connectors,
  selectedId,
  onSelect,
}: EcosystemGraphProps) {
  // Limita a ~9 nós no grafo para clareza, mesmo que a biblioteca mostre todos.
  const nodes = connectors.slice(0, 9);
  const count = nodes.length;

  // Posições estáveis (sem Date.now/Math.random) — ângulo derivado do índice.
  const positioned = nodes.map((c, i) => {
    const angle = (Math.PI * 2 * i) / Math.max(count, 1) - Math.PI / 2;
    return {
      connector: c,
      x: CENTER + RADIUS * Math.cos(angle),
      y: CENTER + RADIUS * Math.sin(angle),
    };
  });

  return (
    <Card className="h-full">
      <CardHeader className="flex flex-row items-center justify-between gap-2">
        <CardTitle>Ecossistema de integrações</CardTitle>
        <div className="hidden flex-wrap items-center gap-3 sm:flex">
          {LEGEND.map((l) => (
            <span
              key={l.tone}
              className="inline-flex items-center gap-1.5 text-xs text-muted-foreground"
            >
              <span className={cn("size-2 rounded-full", DOT_TONE[l.tone])} />
              {l.label}
            </span>
          ))}
        </div>
      </CardHeader>
      <CardContent>
        <div className="bg-dotgrid relative mx-auto aspect-square w-full max-w-[460px] rounded-xl border border-border/70">
          {/* Arestas centro → nó */}
          <svg
            viewBox={`0 0 ${VIEW} ${VIEW}`}
            className="absolute inset-0 h-full w-full"
            fill="none"
            aria-hidden
          >
            <defs>
              <linearGradient id="eco-edge" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stopColor="#cbd5e1" />
                <stop offset="100%" stopColor="#10b981" />
              </linearGradient>
            </defs>
            {positioned.map(({ connector, x, y }) => (
              <line
                key={connector.id}
                x1={CENTER}
                y1={CENTER}
                x2={x}
                y2={y}
                stroke="url(#eco-edge)"
                strokeWidth={selectedId === connector.id ? 1.1 : 0.6}
                strokeLinecap="round"
                opacity={
                  selectedId && selectedId !== connector.id ? 0.35 : 0.9
                }
              />
            ))}
          </svg>

          {/* Marca central */}
          <span
            className="absolute top-1/2 left-1/2 flex size-14 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-2xl border border-primary/30 bg-card shadow-sm ring-2 ring-primary/10"
            aria-hidden
          >
            <LogoMark className="size-8" />
          </span>

          {/* Nós conectores */}
          {positioned.map(({ connector, x, y }) => {
            const meta = STATUS_META[connector.status];
            const selected = selectedId === connector.id;
            return (
              <button
                key={connector.id}
                type="button"
                onClick={() => onSelect(connector.id)}
                aria-pressed={selected}
                title={`${connector.name} · ${meta.label}`}
                className="absolute -translate-x-1/2 -translate-y-1/2 outline-none"
                style={{ left: `${x}%`, top: `${y}%` }}
              >
                <span className="flex flex-col items-center gap-1">
                  <span
                    className={cn(
                      "relative flex size-10 items-center justify-center rounded-xl text-[0.7rem] font-semibold ring-1 transition-all",
                      NODE_TONE[meta.tone],
                      selected
                        ? "scale-110 ring-2 ring-primary"
                        : "hover:scale-105"
                    )}
                  >
                    {connector.short}
                    <span
                      className={cn(
                        "absolute -top-0.5 -right-0.5 size-2.5 rounded-full ring-2 ring-card",
                        DOT_TONE[meta.tone]
                      )}
                    />
                  </span>
                  <span className="max-w-16 truncate text-[0.65rem] font-medium text-muted-foreground">
                    {connector.name}
                  </span>
                </span>
              </button>
            );
          })}
        </div>

        {count === 0 && (
          <p className="mt-3 text-center text-sm text-muted-foreground">
            Nenhuma integração para exibir no ecossistema.
          </p>
        )}
        {connectors.length > count && (
          <p className="mt-3 text-center text-xs text-muted-foreground">
            Exibindo {count} de {connectors.length} integrações ·{" "}
            {Object.values(CATEGORY_META).length} categorias na biblioteca
            abaixo.
          </p>
        )}
      </CardContent>
    </Card>
  );
}
