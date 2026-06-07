// Painel de detalhe da Memória: mostra um MemoryItem selecionado (escopo, fonte,
// createdAt, conteúdo, metadados) OU um backend selecionado (engine, papel,
// responsabilidades). Reutilizável em coluna fixa e Sheet.
import { Database, FileText } from "lucide-react";

import { cn } from "@/lib/utils";
import {
  BACKEND_ROLE_LABEL,
  backendStats,
  MEMORY_SCOPE_META,
} from "@/lib/mocks/memory";
import type { MemoryBackend, MemoryItem } from "@/lib/mocks/contracts";

const SCOPE_TONE: Record<string, string> = {
  info: "bg-info/10 text-info",
  muted: "bg-muted text-muted-foreground",
};

// Formata createdAt com timeZone São Paulo para evitar mismatch SSR/CSR.
function formatTimestamp(iso: string): string {
  return new Date(iso).toLocaleString("pt-BR", {
    timeZone: "America/Sao_Paulo",
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function Field({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-4 border-b border-border/60 py-2 last:border-0">
      <span className="text-xs text-muted-foreground">{label}</span>
      <span className="text-right text-sm font-medium text-foreground">
        {value}
      </span>
    </div>
  );
}

function ChipGroup({ label, items }: { label: string; items: string[] }) {
  return (
    <div>
      <p className="mb-1.5 text-xs text-muted-foreground">{label}</p>
      {items.length > 0 ? (
        <div className="flex flex-wrap gap-1.5">
          {items.map((it) => (
            <span
              key={it}
              className="rounded-full border border-border bg-muted/50 px-2 py-0.5 text-xs text-muted-foreground"
            >
              {it}
            </span>
          ))}
        </div>
      ) : (
        <p className="text-sm text-muted-foreground">—</p>
      )}
    </div>
  );
}

function BackendDetail({ backend }: { backend: MemoryBackend }) {
  const roleLabel = BACKEND_ROLE_LABEL[backend.role] ?? backend.role;
  return (
    <div className="flex h-full flex-col overflow-hidden">
      {/* Cabeçalho */}
      <div className="border-b border-border px-5 pt-5 pb-4">
        <div className="flex items-start gap-3">
          <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-accent text-accent-foreground">
            <Database className="size-5" />
          </span>
          <div className="min-w-0">
            <h2 className="truncate text-base font-semibold text-foreground">
              {backend.engine}
            </h2>
            <p className="text-sm text-muted-foreground">{roleLabel}</p>
          </div>
        </div>
      </div>

      {/* Corpo */}
      <div className="flex-1 space-y-5 overflow-y-auto px-5 py-4">
        <div className="rounded-xl border border-border bg-card px-4">
          <Field label="ID" value={backend.id} />
          <Field label="Engine" value={backend.engine} />
          <Field label="Papel" value={roleLabel} />
          <Field
            label="Itens"
            value={(backendStats[backend.id] ?? 0).toLocaleString("pt-BR")}
          />
        </div>
        <ChipGroup label="Responsabilidades" items={backend.responsibilities} />
      </div>
    </div>
  );
}

function ItemDetail({ item }: { item: MemoryItem }) {
  const scope = MEMORY_SCOPE_META[item.scope];
  const entries = Object.entries(item.metadata);
  return (
    <div className="flex h-full flex-col overflow-hidden">
      {/* Cabeçalho */}
      <div className="border-b border-border px-5 pt-5 pb-4">
        <div className="flex items-start gap-3">
          <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-accent text-accent-foreground">
            <FileText className="size-5" />
          </span>
          <div className="min-w-0">
            <h2 className="truncate text-base font-semibold text-foreground">
              {item.source}
            </h2>
            <p className="text-sm text-muted-foreground">{item.id}</p>
          </div>
        </div>
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span
            className={cn(
              "rounded-full px-2 py-0.5 text-xs font-medium",
              SCOPE_TONE[scope.tone]
            )}
          >
            {scope.label}
          </span>
        </div>
      </div>

      {/* Corpo */}
      <div className="flex-1 space-y-5 overflow-y-auto px-5 py-4">
        <div className="rounded-xl border border-border bg-card px-4">
          <Field label="Escopo" value={scope.label} />
          <Field label="Fonte" value={item.source} />
          <Field label="Criada em" value={formatTimestamp(item.createdAt)} />
        </div>

        <div>
          <p className="mb-1.5 text-xs text-muted-foreground">Conteúdo</p>
          <p className="rounded-xl border border-border bg-muted/30 px-4 py-3 text-sm leading-relaxed text-foreground">
            {item.content}
          </p>
        </div>

        <div>
          <p className="mb-1.5 text-xs text-muted-foreground">Metadados</p>
          {entries.length > 0 ? (
            <div className="rounded-xl border border-border bg-card px-4">
              {entries.map(([key, value]) => (
                <Field key={key} label={key} value={String(value)} />
              ))}
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">—</p>
          )}
        </div>
      </div>
    </div>
  );
}

interface MemoryDetailProps {
  item?: MemoryItem | null;
  backend?: MemoryBackend | null;
}

export function MemoryDetail({ item, backend }: MemoryDetailProps) {
  if (item) return <ItemDetail item={item} />;
  if (backend) return <BackendDetail backend={backend} />;
  return null;
}
