// Shell do control plane: sidebar fixa + área de conteúdo rolável.
// Cada página interna renderiza seu próprio <Topbar /> para definir título/ações.
import type { ReactNode } from "react";

import { Sidebar } from "@/components/app-shell/sidebar";

export default function AppLayout({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-svh bg-background">
      <Sidebar />
      <div className="flex min-w-0 flex-1 flex-col">{children}</div>
    </div>
  );
}
