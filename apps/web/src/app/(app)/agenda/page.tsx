// Página Agenda (/agenda) do control plane Napse.
// Calendário operacional de eventos (agendados, em execução, bloqueados, concluídos, falhos)
// com detalhe em Sheet. Dados de lib/mocks (tipados sobre os contratos). Napse-facing.
import { Plus } from "lucide-react";

import { Topbar } from "@/components/app-shell/topbar";
import { SoonButton } from "@/components/app-shell/soon-button";
import { AgendaCalendar } from "@/components/agenda/agenda-calendar";

export const metadata = { title: "Agenda" };

export default function AgendaPage() {
  return (
    <>
      <Topbar
        title="Agenda"
        description="Calendário operacional dos eventos de agentes e workflows."
        actions={
          <SoonButton message="Novo evento — em breve" className="btn-glow">
            <Plus className="size-4" />
            <span className="hidden sm:inline">Novo evento</span>
          </SoonButton>
        }
      />

      <main className="flex-1 p-4 sm:p-6">
        <AgendaCalendar />
      </main>
    </>
  );
}
