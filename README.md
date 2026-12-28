# NAF SDK

**Napse Agent Framework — fundação de criação e orquestração de agentes da Napse.**

> Infra interna agora, com contratos *public-ready* para virar o produto **Cortex** depois. Tudo que tem IA na Napse roda sobre o NAF SDK.

## Ler antes de tudo

1. **`docs/prompts/NAF_SDK_MASTER_PROMPT.md`** — fonte canônica de instruções para Claude Code e Codex.
2. **`.napse/context/product.md`** — síntese de produto.
3. **`.napse/context/architecture.md`** — síntese de arquitetura.
4. **Notion** — `NAF SDK — PRD`, `NAF SDK — Especificação Técnica`, `Arquitetura Técnica`.
5. **Linear** — time `Napse`, projeto `Fundação — Decisões de arquitetura`.

## Estrutura

```
packages/
├── core/             # contratos + runtime LangGraph + operacional + SDK skills
├── cli/              # CLI dev/local/CI (`naf`)
├── connectors/       # registry/adapters genéricos de tools/conectores
├── shared/           # utilitários leves não-domínio
└── napse-core/       # Harness, NOF, missões, tasks, gates, state-sync

apps/
├── api/              # FastAPI /v1/* — adapter REST fino sobre o SDK
├── mcp/              # servidor MCP — adapter MCP fino sobre o SDK (superfícies plataforma + interna)
├── worker/           # execução assíncrona
└── web/              # frontend/control plane visual (Claude; stack pendente)

agents/
└── knowledge-management/   # primeiro agente específico do NOF (F8)

tests/{unit, integration, contract, e2e, evals}
infra/{compose, docker, migrations, ci}
docs/{adr, architecture, prompts, runbooks}
.napse/                # cache de continuidade da implementação
```

## Pré-requisitos

- Python 3.12 (gerenciado por uv).
- uv 0.11+.
- Docker (para Compose: postgres, redis, qdrant, neo4j, gotrue, langfuse).
- Git.

## Setup

```powershell
# Windows
./scripts/bootstrap/naf-sdk-init.ps1
```

```bash
# Unix
./scripts/bootstrap/naf-sdk-init.sh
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
| **Napse Core** | Skills build-time (`/grill-me`, `/tdd`…) | SDK skills |
| **NAF SDK** | Este projeto: runtime + operacional + SDK skills | Produto |
| **SDK skills** | MemorySkill, ContextSkill, ToolingSkill… | Cortex engines |
| **CortexOS** | Núcleo do IAaaS, **fora deste repo** | NAF SDK |

## Arquivos legados preservados

A antiga árvore operacional .napse (decisões, políticas, missões, evals e configuração) foi preservada em [docs/legacy/napse-workspace](docs/legacy/napse-workspace). Ela documenta a arquitetura histórica do SDK e não representa a arquitetura atual da Napse. O .napse atual é apenas cache de implementação.

## Status

🚧 **Missão 0 — Bootstrap em andamento.** Ver `.napse/progress.md`.

O NAF SDK é o framework geral para criar e orquestrar agentes em diferentes domínios.
Chavess é uma toolkit especializada de engenharia de software que um coding agent
construído com NAF pode utilizar; não é o runtime geral do NAF nem seu control plane.
O Napse Digital Desktop é o control plane visual do usuário. O NAF expõe capacidades
reutilizáveis de agentes, workflows, memória e ferramentas por API, SDK e MCP.
