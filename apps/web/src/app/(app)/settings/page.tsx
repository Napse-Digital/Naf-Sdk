// Página Configurações (/settings) do control plane Napse — última tela.
// Painel READ-ONLY do estado configurável: workspace, modelos, dados/observabilidade,
// conexões, acesso e políticas. Bind real onde há read model; resto é projeção `pending`
// (lib/mocks/settings). Decisão: .napse/decisions/0002-settings-control-plane-config.md.
import { Topbar } from "@/components/app-shell/topbar";
import { SoonButton } from "@/components/app-shell/soon-button";
import { SettingsView } from "@/components/settings/settings-view";

export const metadata = { title: "Configurações" };

export default function SettingsPage() {
  return (
    <>
      <Topbar
        title="Configurações"
        description="Estado configurável do control plane (somente leitura nesta fase)."
        actions={
          <SoonButton message="Edição de configurações — em breve" variant="outline">
            Editar
          </SoonButton>
        }
      />

      <main className="flex-1 p-4 sm:p-6">
        <SettingsView />
      </main>
    </>
  );
}
