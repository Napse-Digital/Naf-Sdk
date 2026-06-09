# CLAUDE.md

> Entrada fina para Claude Code.
> **A fonte canônica única é `docs/prompts/NAF_SDK_MASTER_PROMPT.md`.**

## Antes de qualquer ação

1. Leia `docs/prompts/NAF_SDK_MASTER_PROMPT.md` na íntegra.
2. Leia `.napse/context/product.md` e `.napse/context/architecture.md`.
3. Cheque `.napse/progress.md` para o estado atual.
4. Cheque Linear (time Napse) e Notion (`NAF SDK — PRD`, `NAF SDK — Especificação Técnica`) para fontes vivas.

## Regra zero

- **Plan Mode antes de código.** Sem plano aprovado, não editar arquivos.
- **Um único escritor por task** — cria `.napse/locks/<TASK-ID>.lock` antes de editar.
- **Worktree isolado por agente.** Codex e Claude Code não podem compartilhar o mesmo checkout/HEAD/índice enquanto trabalham em paralelo; use `git worktree` ou clone separado.
- **Higiene de cache validada.** O agente principal só limpa cache após provar inutilidade: listar candidatos, classificar como derivável/descartável, confirmar que não está stageado nem serve continuidade, e só então remover. Nunca limpar `.napse/`, lockfiles, `.venv`, `node_modules` ou artefatos necessários.
- **Após 3 falhas no mesmo gate, escalar.** Não fique em loop.
- **Eval obrigatório por agente.** Sem manifesto, casos, baseline e PASS, não ativar/liberar agente.
- **Fim de sessão exige checkpoint** em `.napse/progress.md` e `.napse/context/sources.yaml`.
- **Cada agente atualiza sua própria task no Notion e no Linear** quando as tools estiverem callable; não centralizar state-sync externo em outro agente.
- **Estado sincronizado sem drift.** Ao fim de cada tarefa, o agente move o *status* da própria issue no Linear (Backlog→In Progress→In Review→Done conforme o que entrou em `main`) e atualiza o Notion, além do comentário assinado. Linear e Notion devem refletir o que está em `main`; respeitar a ordem de fonte da verdade (Notion > Linear > ADRs > código > `.napse`). **Issue com slice em `main` não fica em Backlog.**
- **Fim de sessão descreve o próximo agente** com owner, branch, missão, escopo, áreas, gates e bloqueios.
- **Fim de sessão cruza Codex/Claude**: escreva o que entregou para o par e gere a próxima missão dele; espere o output do par trazer a sua próxima missão.
- **Done exige merge em `main` e push de `main`**; se falhar, registrar bloqueio e próximo agente.

## Stack & fronteiras

- Python 3.12 + uv. Monorepo: `packages/{core, cli, connectors, shared, napse-core}`, `apps/{api, mcp, worker, web}`, `agents/knowledge-management`.
- Regra de ouro: **NOF especifica · AgentCortex decide · Runtime executa.**
- `apps/mcp` deriva contratos de `apps/api`. Nunca inventar paralelos.

## Não confundir

- `Napse Core skills` (`/grill-me`, `/tdd`…) → metodologia build-time, em `packages/napse-core`.
- `SDK skills` (MemorySkill, ContextSkill…) → unidades runtime do NAF SDK, em `packages/core`.
- `Cortex engines` (MemoryCortex, AgentCortex…) → product-facing do CortexOS, **fora deste repositório**.

## Skills do Napse Core (build-time, este projeto)

Estão sendo construídas em `packages/napse-core/`. Use as que já existirem; **não chame uma skill que ainda não foi materializada** — em vez disso, propor sua criação como task.

## Fim

Para tudo mais, **ver o master prompt**.
