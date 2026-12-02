# `napse-core`

Capacidades internas de engenharia e operação construídas sobre o NAF SDK.

## Responsabilidade

- Contratos e papéis de agentes build-time (Planner, Generator, Evaluator, Fixer).
- Missões, tasks, gates, evals e checkpoints.
- Adapter NAF-facing para o Chavess Engineering CLI em `chavess_adapter.py`.
- Tradução de operações de harness para chamadas locais allowlisted; sem shell e
  sem autoridade implícita para habilitar modo autônomo.

## Chavess

O código upstream pinado vive em `tooling/chavess`; o contrato deste projeto
vive em `.chavess/`. O adapter verifica o submodule e executa o CLI com o
workspace local como `--cwd`. As operações disponíveis incluem inicialização,
auditoria, criação/listagem de missões e tasks, planejamento, gates e avaliação.

O adapter bloqueia `--command`, `--ai`, `--mode`, flags de daemon/servidor e
opções de override reservadas. A camada de política do NAF continua responsável
por conceder permissões e exigir aprovação antes de execuções sensíveis.

## Separação de contratos

- `.chavess/`: harness de engenharia, tasks, gates, memória de build e progresso.
- `.napse/`: contexto operacional e checkpoints do NAF.
- `packages/napse-core`: adaptação e contratos internos Napse.
- `packages/core`: framework geral de agentes; não depende de Chavess para
  agentes de pesquisa, mídia ou operações.

## Evals

Todo agente precisa de manifesto, casos, baseline e PASS antes de ativação ou
release. O Evaluator é independente do Generator e não corrige o próprio achado.

## Autoconstrução

Agentes que alteram o próprio NAF trabalham em branch/worktree isolada. O
processo ativo não pode sobrescrever o runtime que executa sua missão. Diffs,
gates e evidências precedem aprovação e promoção do código.
