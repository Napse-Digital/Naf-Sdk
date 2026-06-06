// Detalhe do agente exibido no Sheet lateral (DESIGN.md §8).
// Abas: Contrato, Workflows, Tools, Memória, Eval. Estados blocked/missing de
// eval renderizam BlockedState (causa + evidência + ação) — DESIGN.md §9.
import {
  AlertTriangle,
  Boxes,
  Database,
  GitBranch,
  type LucideIcon,
} from "lucide-react";

import { cn } from "@/lib/utils";
import {
  AGENT_STATUS_META,
  EVAL_STATE_META,
  type AgentDetailRow,
} from "@/lib/mocks/agents";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { SoonButton } from "@/components/app-shell/soon-button";
import { EvalBadge } from "./eval-badge";

const STATUS_TONE: Record<string, string> = {
  success: "bg-success/10 text-success",
  warning: "bg-warning/10 text-warning",
  muted: "bg-muted text-muted-foreground",
};

function Field({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-4 border-b border-border/60 py-2 last:border-0">
      <span className="text-xs text-muted-foreground">{label}</span>
      <span className="text-right text-sm font-medium text-foreground">{value}</span>
    </div>
  );
}

function SectionEmpty({ icon: Icon, text }: { icon: LucideIcon; text: string }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-xl border border-dashed border-border bg-muted/30 px-4 py-8 text-center">
      <Icon className="size-6 text-muted-foreground" />
      <p className="text-sm text-muted-foreground">{text}</p>
    </div>
  );
}

export function AgentDetail({ agent }: { agent: AgentDetailRow }) {
  const status = AGENT_STATUS_META[agent.status];
  const evalBlocked = agent.evalState !== "pass";

  return (
    <div className="flex h-full flex-col overflow-hidden">
      {/* Cabeçalho */}
      <div className="border-b border-border px-5 pt-5 pb-4">
        <div className="flex items-start gap-3">
          <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-accent text-sm font-semibold text-accent-foreground">
            {agent.name.split(" ").slice(0, 2).map((w) => w[0]).join("").toUpperCase()}
          </span>
          <div className="min-w-0">
            <h2 className="truncate text-base font-semibold text-foreground">{agent.name}</h2>
            <p className="text-sm text-muted-foreground">{agent.role}</p>
          </div>
        </div>
        <p className="mt-3 text-sm text-muted-foreground">{agent.description}</p>
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span className={cn("rounded-full px-2 py-0.5 text-xs font-medium", STATUS_TONE[status.tone])}>
            {status.label}
          </span>
          <EvalBadge state={agent.evalState} />
        </div>
      </div>

      {/* Abas */}
      <div className="flex-1 overflow-y-auto px-5 py-4">
        <Tabs defaultValue="contrato" className="w-full">
          <TabsList variant="line" className="mb-4 flex w-full flex-wrap">
            <TabsTrigger value="contrato">Contrato</TabsTrigger>
            <TabsTrigger value="workflows">Workflows</TabsTrigger>
            <TabsTrigger value="tools">Tools</TabsTrigger>
            <TabsTrigger value="memoria">Memória</TabsTrigger>
            <TabsTrigger value="eval">Eval</TabsTrigger>
          </TabsList>

          {/* Contrato */}
          <TabsContent value="contrato">
            <div className="rounded-xl border border-border bg-card px-4">
              <Field label="ID" value={agent.id} />
              <Field label="Provedor" value={agent.modelSettings.provider} />
              <Field label="Modelo" value={agent.modelSettings.model} />
              <Field label="Temperatura" value={agent.modelSettings.temperature.toFixed(1)} />
              <Field label="Execuções hoje" value={agent.runsToday.toLocaleString("pt-BR")} />
              <Field label="Taxa de sucesso" value={`${(agent.successRate * 100).toFixed(1)}%`} />
            </div>
          </TabsContent>

          {/* Workflows */}
          <TabsContent value="workflows">
            {agent.workflow ? (
              <div className="space-y-3">
                <div className="flex items-center gap-2.5 rounded-xl border border-border bg-card px-3 py-2.5">
                  <span className="flex size-8 items-center justify-center rounded-lg bg-accent text-accent-foreground">
                    <GitBranch className="size-4" />
                  </span>
                  <div>
                    <p className="text-sm font-medium text-foreground">{agent.workflow.name}</p>
                    <p className="text-xs text-muted-foreground">
                      {agent.workflow.pattern} · v{agent.workflow.version}
                    </p>
                  </div>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {agent.workflow.steps.map((s) => (
                    <span
                      key={s.id}
                      className="rounded-full border border-border bg-muted/50 px-2 py-0.5 text-xs text-muted-foreground"
                    >
                      {s.name}
                    </span>
                  ))}
                </div>
              </div>
            ) : (
              <SectionEmpty icon={GitBranch} text="Nenhum workflow vinculado a este agente." />
            )}
          </TabsContent>

          {/* Tools */}
          <TabsContent value="tools">
            {agent.connectors.length > 0 ? (
              <div className="space-y-2">
                {agent.connectors.map((c) => (
                  <div
                    key={c.id}
                    className="flex items-center justify-between rounded-xl border border-border bg-card px-3 py-2.5"
                  >
                    <div className="flex items-center gap-2.5">
                      <span className="flex size-8 items-center justify-center rounded-lg bg-accent text-accent-foreground">
                        <Boxes className="size-4" />
                      </span>
                      <span className="text-sm font-medium text-foreground">{c.name}</span>
                    </div>
                    <span className="text-xs text-muted-foreground">{c.status}</span>
                  </div>
                ))}
              </div>
            ) : (
              <SectionEmpty icon={Boxes} text="Nenhuma tool/conector configurado." />
            )}
          </TabsContent>

          {/* Memória */}
          <TabsContent value="memoria">
            {agent.memory.items > 0 ? (
              <div className="rounded-xl border border-border bg-card px-4">
                <Field label="Escopo" value={agent.memory.scope === "tenant" ? "Tenant" : "Sistema"} />
                <Field label="Itens" value={agent.memory.items.toLocaleString("pt-BR")} />
                <Field
                  label="Atualizada em"
                  value={new Date(agent.memory.lastUpdated).toLocaleString("pt-BR")}
                />
              </div>
            ) : (
              <SectionEmpty icon={Database} text="Sem memória registrada para este agente ainda." />
            )}
          </TabsContent>

          {/* Eval */}
          <TabsContent value="eval">
            {evalBlocked ? (
              <div className="rounded-xl border border-danger/30 bg-danger/5 p-4">
                <div className="flex items-center gap-2 text-danger">
                  <AlertTriangle className="size-4" />
                  <span className="text-sm font-semibold">Ativação bloqueada pelo eval</span>
                </div>
                <dl className="mt-3 space-y-2 text-sm">
                  <div>
                    <dt className="text-xs text-muted-foreground">Causa</dt>
                    <dd className="text-foreground">{EVAL_STATE_META[agent.evalState].hint}</dd>
                  </div>
                  <div>
                    <dt className="text-xs text-muted-foreground">Evidência</dt>
                    <dd className="text-foreground">
                      {agent.manifest
                        ? `Manifesto ${agent.manifest.id} · status ${agent.manifest.status} · baseline ${agent.manifest.baselinePath || "ausente"} · último run ${agent.manifest.lastRunId ?? "—"}`
                        : "Nenhum manifesto de eval declarado."}
                    </dd>
                  </div>
                  <div>
                    <dt className="text-xs text-muted-foreground">Ação necessária</dt>
                    <dd className="text-foreground">
                      {agent.evalState === "missing_manifest"
                        ? "Declarar manifesto de eval (.napse/evals/agents/<id>.yaml)."
                        : agent.evalState === "missing_baseline"
                          ? "Gerar baseline e registrar o primeiro resultado PASS."
                          : "Corrigir falhas do eval até obter PASS."}
                    </dd>
                  </div>
                </dl>
                <div className="mt-4">
                  <SoonButton message="Abrir eval do agente — em breve" variant="outline" size="sm">
                    Abrir eval
                  </SoonButton>
                </div>
              </div>
            ) : (
              <div className="rounded-xl border border-border bg-card px-4">
                <Field label="Manifesto" value={agent.manifest?.id ?? "—"} />
                <Field label="Status" value={agent.manifest?.status ?? "—"} />
                <Field label="Casos" value={agent.manifest?.casesPath ?? "—"} />
                <Field label="Baseline" value={agent.manifest?.baselinePath ?? "—"} />
                <Field label="Último run" value={agent.manifest?.lastRunId ?? "—"} />
                <Field
                  label="Último eval"
                  value={agent.lastEvalAt ? new Date(agent.lastEvalAt).toLocaleString("pt-BR") : "—"}
                />
              </div>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
