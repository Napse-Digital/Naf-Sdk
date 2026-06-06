<!--
  DESIGN.md — Design system do control plane visual da Napse.
  Responsabilidade: fonte única das decisões de UI (marca, cores, tipografia,
  componentes, motivos e estados) extraídas das referências em `.temp/`.
  Regra: linguagem de produto Napse. NUNCA expor o nome interno do framework na UI.
-->

# Napse — Design System (Frontend Control Plane)

> Extraído das referências visuais fornecidas pelo usuário (`.temp/landing.png`,
> `tela.png`, `chat.png`, `integracao.png`, `orquestracao.png`, `fluxos.png`,
> `mamoria.png` + assets de marca). Este documento precede o código e governa
> todas as telas. Atualizar sempre que a direção visual evoluir.

## 1. Princípios

1. **Napse-facing.** A UI fala a linguagem do produto **Napse**. A nomenclatura
   interna do framework fica restrita a CLI/backend/docs técnicas — nunca aparece na tela.
2. **Control plane, não orquestrador.** O frontend **observa, configura e opera**
   sobre contratos de `apps/api`/`apps/mcp`. Sem lógica de orquestração paralela.
3. **Claro, denso e calmo.** Fundo quase branco, muito respiro, acento verde
   pontual. Densidade de dashboard sem ruído visual.
4. **Estado sempre explícito.** Toda superfície com dados representa
   `loading/empty/ready/blocked/degraded/error/permission_denied`.
5. **Contract-first.** Dados mockados são tipados e rastreáveis aos contratos
   (`packages/core/src/naf_sdk/contracts/models.py`). Mock é ponte, não invenção.

## 2. Marca

- **Wordmark:** `napse` em minúsculas, cinza-grafite, fonte arredondada; tagline
  opcional `DIGITAL SOLUTIONS` em tracking largo.
- **Símbolo (mark):** trefoil de três lóbulos arredondados (forma de hélice/clover)
  em **verde vidro com brilho**. Recriado como SVG (`components/brand/Logo.tsx`).
- **Agente:** figura astronauta de traje branco com o trefoil verde no peito,
  capacete branco e viseira escura, sobre fundos claros/mint. Uso: heros e
  destaques de seção (`agent-background-claro*.png`).
- **Não fazer:** distorcer o mark, usar o agente sobre fundos escuros saturados,
  ou escrever nomenclatura interna do framework em qualquer copy visível.

## 3. Cores

Tema **claro primeiro** (dark mode é trabalho futuro). Tokens expostos como
CSS variables e mapeados no Tailwind (`--background`, `--primary`, …).

### Primárias (emerald)
| Token | Hex | Uso |
|---|---|---|
| `primary` | `#10B981` | CTAs, estados ativos, nós do grafo, métricas positivas |
| `primary-hover` | `#059669` | hover/pressed de CTAs |
| `primary-foreground` | `#FFFFFF` | texto sobre verde |
| `accent-mint` | `#6EE7B7` | brilho do mark, realces |
| `accent-soft` | `#D1FAE5` | fundo de chips de ícone, badges, highlights |

### Neutros
| Token | Hex | Uso |
|---|---|---|
| `background` | `#F6F9F8` | fundo da aplicação (branco com leve tom mint) |
| `card` | `#FFFFFF` | cards, painéis, sidebar |
| `foreground` | `#0F172A` | títulos, texto forte (slate-900) |
| `muted-foreground` | `#64748B` | texto secundário (slate-500) |
| `subtle` | `#94A3B8` | placeholders, legendas (slate-400) |
| `border` | `#E6EDEA` | bordas suaves de cards e divisórias |
| `ring` | `#10B981` | foco de teclado (acessibilidade) |

### Semânticas
| Token | Hex | Uso |
|---|---|---|
| `success` | `#10B981` | OK/PASS, tendência positiva |
| `warning` | `#F59E0B` | atenção/degraded |
| `danger` | `#EF4444` | erro/BLOCKED/falha de gate |
| `info` | `#0EA5E9` | informativo/neutro |

> Tendências de custo (ex. `-70%`) são **positivas** → exibidas em verde, não vermelho.

## 4. Tipografia

- **Fonte UI:** Inter via `next/font` (fallback system-ui). Wordmark é SVG, não texto.
- **Escala** (desktop):

| Papel | Tamanho | Peso | Tracking |
|---|---|---|---|
| Display (hero) | 56px / 3.5rem | 700 | -0.02em |
| H1 página | 28–32px | 700 | -0.01em |
| H2 seção | 20–24px | 600 | normal |
| Card title | 15–16px | 600 | normal |
| Body | 15px / 0.9375rem | 400 | normal |
| Small/legenda | 13px / 0.8125rem | 400–500 | normal |

- Headlines podem ter a **segunda linha em verde** (ver hero da landing:
  "…COM **AGENTES INTELIGENTES**").

## 5. Forma, espaço e elevação

- **Raios:** `--radius` base `0.875rem`. Cards `rounded-2xl`; botões `rounded-xl`/
  pills `rounded-full`; inputs `rounded-lg`.
- **Sombras (suaves):**
  - `shadow-card`: `0 1px 2px rgba(16,24,40,.04), 0 1px 3px rgba(16,24,40,.06)`
  - `shadow-pop`: `0 8px 24px rgba(16,24,40,.10)` (popovers, dialogs)
- **Espaçamento:** grid base 4px; gutters de seção 24–32px; padding de card 20–24px.
- **Chips de ícone:** quadrado `rounded-xl` com fundo `accent-soft` e ícone verde.

## 6. Componentes (shadcn/ui)

Base shadcn/ui (Radix) estilizada com os tokens acima. Mapeamento:

- `Button` (variants: `primary` verde, `outline`, `ghost`, `subtle`).
- `Card` / `StatCard` (número grande + label + tendência).
- `Input`, `Select`, `Textarea`, `Switch`, `Tabs`, `Badge`, `Avatar`.
- `Dialog`, `Sheet` (painel lateral de detalhe), `DropdownMenu`, `Tooltip`.
- `Table` (listas densas: agentes, execuções, integrações, memórias).
- `Sidebar` + `Topbar` (shell — ver §8).
- Composições próprias: `NodeGraph` (§7), `StatRow`, `StatusPill`, `EmptyState`,
  `BlockedState`, `AgentHero`.

Todo componente novo abre com um comentário de responsabilidade (1 linha).

## 7. Motivo recorrente: node-graph

Grafo de **nós verdes conectados por curvas** é a assinatura visual do produto.
Aparece em: orquestração (canvas), fluxos (canvas editável), integrações
(ecossistema radial) e memória (arquitetura = **Postgres · Redis · Qdrant · Neo4j**).

- Implementado com **@xyflow/react** (React Flow).
- Nós: card branco `rounded-xl`, borda suave, ícone-chip verde, título + subtítulo;
  nó ativo com anel/realce verde. Arestas: curvas suaves cinza→verde, com seta.
- Canvas de fluxos: paleta de blocos à esquerda, nós no centro, painel de config
  do nó à direita.

## 8. App shell (control plane)

```
┌────────────┬─────────────────────────────────────────────┐
│  napse     │  Topbar: título · breadcrumb/status · busca  │
│            │          · notificações · ações (CTA verde)  │
│  Visão     ├─────────────────────────────────────────────┤
│  geral     │                                             │
│  Agentes   │   Conteúdo (stats / grafo / tabelas)        │  ◄ painel
│  Agenda    │                                             │    de
│  Chat      │                                             │    contexto
│  Orquestr. │                                             │    (direita,
│  Fluxos    │                                             │    opcional)
│  Memória   │                                             │
│  Integraç. │                                             │
│  Logs      │                                             │
│  Config.   │                                             │
│ ───────    │                                             │
│  [user]    │                                             │
└────────────┴─────────────────────────────────────────────┘
```

- **Sidebar:** branca, item ativo com fundo `accent-soft` + texto/ícone verde +
  barra verde à esquerda. Logo no topo, perfil do usuário no rodapé.
- **Topbar:** título da página + chips de status/ambiente; busca; sino; CTA verde.
- **Painel de contexto (direita):** detalhe do item selecionado (agente, integração,
  nó do fluxo, memória) — `Sheet`/coluna fixa.

## 9. Estados de UX (obrigatórios)

| Estado | Tratamento |
|---|---|
| `loading` | skeletons (não spinners isolados) |
| `empty` | `EmptyState` com ícone, frase e ação primária |
| `ready` | conteúdo normal |
| `blocked` | `BlockedState`: **causa + evidência + ação necessária** (ex.: eval ausente) |
| `degraded` | banner âmbar não-bloqueante |
| `error` | mensagem + retry; nunca tela branca |
| `permission_denied` | explica o que falta e quem libera |

## 10. Acessibilidade

- Contraste AA mínimo; verde sobre branco usa `#059669` para texto.
- Foco visível (`ring` verde) em todos os interativos.
- Navegação por teclado nos menus/dialogs (Radix garante a base).
- Ícones decorativos com `aria-hidden`; ações com `aria-label`.

## 11. Inventário de assets (`apps/web/public/brand/`)

| Origem `.temp/` | Destino | Uso |
|---|---|---|
| `agent-background-claro*.png` | `brand/agent-*.png` | hero landing, destaques |
| `background.png` | `brand/bg.png` | textura de fundo de seção |
| `napse-logo-in-background.png` | `brand/logo-lockup.png` | login/splash |

Wordmark e mark também existem como **SVG** em `components/brand/` (preferidos em UI).

## 12. Stack & convenções

- Next.js 15 (App Router) · React 19 · TypeScript · Tailwind v4 · shadcn/ui.
- `@xyflow/react` (grafos/canvas) · FullCalendar (agenda) · lucide-react (ícones).
- Rotas: `app/(marketing)/` (landing, login) · `app/(app)/` (control plane).
- `lib/mocks/` tipado e comentado com o contrato de origem.
- pnpm. Scripts: `dev`, `build`, `lint`, `typecheck`.

## 13. Inventário de telas (ordem de construção)

1. `/` Landing · 2. `/login` · 3. `/dashboard` (Visão geral) · 4. `/agents` ·
5. `/agenda` (FullCalendar) · 6. `/chat` · 7. `/integrations` ·
8. `/workflows` (canvas) · 9+. `/memory`, `/logs`, `/settings`.
