// Wrapper de seção da página Configurações: âncora (id), ícone, título, descrição,
// badge de estado (Ativo/Projeção/Em breve) e slot de conteúdo. Read-only.
import type { ReactNode } from "react";
import type { LucideIcon } from "lucide-react";

import { cn } from "@/lib/utils";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import {
  SECTION_STATE_META,
  type ConfigSectionState,
} from "@/lib/mocks/settings";

const STATE_TONE: Record<string, string> = {
  success: "bg-success/10 text-success",
  info: "bg-info/10 text-info",
  muted: "bg-muted text-muted-foreground",
};

interface SettingSectionProps {
  id: string;
  icon: LucideIcon;
  title: string;
  description?: string;
  state: ConfigSectionState;
  children: ReactNode;
}

export function SettingSection({
  id,
  icon: Icon,
  title,
  description,
  state,
  children,
}: SettingSectionProps) {
  const meta = SECTION_STATE_META[state];
  return (
    // scroll-mt compensa o topbar fixo (h-16) ao navegar pelo índice de seções.
    <Card id={id} className="scroll-mt-20">
      <CardHeader className="flex items-start justify-between gap-3">
        <div className="flex items-start gap-3">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-accent text-accent-foreground">
            <Icon className="size-4.5" />
          </span>
          <div className="min-w-0">
            <h2 className="text-base font-semibold text-foreground">{title}</h2>
            {description && (
              <p className="mt-0.5 text-sm text-muted-foreground">{description}</p>
            )}
          </div>
        </div>
        <span
          className={cn(
            "shrink-0 rounded-full px-2 py-0.5 text-xs font-medium",
            STATE_TONE[meta.tone]
          )}
        >
          {meta.label}
        </span>
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  );
}

// Linha rótulo→valor reaproveitável dentro das seções (read-only).
export function SettingRow({
  label,
  children,
}: {
  label: string;
  children: ReactNode;
}) {
  return (
    <div className="flex flex-col gap-1 py-3 sm:flex-row sm:items-center sm:justify-between">
      <span className="text-sm text-muted-foreground">{label}</span>
      <span className="text-sm font-medium text-foreground">{children}</span>
    </div>
  );
}
