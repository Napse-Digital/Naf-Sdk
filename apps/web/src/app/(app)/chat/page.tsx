// Página Chat (/chat) do control plane Napse.
// Conversa operacional com o agente: thread + planos de execução + painel de contexto
// (memória, integrações, ações). Dados de lib/mocks/chat (tipados). Napse-facing.
import { Plus } from "lucide-react";

import { Topbar } from "@/components/app-shell/topbar";
import { SoonButton } from "@/components/app-shell/soon-button";
import { ChatView } from "@/components/chat/chat-view";

export const metadata = { title: "Chat" };

export default function ChatPage() {
  return (
    <>
      <Topbar
        title="Chat do Agente"
        description="Converse com seus agentes para automatizar, observar e executar tarefas."
        actions={
          <SoonButton message="Novo chat — em breve" className="btn-glow">
            <Plus className="size-4" />
            <span className="hidden sm:inline">Novo chat</span>
          </SoonButton>
        }
      />

      <ChatView />
    </>
  );
}
