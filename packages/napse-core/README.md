# napse-core

Capacidades internas de engenharia e operação construídas sobre o NAF SDK.

## Responsabilidade

- Contratos e papéis de agentes build-time (Planner, Generator, Evaluator, Fixer).
- Missões, tasks, gates, evals e checkpoints.
- Adapter NAF-facing opcional para o Chavess Engineering CLI.
- Tradução de operações de harness para chamadas locais allowlisted; sem shell e
  sem autoridade implícita para habilitar modo autônomo.

## Chavess opcional

O código upstream vendorizado vive em tooling/chavess. O adapter pode invocá-lo
quando estiver instalado, mas sua ausência não bloqueia NAF, Desktop, Web,
construção de agentes ou os fluxos normais de desenvolvimento.

O estado operacional do harness é gerado localmente em .chavess/ e pode ser
descartado. O adapter usa explicitamente .chavess/state.sqlite, allowlist,
argumentos separados, shell=False e timeouts limitados. Ele não cria agentes
nem mantém identidade, capacidades ou memória persistente.

## Separação de contratos

- NAF SDK: identidade, construção, runtime, governança e memória persistente
  dos agentes.
- .napse/: contexto operacional durável, decisões, missões e memória do NAF.
- .chavess/: estado temporário local e reconstruível do harness opcional.
- packages/core: framework geral de agentes; não depende de Chavess para
  agentes de pesquisa, mídia ou operações.

## Evals

Todo agente precisa de manifesto, casos, baseline e PASS antes de ativação ou
release. O Evaluator é independente do Generator e não corrige o próprio achado.

## Autoconstrução

Agentes que alteram o próprio NAF trabalham em branch/worktree isolada. O
processo ativo não pode sobrescrever o runtime que executa sua missão. Diffs,
gates e evidências precedem aprovação e promoção do código.
