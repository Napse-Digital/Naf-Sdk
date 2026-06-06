"use client";

// Calendário da Agenda (/agenda): integração FullCalendar com os eventos operacionais.
// Mapeia AGENDA_EVENTS por status (cor/rótulo) e abre o detalhe num Sheet lateral ao clicar.
import { useMemo, useState } from "react";
import FullCalendar from "@fullcalendar/react";
import dayGridPlugin from "@fullcalendar/daygrid";
import timeGridPlugin from "@fullcalendar/timegrid";
import interactionPlugin from "@fullcalendar/interaction";
import type { EventClickArg } from "@fullcalendar/core";

import { cn } from "@/lib/utils";
import { AGENDA_EVENTS, AGENDA_STATUS_META } from "@/lib/mocks/agenda";
import type { AgendaEvent, AgendaEventStatus } from "@/lib/mocks/contracts";
import { Card } from "@/components/ui/card";
import { Sheet, SheetContent, SheetTitle } from "@/components/ui/sheet";

// Tom semântico → classes de badge (mesmo padrão das demais páginas).
const STATUS_TONE: Record<string, string> = {
  info: "bg-info/10 text-info",
  primary: "bg-primary/10 text-primary",
  success: "bg-success/10 text-success",
  warning: "bg-warning/10 text-warning",
  danger: "bg-danger/10 text-danger",
};

function StatusBadge({ status }: { status: AgendaEventStatus }) {
  const meta = AGENDA_STATUS_META[status];
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 text-xs font-medium",
        STATUS_TONE[meta.tone]
      )}
    >
      <span className="size-1.5 rounded-full" style={{ backgroundColor: meta.hex }} />
      {meta.label}
    </span>
  );
}

function DetailField({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-start justify-between gap-4 border-b border-border/60 py-2 last:border-0">
      <span className="shrink-0 text-xs text-muted-foreground">{label}</span>
      <span className="text-right text-sm font-medium text-foreground">{value}</span>
    </div>
  );
}

export function AgendaCalendar() {
  const [selected, setSelected] = useState<AgendaEvent | null>(null);

  // Mapeia eventos do contrato → eventos do FullCalendar (cor por status).
  const calendarEvents = useMemo(
    () =>
      AGENDA_EVENTS.map((e) => {
        const meta = AGENDA_STATUS_META[e.status];
        return {
          id: e.id,
          title: e.title,
          start: e.startsAt,
          end: e.endsAt,
          backgroundColor: meta.hex,
          borderColor: meta.hex,
          extendedProps: {
            status: e.status,
            agentId: e.agentId,
            workflowId: e.workflowId,
          },
        };
      }),
    []
  );

  function handleEventClick(arg: EventClickArg) {
    const found = AGENDA_EVENTS.find((e) => e.id === arg.event.id);
    if (found) setSelected(found);
  }

  const metadataEntries = selected ? Object.entries(selected.metadata) : [];

  return (
    <div className="space-y-4">
      {/* Legenda de status */}
      <Card size="sm">
        <div className="flex flex-wrap items-center gap-x-5 gap-y-2 px-4">
          <span className="text-xs font-medium text-muted-foreground">Status</span>
          {(Object.keys(AGENDA_STATUS_META) as AgendaEventStatus[]).map((status) => {
            const meta = AGENDA_STATUS_META[status];
            return (
              <span key={status} className="inline-flex items-center gap-1.5 text-xs text-foreground">
                <span className="size-2.5 rounded-full" style={{ backgroundColor: meta.hex }} />
                {meta.label}
              </span>
            );
          })}
        </div>
      </Card>

      {/* Calendário */}
      <Card className="agenda-calendar p-4">
        <FullCalendar
          plugins={[dayGridPlugin, timeGridPlugin, interactionPlugin]}
          initialView="dayGridMonth"
          initialDate="2026-06-08"
          headerToolbar={{
            left: "prev,next today",
            center: "title",
            right: "dayGridMonth,timeGridWeek,timeGridDay",
          }}
          locale="pt-br"
          firstDay={0}
          height="auto"
          nowIndicator
          dayMaxEvents
          events={calendarEvents}
          eventClick={handleEventClick}
        />
      </Card>

      {/* Detalhe do evento */}
      <Sheet open={!!selected} onOpenChange={(open) => !open && setSelected(null)}>
        <SheetContent side="right" className="w-full gap-0 p-0 sm:max-w-md">
          <SheetTitle className="sr-only">Detalhe do evento</SheetTitle>
          {selected && (
            <div className="flex h-full flex-col overflow-hidden">
              {/* Cabeçalho */}
              <div className="border-b border-border px-5 pt-5 pb-4">
                <h2 className="text-base font-semibold text-foreground">{selected.title}</h2>
                <div className="mt-2">
                  <StatusBadge status={selected.status} />
                </div>
              </div>

              {/* Corpo */}
              <div className="flex-1 space-y-5 overflow-y-auto px-5 py-4">
                <div className="rounded-xl border border-border bg-card px-4">
                  <DetailField
                    label="Início"
                    value={new Date(selected.startsAt).toLocaleString("pt-BR")}
                  />
                  <DetailField
                    label="Fim"
                    value={new Date(selected.endsAt).toLocaleString("pt-BR")}
                  />
                  <DetailField label="Agente" value={selected.agentId ?? "—"} />
                  <DetailField label="Workflow" value={selected.workflowId ?? "—"} />
                </div>

                {metadataEntries.length > 0 && (
                  <div>
                    <p className="mb-2 text-xs font-medium text-muted-foreground">Metadados</p>
                    <div className="rounded-xl border border-border bg-card px-4">
                      {metadataEntries.map(([key, value]) => (
                        <DetailField key={key} label={key} value={String(value)} />
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}
        </SheetContent>
      </Sheet>
    </div>
  );
}
