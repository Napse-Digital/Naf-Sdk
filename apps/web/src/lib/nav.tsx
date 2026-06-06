// Configuração de navegação do control plane (sidebar).
// Cada item: rótulo Napse-facing, rota e ícone lucide. Itens sem página ainda
// ficam marcados como `soon` (renderizados como destino /dashboard placeholder).
import {
  Bot,
  Calendar,
  LayoutDashboard,
  type LucideIcon,
  MessageSquare,
  Network,
  Plug,
  ScrollText,
  Settings,
  Sparkles,
  Workflow,
} from "lucide-react";

export interface NavItem {
  label: string;
  href: string;
  icon: LucideIcon;
  soon?: boolean;
}

export const NAV_ITEMS: NavItem[] = [
  { label: "Visão geral", href: "/dashboard", icon: LayoutDashboard },
  { label: "Agentes", href: "/agents", icon: Bot, soon: true },
  { label: "Orquestração", href: "/orchestration", icon: Network, soon: true },
  { label: "Agenda", href: "/agenda", icon: Calendar, soon: true },
  { label: "Chat", href: "/chat", icon: MessageSquare, soon: true },
  { label: "Fluxos", href: "/workflows", icon: Workflow, soon: true },
  { label: "Memória", href: "/memory", icon: Sparkles, soon: true },
  { label: "Integrações", href: "/integrations", icon: Plug, soon: true },
  { label: "Logs", href: "/logs", icon: ScrollText, soon: true },
  { label: "Configurações", href: "/settings", icon: Settings, soon: true },
];
