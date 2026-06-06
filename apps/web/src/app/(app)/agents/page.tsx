// Página Agentes (/agents) do control plane Napse.
// Lista de agentes com status operacional e estado de eval (gate obrigatório),
// detalhe em Sheet. Dados de lib/mocks (tipados sobre os contratos). Napse-facing.
import { Plus } from "lucide-react";

import { Topbar } from "@/components/app-shell/topbar";
import { SoonButton } from "@/components/app-shell/soon-button";
import { AgentsView } from "@/components/agents/agents-view";

export const metadata = { title: "Agentes" };

export default function AgentsPage() {
  return (
    <>
      <Topbar
        title="Agentes"
        description="Status operacional e de eval de cada agente da operação."
        actions={
          <SoonButton message="Novo agente — em breve" className="btn-glow">
            <Plus className="size-4" />
            <span className="hidden sm:inline">Novo agente</span>
          </SoonButton>
        }
      />

      <main className="flex-1 p-4 sm:p-6">
        <AgentsView />
      </main>
    </>
  );
}
