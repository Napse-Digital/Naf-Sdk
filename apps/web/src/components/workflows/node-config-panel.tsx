"use client";

// Painel de configuração do nó selecionado (coluna direita do canvas de Fluxos).
// Presentacional e controlado por props: recebe o passo selecionado + callbacks.
// Mostra nome (Input), tipo do bloco (Select read-only), e — para o kind `agent`
// — modelo e temperatura (Select/Input) + toggle "Fallback" (Switch).
// Estado vazio quando nada está selecionado. Não mantém estado próprio.
import { MousePointerClick, Settings2 } from "lucide-react";

import type { WorkflowStepKind } from "@/lib/mocks/contracts";
import { PALETTE, STEP_KIND_META } from "@/lib/mocks/workflows";
import { Input } from "@/components/ui/input";
import { Switch } from "@/components/ui/switch";
import { Separator } from "@/components/ui/separator";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

export interface NodeConfig {
  id: string;
  name: string;
  kind: WorkflowStepKind;
  model: string;
  temperature: number;
  fallback: boolean;
}

interface NodeConfigPanelProps {
  config: NodeConfig | null;
  onChange: (patch: Partial<NodeConfig>) => void;
}

const MODELS = [
  "gpt-4o-mini",
  "gpt-4o",
  "claude-opus-4-8",
  "claude-sonnet-4-5",
];

function Field({
  label,
  htmlFor,
  children,
}: {
  label: string;
  htmlFor?: string;
  children: React.ReactNode;
}) {
  return (
    <div className="space-y-1.5">
      <label
        htmlFor={htmlFor}
        className="text-xs font-medium text-muted-foreground"
      >
        {label}
      </label>
      {children}
    </div>
  );
}

export function NodeConfigPanel({ config, onChange }: NodeConfigPanelProps) {
  if (!config) {
    return (
      <div className="flex h-full flex-col items-center justify-center gap-3 px-6 text-center">
        <span className="flex size-11 items-center justify-center rounded-xl bg-muted text-muted-foreground">
          <MousePointerClick className="size-5" aria-hidden />
        </span>
        <div className="space-y-1">
          <p className="text-sm font-medium text-foreground">
            Nenhum bloco selecionado
          </p>
          <p className="text-xs text-muted-foreground">
            Selecione um bloco no canvas para configurar, ou adicione um pela
            paleta à esquerda.
          </p>
        </div>
      </div>
    );
  }

  const kindLabel = STEP_KIND_META[config.kind].label;

  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center gap-2 border-b border-border/70 px-4 py-3">
        <span className="flex size-8 items-center justify-center rounded-lg bg-accent text-accent-foreground">
          <Settings2 className="size-4" aria-hidden />
        </span>
        <div className="min-w-0">
          <p className="truncate text-sm font-semibold text-foreground">
            Configuração do bloco
          </p>
          <p className="truncate text-xs text-muted-foreground">{kindLabel}</p>
        </div>
      </div>

      <div className="flex-1 space-y-5 overflow-y-auto p-4">
        <Field label="Nome" htmlFor="node-name">
          <Input
            id="node-name"
            value={config.name}
            onChange={(e) => onChange({ name: e.target.value })}
            placeholder="Nome do bloco"
          />
        </Field>

        <Field label="Tipo do bloco">
          <Select
            value={config.kind}
            onValueChange={(value) =>
              onChange({ kind: value as WorkflowStepKind })
            }
            items={Object.fromEntries(
              PALETTE.map((p) => [p.kind, p.label])
            )}
          >
            <SelectTrigger className="w-full">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {PALETTE.map((p) => (
                <SelectItem key={p.kind} value={p.kind}>
                  {p.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </Field>

        {config.kind === "agent" && (
          <>
            <Separator />
            <p className="text-xs font-semibold tracking-wide text-foreground/70 uppercase">
              Modelo do agente
            </p>

            <Field label="Modelo">
              <Select
                value={config.model}
                onValueChange={(value) => onChange({ model: value as string })}
                items={Object.fromEntries(MODELS.map((m) => [m, m]))}
              >
                <SelectTrigger className="w-full">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {MODELS.map((m) => (
                    <SelectItem key={m} value={m}>
                      {m}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </Field>

            <Field label="Temperatura" htmlFor="node-temperature">
              <Input
                id="node-temperature"
                type="number"
                min={0}
                max={2}
                step={0.1}
                value={config.temperature}
                onChange={(e) =>
                  onChange({ temperature: Number(e.target.value) })
                }
              />
            </Field>
          </>
        )}

        <Separator />

        <div className="flex items-center justify-between gap-3">
          <div className="space-y-0.5">
            <p className="text-sm font-medium text-foreground">Fallback</p>
            <p className="text-xs text-muted-foreground">
              Encaminhar para rota alternativa em caso de falha.
            </p>
          </div>
          <Switch
            checked={config.fallback}
            onCheckedChange={(checked) => onChange({ fallback: checked })}
            aria-label="Ativar fallback"
          />
        </div>
      </div>
    </div>
  );
}
