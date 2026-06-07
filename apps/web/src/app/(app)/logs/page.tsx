// Página Logs / Auditoria (/logs) do control plane Napse.
// Eventos do control plane (Event canônico) com busca, filtro por tipo, tabela e
// detalhe com payload. Dados de lib/mocks/logs (espelham GET /events — list_events).
// Napse-facing.
import { Topbar } from "@/components/app-shell/topbar";
import { SoonButton } from "@/components/app-shell/soon-button";
import { LogsView } from "@/components/logs/logs-view";

export const metadata = { title: "Logs" };

export default function LogsPage() {
  return (
    <>
      <Topbar
        title="Logs"
        description="Auditoria e eventos do control plane."
        actions={
          <SoonButton message="Exportar logs — em breve" variant="outline">
            Exportar
          </SoonButton>
        }
      />

      <main className="flex-1 p-4 sm:p-6">
        <LogsView />
      </main>
    </>
  );
}
