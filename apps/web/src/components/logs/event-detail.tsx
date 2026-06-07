// Painel de detalhe de um NafEvent (Event canônico): badge de tipo, assunto,
// mensagem, correlation_id, payload renderizado como JSON formatado e created_at.
// Reutilizável em coluna fixa (xl+) e Sheet (telas menores). Empty state quando
// nada está selecionado.
import { ScrollText } from "lucide-react";

import { cn } from "@/lib/utils";
import { EVENT_TYPE_META } from "@/lib/mocks/logs";
import type { NafEvent } from "@/lib/mocks/contracts";

const TYPE_TONE: Record<string, string> = {
  success: "bg-success/10 text-success",
  info: "bg-info/10 text-info",
  warning: "bg-warning/10 text-warning",
  danger: "bg-danger/10 text-danger",
  muted: "bg-muted text-muted-foreground",
  primary: "bg-accent text-accent-foreground",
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
      <span className="truncate text-right text-sm font-medium text-foreground">
        {value}
      </span>
    </div>
  );
}

interface EventDetailProps {
  event?: NafEvent | null;
}

export function EventDetail({ event }: EventDetailProps) {
  if (!event) {
    return (
      <div className="flex flex-col items-center gap-2 px-4 py-16 text-center">
        <ScrollText className="size-7 text-muted-foreground" />
        <p className="text-sm font-medium text-foreground">Detalhes do evento</p>
        <p className="text-sm text-muted-foreground">
          Selecione um evento na tabela para inspecionar o payload.
        </p>
      </div>
    );
  }

  const meta = EVENT_TYPE_META[event.eventType];

  return (
    <div className="flex h-full flex-col overflow-hidden">
      {/* Cabeçalho */}
      <div className="border-b border-border px-5 pt-5 pb-4">
        <div className="flex items-start gap-3">
          <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-accent text-accent-foreground">
            <ScrollText className="size-5" />
          </span>
          <div className="min-w-0">
            <h2 className="truncate text-base font-semibold text-foreground">
              {event.subjectId}
            </h2>
            <p className="truncate text-sm text-muted-foreground">{event.id}</p>
          </div>
        </div>
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span
            className={cn(
              "rounded-full px-2 py-0.5 text-xs font-medium",
              TYPE_TONE[meta.tone]
            )}
          >
            {meta.label}
          </span>
        </div>
      </div>

      {/* Corpo */}
      <div className="flex-1 space-y-5 overflow-y-auto px-5 py-4">
        <div className="rounded-xl border border-border bg-card px-4">
          <Field label="Tipo" value={meta.label} />
          <Field label="Assunto" value={event.subjectId} />
          <Field label="Correlação" value={event.correlationId ?? "—"} />
          <Field label="Criado em" value={formatTimestamp(event.createdAt)} />
        </div>

        <div>
          <p className="mb-1.5 text-xs text-muted-foreground">Mensagem</p>
          <p className="rounded-xl border border-border bg-muted/30 px-4 py-3 text-sm leading-relaxed text-foreground">
            {event.message}
          </p>
        </div>

        <div>
          <p className="mb-1.5 text-xs text-muted-foreground">Payload</p>
          <pre className="overflow-auto rounded-xl border border-border bg-muted/30 px-4 py-3 text-xs leading-relaxed text-foreground">
            {JSON.stringify(event.payload, null, 2)}
          </pre>
        </div>
      </div>
    </div>
  );
}
