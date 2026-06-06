// Painel de detalhe de um conector selecionado: cabeçalho, status, implementação,
// capacidades, superfícies e ações (SoonButton). Reutilizável em coluna fixa e Sheet.
import { BookOpen, PlugZap, Settings2 } from "lucide-react";

import { cn } from "@/lib/utils";
import {
  CATEGORY_META,
  STATUS_META,
  type ConnectorListItem,
} from "@/lib/mocks/integrations";
import { SoonButton } from "@/components/app-shell/soon-button";

const STATUS_TONE: Record<string, string> = {
  success: "bg-success/10 text-success",
  muted: "bg-muted text-muted-foreground",
  warning: "bg-warning/10 text-warning",
  danger: "bg-danger/10 text-danger",
};

function Field({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-4 border-b border-border/60 py-2 last:border-0">
      <span className="text-xs text-muted-foreground">{label}</span>
      <span className="text-right text-sm font-medium text-foreground">
        {value}
      </span>
    </div>
  );
}

function ChipGroup({ label, items }: { label: string; items: string[] }) {
  return (
    <div>
      <p className="mb-1.5 text-xs text-muted-foreground">{label}</p>
      {items.length > 0 ? (
        <div className="flex flex-wrap gap-1.5">
          {items.map((it) => (
            <span
              key={it}
              className="rounded-full border border-border bg-muted/50 px-2 py-0.5 text-xs text-muted-foreground"
            >
              {it}
            </span>
          ))}
        </div>
      ) : (
        <p className="text-sm text-muted-foreground">—</p>
      )}
    </div>
  );
}

export function ConnectorDetail({
  connector,
}: {
  connector: ConnectorListItem;
}) {
  const status = STATUS_META[connector.status];
  const plannedAdapter = connector.implementationStatus === "planned_adapter";
  const configMessage = plannedAdapter
    ? `Configurar ${connector.name} — depende do adapter (em breve)`
    : `Configurar ${connector.name} — em breve`;

  return (
    <div className="flex h-full flex-col overflow-hidden">
      {/* Cabeçalho */}
      <div className="border-b border-border px-5 pt-5 pb-4">
        <div className="flex items-start gap-3">
          <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-accent text-sm font-semibold text-accent-foreground">
            {connector.short}
          </span>
          <div className="min-w-0">
            <h2 className="truncate text-base font-semibold text-foreground">
              {connector.name}
            </h2>
            <p className="text-sm text-muted-foreground">
              {CATEGORY_META[connector.category].label}
            </p>
          </div>
        </div>
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span
            className={cn(
              "rounded-full px-2 py-0.5 text-xs font-medium",
              STATUS_TONE[status.tone]
            )}
          >
            {status.label}
          </span>
        </div>
      </div>

      {/* Corpo */}
      <div className="flex-1 space-y-5 overflow-y-auto px-5 py-4">
        <div className="rounded-xl border border-border bg-card px-4">
          <Field label="ID" value={connector.id} />
          <Field
            label="Categoria"
            value={CATEGORY_META[connector.category].label}
          />
          <Field label="Status" value={status.label} />
          <Field label="Implementação" value={connector.implementationStatus} />
        </div>

        {plannedAdapter && (
          <div className="rounded-xl border border-warning/30 bg-warning/5 px-4 py-3 text-sm text-foreground">
            <p className="font-medium text-warning">Adapter planejado</p>
            <p className="mt-1 text-muted-foreground">
              A configuração real desta integração depende do adapter, ainda em
              construção. As ações abaixo ficam disponíveis quando o adapter for
              ligado.
            </p>
          </div>
        )}

        <ChipGroup label="Capacidades" items={connector.capabilities} />
        <ChipGroup label="Superfícies" items={connector.surfaces} />
      </div>

      {/* Ações */}
      <div className="space-y-2 border-t border-border px-5 py-4">
        <SoonButton message={configMessage} className="btn-glow w-full">
          <Settings2 className="size-4" />
          Configurar
        </SoonButton>
        <div className="flex gap-2">
          <SoonButton
            message={`Testar conexão de ${connector.name} — em breve`}
            variant="outline"
            className="flex-1"
          >
            <PlugZap className="size-4" />
            Testar conexão
          </SoonButton>
          <SoonButton
            message={`Documentação de ${connector.name} — em breve`}
            variant="outline"
            className="flex-1"
          >
            <BookOpen className="size-4" />
            Documentação
          </SoonButton>
        </div>
      </div>
    </div>
  );
}
