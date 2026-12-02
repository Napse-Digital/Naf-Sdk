# NAF SDK

**Napse Agent Framework — fundação de criação e orquestração de agentes da Napse.**

> Infra interna agora, com contratos *public-ready* para virar o produto **Cortex** depois. Tudo que tem IA na Napse roda sobre o NAF SDK.

## Ler antes de tudo

1. **`docs/prompts/NAF_SDK_MASTER_PROMPT.md`** — fonte canônica de instruções para Claude Code e Codex.
2. **`.napse/context/product.md`** — síntese de produto.
3. **`.napse/context/architecture.md`** — síntese de arquitetura.
4. **`.chavess/AGENTS.md`** — contrato obrigatório de engenharia Chavess.
5. **Notion** — `NAF SDK — PRD`, `NAF SDK — Especificação Técnica`, `Arquitetura Técnica`.
6. **Linear** — time `Napse`, projeto `Fundação — Decisões de arquitetura`.

## Estrutura

```
packages/
├── core/             # contratos + runtime LangGraph + operacional + SDK skills
├── cli/              # CLI dev/local/CI (`naf`)
├── connectors/       # registry/adapters genéricos de tools/conectores
├── shared/           # utilitários leves não-domínio
└── napse-core/       # Napse Core, gates e adapter Chavess

apps/
├── api/              # FastAPI local /v1/* — adapter REST fino sobre o SDK
├── mcp/              # servidor MCP local — superfícies plataforma + interna
├── worker/           # execução local assíncrona
├── web/              # interface Web servida localmente
└── desktop/          # control plane Electron local (React/TypeScript)

tooling/
└── chavess/          # upstream Chavess Engineering pinned git submodule

.chavess/              # harness de engenharia obrigatório do projeto
.napse/                # contrato operacional/runtime portátil do NAF
tests/{unit, integration, contract, e2e, evals}
infra/{compose, docker, migrations, ci}
docs/{adr, architecture, prompts, runbooks}
```

## Modelo de execução

Napse Digital é um produto local-only: Desktop, Web local, NAF API, workers,
orquestração, agentes, coding runtimes, persistência e histórico executam na
máquina do usuário. Não há modalidade hospedada de execução do Napse Digital.

Local-only não significa offline-only. Processos locais podem chamar APIs
externas quando o usuário configurar e autorizar a conexão, incluindo GitHub,
OpenRouter, Anthropic/Claude e OpenAI. Ollama é acessado pela API local.
Codex e Claude Code são runtimes locais de coding agents, distintos de model
providers. Não existe fallback silencioso de modelo local para cloud.

Detalhes: [Local-First Platform Architecture](docs/architecture/local-first-platform.md).

## Harness obrigatório

Chavess é incorporado em `tooling/chavess` como submodule upstream versionado.
O contrato limpo do projeto vive em `.chavess/`. Todo trabalho de engenharia,
tarefas, avaliação e documentação deve seguir esse harness. `.chavess/` não
substitui `.napse/`: o primeiro governa o processo de construção; o segundo
permanece como contrato de contexto operacional do NAF.

Após clonar:

```bash
git submodule update --init --recursive
cd tooling/chavess
pnpm install
cd ../..
```

## Pré-requisitos

- Python 3.12 (gerenciado por uv).
- uv 0.11+.
- Node.js 24 e pnpm 12.24.0 para `apps/desktop`.
- Node.js 24 e pnpm compatível com o Chavess pinado em `tooling/chavess`.
- Git.

## Setup

```powershell
# Windows — NAF
./.napse/init.ps1
```

```bash
# Unix — NAF
./.napse/init.sh
```

Desktop (após instalar dependências, em `apps/desktop`):

```bash
pnpm install --frozen-lockfile
pnpm run dev
```

## Fases (build cut)

```
F0 → F1 → F2 → { F3 · F4 · F5 } → F6 → F7 → F8
```

Ver detalhes em `docs/prompts/NAF_SDK_MASTER_PROMPT.md` §6.

## Não confundir

| Termo | É | Não é |
|---|---|---|
| **NOF** | Metodologia de operação | Software |
| **Napse Core** | Skills build-time, gates e integração | Runtime geral de agentes |
| **NAF SDK** | Framework geral de agentes, execução e orquestração | Apenas coding agents |
| **Chavess** | Harness/toolkit especializado de engenharia | Runtime geral do NAF |
| **Napse Digital** | Control plane local, Desktop + Web local | SaaS ou runtime hospedado |
| **CortexOS** | Núcleo do IAaaS, **fora deste repo** | NAF SDK |

## Status

🚧 **Consolidação local-first em andamento.** Consulte
`docs/implementation/LOCAL-PLATFORM-MIGRATION.md` e `.chavess/progress.md`.

O NAF SDK é o framework geral para criar e orquestrar agentes em diferentes
domínios. Chavess é uma toolkit especializada que coding agents construídos com
NAF podem utilizar. Napse Digital é a superfície local de comando, supervisão e
governança. A API, CLI e MCP do NAF continuam utilizáveis independentemente do
Electron.
