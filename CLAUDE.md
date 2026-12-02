# CLAUDE.md

> Entrada fina para Claude Code.
> **A fonte canônica única é `docs/prompts/NAF_SDK_MASTER_PROMPT.md`.**

## Antes de qualquer ação

1. Leia `docs/prompts/NAF_SDK_MASTER_PROMPT.md`.
2. Leia `.napse/context/product.md` e `.napse/context/architecture.md`.
3. Leia `.chavess/AGENTS.md`, `.chavess/progress.md` e a task ativa.
4. Consulte `.napse/progress.md` para o estado do NAF.

## Regra zero

- Use Chavess como harness obrigatório para toda implementação e documentação.
- Uma missão/tarefa aprovada deve anteceder a escrita; registre progresso e gates.
- Use worktree isolado; nunca edite o mesmo checkout de outro agente em paralelo.
- Avaliação independente; não declare DONE sem executar gates e registrar evidências.
- Não ultrapasse o escopo da task; até 5 arquivos por tarefa regular. Migração mecânica maior requer task explícita.
- Após 3 falhas no mesmo gate, escale.
- Não exponha secrets em arquivos, logs, context packs ou artefatos.
- Não trate telas planejadas, mocks ou stubs como integrações reais.

## Local-only product boundary

Napse Digital executa Desktop, Web local, NAF API, workers, agentes, coding
runtimes e persistência na máquina do usuário. Não construir modo hospedado.
Conexões externas opcionais são APIs de saída iniciadas localmente (GitHub,
OpenRouter, Anthropic/Claude, OpenAI). Ollama é local. Codex e Claude Code são
runtimes locais, não model providers. Sem egress cloud silencioso.

## Separação de contratos

- `.chavess/`: engenharia, tarefas, gates, memória do harness.
- `.napse/`: contexto e estado operacional do NAF.
- `tooling/chavess`: upstream de Chavess pinned.
- NAF: framework geral de agentes; Chavess: toolkit de engenharia para coding agent.

## Fim

Atualize os checkpoints Chavess e NAF e descreva o próximo agente/branch,
escopo, gates e bloqueios.
