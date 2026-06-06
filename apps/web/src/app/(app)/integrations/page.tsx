// Página Integrações (/integrations) do control plane Napse.
// Ecossistema de conectores (grafo radial), biblioteca filtrável e detalhe do
// conector. Dados de lib/mocks/integrations (espelham GET /connectors). Napse-facing.
import { Plus } from "lucide-react";

import { Topbar } from "@/components/app-shell/topbar";
import { SoonButton } from "@/components/app-shell/soon-button";
import { IntegrationsView } from "@/components/integrations/integrations-view";

export const metadata = { title: "Integrações" };

export default function IntegrationsPage() {
  return (
    <>
      <Topbar
        title="Integrações Inteligentes"
        description="Conecte canais, dados e ferramentas ao ecossistema dos seus agentes."
        actions={
          <SoonButton message="Nova integração — em breve" className="btn-glow">
            <Plus className="size-4" />
            <span className="hidden sm:inline">Nova integração</span>
          </SoonButton>
        }
      />

      <main className="flex-1 p-4 sm:p-6">
        <IntegrationsView />
      </main>
    </>
  );
}
