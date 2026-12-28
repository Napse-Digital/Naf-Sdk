# NAF SDK — repositório legado

**Predecessor histórico do framework de agentes da Napse. Não é a fundação técnica vigente.**

> O NAF atual está em [Napse-Digital/napse-agent-framework](https://github.com/Napse-Digital/napse-agent-framework). O lifecycle de engenharia está em [ALDC](https://github.com/Napse-Digital/ALDC). Este repositório é mantido como referência histórica e não define decisões atuais de runtime, produto ou governança.

## Ler antes de tudo

1. **`.napse/context/project-state.md`** — status histórico deste repositório.
2. **`.napse/context/sources.yaml`** — fontes atuais e autoridades vigentes.
3. **`docs/legacy/napse-workspace/README.md`** — arquivo de proveniência do workspace antigo.
4. **`docs/prompts/NAF_SDK_MASTER_PROMPT.md`** — prompt histórico, não instrução canônica para o NAF atual.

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

## Fases históricas (build cut)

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

Este repositório é histórico e não está no caminho de desenvolvimento do NAF atual. A fase de bootstrap e os nomes/arquiteturas descritos acima registram o projeto predecessor; não representam estado de implementação vigente. Consulte o NAF atual e o ALDC antes de qualquer reutilização. Ver `.napse/progress.md` para o último handoff deste arquivo histórico.
