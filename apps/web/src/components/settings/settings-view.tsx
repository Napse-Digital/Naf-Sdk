"use client";

// Visão de Configurações (read-only): índice de seções fixo (sticky em xl+, seletor
// horizontal abaixo de xl) + 6 seções empilhadas. Onde há valor real, exibe `ready`;
// identidade do workspace é projeção `pending`; Auth/RBAC é "em breve". Sem persistência.
// Decisão: .napse/decisions/0002-settings-control-plane-config.md.
import { useEffect, useState } from "react";
import Link from "next/link";
import {
  Building2,
  Check,
  Cpu,
  Database,
  ExternalLink,
  Plug,
  ScrollText,
  ShieldCheck,
} from "lucide-react";

import { cn } from "@/lib/utils";
import { Separator } from "@/components/ui/separator";
import { Switch } from "@/components/ui/switch";
import { SettingSection, SettingRow } from "./setting-section";
import {
  AUTH_RBAC,
  BACKEND_ROLE_LABEL,
  CHECKPOINT_POLICIES,
  CONFIG_SECTIONS,
  CONNECTOR_SUMMARY,
  GOLDEN_RULE,
  MCP_SURFACES,
  MEMORY_BACKENDS,
  MODEL_DEFAULTS,
  OBSERVABILITY,
  RETENTION_POLICIES,
  SECTION_STATE_META,
  WORKSPACE_PROFILE,
} from "@/lib/mocks/settings";

// Escopo Napse-facing: "tenant" do contrato vira "Workspace" na UI (CONTEXT.md).
const SCOPE_LABEL: Record<string, string> = {
  tenant: "Workspace",
  system: "Sistema",
};

const STATE_DOT: Record<string, string> = {
  success: "bg-success",
  info: "bg-info",
  muted: "bg-subtle",
};

// Chip de código/identificador read-only.
function Code({ children }: { children: React.ReactNode }) {
  return (
    <code className="rounded-md bg-muted px-1.5 py-0.5 font-mono text-xs text-foreground">
      {children}
    </code>
  );
}

function Chip({ children }: { children: React.ReactNode }) {
  return (
    <span className="rounded-full border border-border bg-card px-2.5 py-1 text-xs font-medium text-muted-foreground">
      {children}
    </span>
  );
}

export function SettingsView() {
  const [activeId, setActiveId] = useState(CONFIG_SECTIONS[0].id);

  // Scroll-spy: marca a seção ativa quando entra na faixa superior da viewport.
  // A página rola no nível da janela (layout sem container de overflow).
  useEffect(() => {
    const els = CONFIG_SECTIONS.map((s) => document.getElementById(s.id)).filter(
      (el): el is HTMLElement => el !== null
    );
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries.filter((e) => e.isIntersecting);
        if (visible.length === 0) return;
        const top = visible.reduce((a, b) =>
          a.boundingClientRect.top < b.boundingClientRect.top ? a : b
        );
        setActiveId(top.target.id);
      },
      { rootMargin: "-80px 0px -60% 0px", threshold: 0 }
    );
    els.forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, []);

  return (
    <div className="flex gap-6">
      {/* Índice — coluna fixa em xl+ */}
      <aside className="hidden w-56 shrink-0 xl:block">
        <nav className="sticky top-20 flex flex-col gap-1">
          <p className="px-3 pb-1 text-xs font-medium tracking-wide text-subtle uppercase">
            Seções
          </p>
          {CONFIG_SECTIONS.map((s) => {
            const meta = SECTION_STATE_META[s.state];
            const active = activeId === s.id;
            return (
              <a
                key={s.id}
                href={`#${s.id}`}
                onClick={() => setActiveId(s.id)}
                className={cn(
                  "flex items-center justify-between gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                  active
                    ? "bg-accent text-accent-foreground"
                    : "text-muted-foreground hover:bg-muted hover:text-foreground"
                )}
              >
                {s.label}
                <span
                  className={cn("size-1.5 rounded-full", STATE_DOT[meta.tone])}
                  aria-hidden
                />
              </a>
            );
          })}
        </nav>
      </aside>

      {/* Conteúdo */}
      <div className="min-w-0 flex-1 space-y-6">
        {/* Seletor horizontal abaixo de xl */}
        <div className="-mx-1 flex gap-2 overflow-x-auto px-1 pb-1 xl:hidden">
          {CONFIG_SECTIONS.map((s) => (
            <a
              key={s.id}
              href={`#${s.id}`}
              onClick={() => setActiveId(s.id)}
              className={cn(
                "shrink-0 rounded-full border px-3 py-1 text-sm font-medium transition-colors",
                activeId === s.id
                  ? "border-primary/30 bg-accent text-accent-foreground"
                  : "border-border bg-card text-muted-foreground hover:text-foreground"
              )}
            >
              {s.label}
            </a>
          ))}
        </div>

        {/* 1. Workspace */}
        <SettingSection
          id="workspace"
          icon={Building2}
          title="Workspace"
          description="Identidade do ambiente de trabalho e marca do produto."
          state="pending"
        >
          <div className="divide-y divide-border">
            <SettingRow label="Nome">{WORKSPACE_PROFILE.name}</SettingRow>
            <SettingRow label="Identificador">
              <Code>{WORKSPACE_PROFILE.slug}</Code>
            </SettingRow>
            <SettingRow label="Plano">
              <Chip>{WORKSPACE_PROFILE.plan}</Chip>
            </SettingRow>
            <SettingRow label="Ambiente">
              <span className="inline-flex items-center gap-1.5">
                <span className="size-1.5 rounded-full bg-success" aria-hidden />
                {WORKSPACE_PROFILE.environment}
              </span>
            </SettingRow>
            <SettingRow label="Marca">{WORKSPACE_PROFILE.branding}</SettingRow>
            <SettingRow label="Regra de ouro">
              <span className="text-muted-foreground">{GOLDEN_RULE}</span>
            </SettingRow>
          </div>
          <p className="mt-3 text-xs text-muted-foreground">
            Identidade ainda projetada — virá de <Code>GET /v1/config</Code> quando
            disponível.
          </p>
        </SettingSection>

        {/* 2. Modelos & Provedores */}
        <SettingSection
          id="modelos"
          icon={Cpu}
          title="Modelos & Provedores"
          description="Padrões de LLM aplicados a novos agentes."
          state="ready"
        >
          <div className="divide-y divide-border">
            <SettingRow label="Provedor">{MODEL_DEFAULTS.provider}</SettingRow>
            <SettingRow label="Modelo padrão">
              <Code>{MODEL_DEFAULTS.model}</Code>
            </SettingRow>
            <SettingRow label="Temperatura">
              {MODEL_DEFAULTS.temperature.toLocaleString("pt-BR")}
            </SettingRow>
            <SettingRow label="Fallbacks">
              <span className="flex flex-wrap justify-end gap-1.5">
                {MODEL_DEFAULTS.fallbacks.map((f) => (
                  <Code key={f}>{f}</Code>
                ))}
              </span>
            </SettingRow>
          </div>
          <p className="mt-3 text-xs text-muted-foreground">
            Edição de provedores e chaves — em breve.
          </p>
        </SettingSection>

        {/* 3. Dados & Observabilidade */}
        <SettingSection
          id="dados"
          icon={Database}
          title="Dados & Observabilidade"
          description="Os quatro stores de memória e o provedor de traços."
          state="ready"
        >
          <div className="grid gap-3 sm:grid-cols-2">
            {MEMORY_BACKENDS.map((b) => (
              <div
                key={b.id}
                className="rounded-xl border border-border bg-card p-3"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium text-foreground">{b.engine}</span>
                  <span className="text-xs text-muted-foreground">
                    {BACKEND_ROLE_LABEL[b.role] ?? b.role}
                  </span>
                </div>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {b.responsibilities.slice(0, 3).map((r) => (
                    <Chip key={r}>{r}</Chip>
                  ))}
                </div>
              </div>
            ))}
          </div>

          <Separator className="my-4" />

          <div className="flex items-center justify-between gap-3">
            <div className="min-w-0">
              <p className="font-medium text-foreground">
                Observabilidade · {OBSERVABILITY.provider}
              </p>
              <div className="mt-2 flex flex-wrap gap-1.5">
                {OBSERVABILITY.capabilities.map((c) => (
                  <Chip key={c}>{c}</Chip>
                ))}
              </div>
            </div>
            <Switch
              defaultChecked={OBSERVABILITY.enabled}
              disabled
              aria-label={`${OBSERVABILITY.provider} ativo`}
            />
          </div>
        </SettingSection>

        {/* 4. Conexões */}
        <SettingSection
          id="conexoes"
          icon={Plug}
          title="Conexões"
          description="Superfícies MCP do servidor e conectores de saída."
          state="ready"
        >
          <p className="text-sm font-medium text-foreground">MCP — servidor (entrada)</p>
          <div className="mt-2 grid gap-3 sm:grid-cols-2">
            {MCP_SURFACES.map((s) => (
              <div
                key={s.id}
                className="rounded-xl border border-border bg-card p-3"
              >
                <span className="rounded-full bg-accent px-2 py-0.5 text-xs font-medium text-accent-foreground">
                  {s.label}
                </span>
                <p className="mt-2 text-sm text-muted-foreground">{s.description}</p>
              </div>
            ))}
          </div>

          <Separator className="my-4" />

          <div className="flex items-center justify-between gap-3">
            <div>
              <p className="text-sm font-medium text-foreground">
                Conectores de saída
              </p>
              <p className="mt-1 text-sm text-muted-foreground">
                {CONNECTOR_SUMMARY.connected} conectados · {CONNECTOR_SUMMARY.available}{" "}
                disponíveis · {CONNECTOR_SUMMARY.total} no total
              </p>
            </div>
            <Link
              href="/integrations"
              className="inline-flex shrink-0 items-center gap-1.5 rounded-lg border border-border px-3 py-1.5 text-sm font-medium text-foreground transition-colors hover:bg-muted"
            >
              Ver integrações
              <ExternalLink className="size-3.5" />
            </Link>
          </div>
        </SettingSection>

        {/* 5. Acesso (Auth & RBAC) — planejado */}
        <SettingSection
          id="acesso"
          icon={ShieldCheck}
          title="Acesso"
          description="Autenticação e papéis (RBAC) por Workspace."
          state="soon"
        >
          <p className="text-sm text-muted-foreground">{AUTH_RBAC.description}</p>
          <ul className="mt-3 grid gap-2 sm:grid-cols-2">
            {AUTH_RBAC.items.map((item) => (
              <li
                key={item}
                className="flex items-center gap-2 text-sm text-muted-foreground"
              >
                <Check className="size-4 shrink-0 text-subtle" />
                {item}
              </li>
            ))}
          </ul>
        </SettingSection>

        {/* 6. Políticas (checkpoint & retenção) */}
        <SettingSection
          id="politicas"
          icon={ScrollText}
          title="Políticas"
          description="Retenção de memória e checkpoint operacional."
          state="ready"
        >
          <p className="text-sm font-medium text-foreground">Retenção</p>
          <div className="mt-2 divide-y divide-border">
            {RETENTION_POLICIES.map((p) => (
              <div
                key={p.id}
                className="flex items-center justify-between gap-3 py-2.5"
              >
                <div className="min-w-0">
                  <p className="truncate text-sm font-medium text-foreground">
                    {p.label}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {SCOPE_LABEL[p.scope] ?? p.scope} · {p.store}
                  </p>
                </div>
                <Chip>{p.window}</Chip>
              </div>
            ))}
          </div>

          <Separator className="my-4" />

          <p className="text-sm font-medium text-foreground">Checkpoint</p>
          <ul className="mt-2 space-y-2">
            {CHECKPOINT_POLICIES.map((c) => (
              <li
                key={c}
                className="flex items-start gap-2 text-sm text-muted-foreground"
              >
                <Check className="mt-0.5 size-4 shrink-0 text-success" />
                {c}
              </li>
            ))}
          </ul>
        </SettingSection>
      </div>
    </div>
  );
}
