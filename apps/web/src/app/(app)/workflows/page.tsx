// Página Fluxos (/workflows) do control plane Napse.
// Canvas editável do motivo node-graph: paleta de blocos · grafo derivado do
// PADRÃO do fluxo (arestas render-only) · painel de config do nó. Dados de
// lib/mocks/workflows (tipados sobre os contratos). Napse-facing.
import { Play, Rocket, Plus } from "lucide-react";

import { Topbar } from "@/components/app-shell/topbar";
import { SoonButton } from "@/components/app-shell/soon-button";
import { WorkflowsCanvas } from "@/components/workflows/workflows-canvas";

export const metadata = { title: "Fluxos" };

export default function WorkflowsPage() {
  return (
    <>
      <Topbar
        title="Fluxos"
        description="Desenhe e opere os fluxos que conectam agentes, ferramentas e memória."
        actions={
          <div className="flex items-center gap-2">
            <SoonButton
              message="Executar teste — em breve"
              variant="outline"
              className="hidden sm:inline-flex"
            >
              <Play className="size-4" />
              <span className="hidden md:inline">Executar teste</span>
            </SoonButton>
            <SoonButton
              message="Publicar fluxo — em breve"
              variant="outline"
            >
              <Rocket className="size-4" />
              <span className="hidden md:inline">Publicar</span>
            </SoonButton>
            <SoonButton message="Novo fluxo — em breve" className="btn-glow">
              <Plus className="size-4" />
              <span className="hidden sm:inline">Novo fluxo</span>
            </SoonButton>
          </div>
        }
      />

      <WorkflowsCanvas />
    </>
  );
}
