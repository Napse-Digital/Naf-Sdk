# AGENTS.md

> Entrada fina para Codex.
> **A fonte canônica única é `docs/prompts/NAF_SDK_MASTER_PROMPT.md`.**

## Antes de qualquer ação

1. Leia `docs/prompts/NAF_SDK_MASTER_PROMPT.md` na íntegra.
2. Leia `.napse/context/product.md` e `.napse/context/architecture.md`.
3. Leia `.chavess/AGENTS.md`, `.chavess/progress.md` e a task ativa.
4. Consulte `.napse/progress.md` para o estado do NAF.
5. Use Notion/Linear somente quando as ferramentas estiverem disponíveis.

## Regra zero

- Plan Mode antes de código e tarefa Chavess registrada antes de alterações.
- Um único escritor por task; locks em `.napse/locks/<TASK-ID>.lock` quando aplicável.
- Worktree isolado por agente. Nunca compartilhar HEAD/índice em agentes concorrentes.
- Avaliador independente do Generator; nenhuma task é DONE sem gates e evidências.
- Após 3 falhas no mesmo gate, escalar.
- Nunca limpar caches, locks ou contratos operacionais sem evidência de que são descartáveis.
- Não registrar segredos em código, docs, logs ou artefatos.
- Não marcar mocks/stubs/planned como implementados.
- Todo output de implementação e documentação deve seguir o harness Chavess em `.chavess/`.
- Trabalho normal deve ficar em até 5 arquivos por task; migrações mecânicas amplas precisam ser declaradas e avaliadas separadamente.

## Local-only product boundary

- Napse Digital Desktop, Web local, NAF API, workers, agentes, coding runtimes e persistência executam na máquina do usuário.
- Conexões externas são saídas opcionais e explicitamente configuradas: GitHub, OpenRouter, Anthropic/Claude, OpenAI e afins.
- Ollama é acessado localmente.
- Codex e Claude Code são coding runtimes locais, não model providers.
- Não implementar modo de execução hospedada do Napse Digital nem fallback cloud silencioso.
- API/MCP HTTP bindam em loopback por padrão.

## Stack & fronteiras

- Python 3.12 + uv. Monorepo: `packages/{core,cli,connectors,shared,napse-core}`, `apps/{api,mcp,worker,web,desktop}`.
- Chavess upstream: `tooling/chavess`; contrato de engenharia: `.chavess/`.
- Contrato operacional NAF: `.napse/`. Não confundir os dois.
- `apps/mcp` deriva contratos de `apps/api`; nunca inventar contratos paralelos.
- NAF é framework geral. Chavess é toolkit especializada para coding agents.

## Fim

Atualize `.chavess/progress.md`, `.chavess/memory/LEARNINGS.md` e
`.napse/progress.md` conforme o escopo da sessão. Registrar arquivos,
comandos, evidências, bloqueios e próximo agente.
