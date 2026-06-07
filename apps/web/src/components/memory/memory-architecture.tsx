// Grafo radial da arquitetura de memória: LogoMark no centro e os 4 stores
// (PostgreSQL · Redis · Qdrant · Neo4j) distribuídos em círculo (cos/sin),
// cada nó com engine + papel (roleLabel) e clicável. Echo de ecosystem-graph.tsx.
"use client";

import { cn } from "@/lib/utils";
import {
  BACKEND_ROLE_LABEL,
  backendStats,
} from "@/lib/mocks/memory";
import type { MemoryBackend } from "@/lib/mocks/contracts";
import { LogoMark } from "@/components/brand/logo";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

interface MemoryArchitectureProps {
  backends: MemoryBackend[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}

// Espaço do SVG/posicionamento (quadrado virtual). Nós usam % para responsividade.
const VIEW = 100;
const CENTER = VIEW / 2;
const RADIUS = 36; // raio do círculo de nós em unidades do viewBox

export function MemoryArchitecture({
  backends,
  selectedId,
  onSelect,
}: MemoryArchitectureProps) {
  const count = backends.length;

  // Posições estáveis (sem Date.now/Math.random) — ângulo derivado do índice.
  const positioned = backends.map((backend, i) => {
    const angle = (Math.PI * 2 * i) / Math.max(count, 1) - Math.PI / 2;
    return {
      backend,
      x: CENTER + RADIUS * Math.cos(angle),
      y: CENTER + RADIUS * Math.sin(angle),
    };
  });

  return (
    <Card className="h-full">
      <CardHeader className="flex flex-row items-center justify-between gap-2">
        <CardTitle>Arquitetura de memória</CardTitle>
        <p className="hidden text-xs text-muted-foreground sm:block">
          4 stores · clique para ver responsabilidades
        </p>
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
              <linearGradient id="mem-edge" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stopColor="#cbd5e1" />
                <stop offset="100%" stopColor="#10b981" />
              </linearGradient>
            </defs>
            {positioned.map(({ backend, x, y }) => (
              <line
                key={backend.id}
                x1={CENTER}
                y1={CENTER}
                x2={x}
                y2={y}
                stroke="url(#mem-edge)"
                strokeWidth={selectedId === backend.id ? 1.1 : 0.6}
                strokeLinecap="round"
                opacity={selectedId && selectedId !== backend.id ? 0.35 : 0.9}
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

          {/* Nós dos stores */}
          {positioned.map(({ backend, x, y }) => {
            const selected = selectedId === backend.id;
            const roleLabel = BACKEND_ROLE_LABEL[backend.role] ?? backend.role;
            return (
              <button
                key={backend.id}
                type="button"
                onClick={() => onSelect(backend.id)}
                aria-pressed={selected}
                title={`${backend.engine} · ${roleLabel}`}
                className="absolute -translate-x-1/2 -translate-y-1/2 outline-none"
                style={{ left: `${x}%`, top: `${y}%` }}
              >
                <span className="flex flex-col items-center gap-1">
                  <span
                    className={cn(
                      "relative flex size-11 items-center justify-center rounded-xl text-[0.65rem] font-semibold ring-1 transition-all",
                      selected
                        ? "scale-110 bg-primary/10 text-primary ring-2 ring-primary"
                        : "bg-accent text-accent-foreground ring-border hover:scale-105"
                    )}
                  >
                    {backend.engine.slice(0, 2).toUpperCase()}
                  </span>
                  <span className="max-w-20 truncate text-[0.7rem] font-medium text-foreground">
                    {backend.engine}
                  </span>
                  <span className="max-w-20 truncate text-[0.6rem] text-muted-foreground">
                    {roleLabel}
                  </span>
                </span>
              </button>
            );
          })}
        </div>

        {count === 0 ? (
          <p className="mt-3 text-center text-sm text-muted-foreground">
            Nenhum store de memória para exibir.
          </p>
        ) : (
          <div className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-4">
            {backends.map((backend) => (
              <button
                key={backend.id}
                type="button"
                onClick={() => onSelect(backend.id)}
                className={cn(
                  "flex flex-col items-start gap-0.5 rounded-lg border px-2.5 py-2 text-left transition-colors",
                  selectedId === backend.id
                    ? "border-primary/40 bg-accent/60"
                    : "border-border bg-card hover:border-primary/30 hover:bg-muted/40"
                )}
              >
                <span className="text-xs font-medium text-foreground">
                  {backend.engine}
                </span>
                <span className="text-[0.7rem] tabular-nums text-muted-foreground">
                  {(backendStats[backend.id] ?? 0).toLocaleString("pt-BR")} itens
                </span>
              </button>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
