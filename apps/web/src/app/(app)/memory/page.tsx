// Página Memória (/memory) do control plane Napse.
// Arquitetura de memória (4 stores), memórias recentes, políticas de retenção e
// eventos. Dados de lib/mocks/memory (espelham GET /memory/backends e o futuro
// read model de MemoryItem). Napse-facing.
import { Plus, RefreshCw } from "lucide-react";

import { Topbar } from "@/components/app-shell/topbar";
import { SoonButton } from "@/components/app-shell/soon-button";
import { MemoryView } from "@/components/memory/memory-view";

export const metadata = { title: "Memória" };

export default function MemoryPage() {
  return (
    <>
      <Topbar
        title="Memória"
        description="Visualize a memória contextual e o conhecimento retido pelos seus agentes."
        actions={
          <>
            <SoonButton
              message="Sincronizar memória — em breve"
              variant="outline"
            >
              <RefreshCw className="size-4" />
              <span className="hidden sm:inline">Sincronizar</span>
            </SoonButton>
            <SoonButton message="Nova memória — em breve" className="btn-glow">
              <Plus className="size-4" />
              <span className="hidden sm:inline">Nova memória</span>
            </SoonButton>
          </>
        }
      />

      <main className="flex-1 p-4 sm:p-6">
        <MemoryView />
      </main>
    </>
  );
}
