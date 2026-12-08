# NAF SDK — Progress Snapshot

**Atualizado:** 2026-12-08  
**Branch canônica:** `main`  
**HEAD remoto verificado:** `fe3ae8d26c13768bf4592abfe0fd3162bd6883ea`  
**CI de referência:** `47707989703` — sucesso em lint/typecheck/unit, contrato REST↔MCP e integração Docker Compose.

> O diário antigo de 2026-06-04 a 2026-12-03 foi preservado em `docs/archive/NAF-PROGRESS-SNAPSHOT-2026-12-03.md`. Este arquivo é o estado operacional vigente; não usar o snapshot arquivado para inferir a tarefa atual.

## Estado atual verificado

- F4.1 — Skill Contract e Registry: 4/4 tasks integradas.
- F4.2 — seis NAF Skills: 6/6 tasks integradas.
- F4.3 — Workflow Compiler e Runner: Task 3.1 RetrievalConfig e Task 3.2 WorkflowCompiler integradas (PRs #13 e #14).
- F4.3 — Tasks 3.3 (lifecycle de WorkflowRun/WorkflowStepRun) e 3.4 (DI/modo determinístico) ainda pendentes.
- F4.4 — persistência e superfícies: planejada.
- F4.5 — integração e validação: planejada.
- PR #17 — task intake multi-repo: draft aberto; não é funcionalidade integrada.
- PR #21 — Deep Agents: draft de pesquisa/planejamento; nenhuma adoção de runtime foi mergeada.
- Auth/API keys, router LLM geral, MCP server real e tracing Langfuse ativo não foram comprovados no código atual.

## Entregas integradas recentes

- PR #13 (merge 2026-12-03): `RetrievalConfig` tipado, versionado e com IDs lógicos resolvidos por adapters injetados.
- PR #14 (merge 2026-12-06): `WorkflowCompiler` pattern-driven, usando os seis builders LangGraph existentes, com validação de roles/steps e DI.
- CI do merge PR #14: lint/typecheck/unit, contrato REST↔MCP e Docker Compose integration passaram no run `47707989703`.
- F4.2: ContextSkill, MemorySkill, SearchSkill, PolicySkill, AuditSkill e ToolingSkill integradas.
- Memória: Postgres, migrations/RLS, Redis, adapters Qdrant/Neo4j, context packs e busca híbrida existem; providers opcionais devem ser avaliados separadamente.

## Próximo trabalho técnico

1. F4.3 Task 3.3 — modelar transições e estado de WorkflowRun/WorkflowStepRun.
2. F4.3 Task 3.4 — factories/DI determinísticos para skills, providers, retrievers, policy, audit, tools, clock e checkpointer.
3. Em seguida, F4.4 e F4.5, mantendo contratos REST/MCP/CLI/worker derivados das mesmas definições.
4. Auth, MCP real, router LLM, eval runner geral e tracing real permanecem gates separados; não os assumir como entregues por infraestrutura/documentação.

## Autoridade e sincronização

- GitHub `Napse-Digital` é a fonte de verdade de specs, código, políticas, decisões e estado.
- GitHub Issues/Projects registram execução.
- Linear não é utilizado. IDs `NAPSE-*` são históricos.
- Notion é arquivo de origem; não fazer sync operacional externo.
- `.napse/` mantém contexto e missões do NAF, sem competir com o GitHub.

## Estado local não verificado

O GitHub remoto não expõe o estado de worktrees locais, alterações não commitadas ou bancos SQLite locais. Antes de reutilizar/remover worktrees, arquivos temporários ou `.chavess/`, executar preflight local e classificar cada item. Nenhuma limpeza local foi feita nesta auditoria.

## Fronteiras

- NAF: framework genérico de agentes.
- Napse Core: harness/processo build-time.
- Chavess: toolkit opcional de engenharia de software.
- Napse Digital Desktop: control plane humano; separado do NAF Runtime.
- CortexOS: futuro; nenhuma extração é autorizada por esta atualização.

## Próxima missão

```yaml
next_agent:
  owner: unassigned
  branch: main
  mission: F4.3 Task 3.3 — WorkflowRun and WorkflowStepRun lifecycle
  scope: explicit and idempotent lifecycle transitions, timestamps, attempt, redacted output/error, checkpoint reference, timeout/cancel/policy-block mapping and safe recovery
  required_gates:
    - uv run ruff format --check .
    - uv run ruff check .
    - uv run pyright
    - uv run pytest -q
    - REST-MCP contract tests when contracts/surfaces change
    - Docker Compose integration when persistence/runtime wiring changes
  blockers:
    - inspect local git status and worktrees before implementation
    - no Linear sync
    - no external API spend or egress without explicit authorization
```
