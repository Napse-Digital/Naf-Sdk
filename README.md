# NAF — Napse Agent Framework

Fundação técnica da Napse para contratos, memória governada, skills, workflows e execução de agentes.

> **Instruções vigentes:** `docs/prompts/NAF_SDK_MASTER_PROMPT_2026-12-08.md`  
> **Especificação técnica reconciliada:** `docs/architecture/NAF-TECHNICAL-SPEC-RECONCILED-2026-12-08.md`  
> **Estado de execução:** `.napse/progress.md`

`docs/prompts/NAF_SDK_MASTER_PROMPT.md` permanece no repositório como histórico; não é a instrução vigente.

## Fronteiras

| Componente | Responsabilidade |
|---|---|
| NOF | Metodologia operacional; especifica, não executa |
| Coordinator | Coordena/decompõe missões segundo policy e escopo |
| NAF | Framework genérico de agentes, skills, memória e workflows |
| Napse Core | Processo/harness de construção e gates em build time |
| Chavess | Toolkit opcional e especializada para engenharia de software |
| Napse Digital Desktop | Control plane humano local; não é o runtime NAF |
| CortexOS | Visão futura, fora do código atual do NAF |

Regra: **NOF especifica · Coordinator decide · NAF Runtime executa.**

## Estrutura

```text
packages/
├── core/             # contratos, memória, runtime, skills e workflows
├── cli/              # CLI naf
├── connectors/       # adapters genéricos
├── shared/           # utilitários compartilhados
└── napse-core/       # Napse Core e integração de harness

apps/
├── api/              # FastAPI
├── mcp/              # descritores MCP/paridade REST; binding real pendente
├── worker/           # execução assíncrona/coding-agent em evolução
├── web/              # interface local
└── desktop/          # Desktop Electron vendorizado nesta árvore

tooling/chavess/       # upstream opcional de engenharia
.napse/                # missões, decisões, progresso e contexto operacional
tests/{unit,integration,contract,e2e,evals}
infra/{compose,docker,migrations,ci}
docs/{adr,architecture,prompts,runbooks}
```

Existe também o repositório separado `Napse-Digital/napse-digital-desktop`. A relação/autoridade entre ele e `apps/desktop` ainda exige decisão explícita; não remover ou sincronizar cópias por suposição.

## Estado técnico conhecido — 2026-12-08

- F4.1 e F4.2 integradas: registry/contratos e seis skills (Context, Memory, Search, Policy, Audit, Tooling).
- F4.3 Task 3.1 (RetrievalConfig) integrada pela PR #13.
- F4.3 Task 3.2 (WorkflowCompiler) integrada pela PR #14 em 2026-12-06.
- CI do merge da PR #14 passou em lint/typecheck/unit, contrato REST↔MCP e integração Docker Compose.
- F4.3 Tasks 3.3 e 3.4, F4.4 e F4.5 permanecem pendentes.
- API, MCP, auth, router LLM, evals e tracing têm limitações importantes; consulte a especificação técnica reconciliada antes de fazer claims.
- PR #17 (intake) e PR #21 (Deep Agents) são drafts; não contar como funcionalidade mergeada.

## Modelo de execução

NAF/Napse Digital é local-first/local-only para execução interna. Integrações externas podem existir quando explicitamente configuradas e autorizadas. Nenhum fallback local→cloud silencioso. O padrão de engenharia é R$0 de infraestrutura; qualquer custo externo exige aprovação e limite explícitos.

Provedores de coding runtime (Codex/Claude Code) são separados de model providers (Ollama ou APIs compatíveis). Chavess é opcional e não é obrigatório para usar o NAF.

## Setup

Python 3.12 e uv são usados pelo monorepo. Node.js/pnpm são necessários para `apps/desktop` e `apps/web`.

```powershell
./.napse/init.ps1
```

```bash
./.napse/init.sh
```

## Qualidade

O CI executa formatação/lint, Pyright, testes unitários, paridade REST↔MCP e integração Docker Compose. A evidência e a data do último CI precisam ser consultadas no GitHub; documentação e mock não substituem execução.

## Governança de execução

- GitHub `Napse-Digital` é a fonte de verdade para specs, decisões, políticas, código, testes e evidências.
- GitHub Issues/Projects registram tarefas e execução.
- **Linear não é utilizado neste fluxo.** Referências `NAPSE-*` remanescentes são históricas.
- Notion antigo deve ser tratado como arquivo/fonte histórica; não deve sobrepor a documentação GitHub.

## Workflow trunk-only

Este repositório usa o fluxo trunk-only descrito nos hooks do Git. Instale os hooks uma vez por clone e siga o gate antes de criar commit/push. Nunca force-push. Trabalho de documentação/reconciliação em branch isolada deve ser revisado antes de ser incorporado à `main`.

```bash
git config core.hooksPath .githooks
```
