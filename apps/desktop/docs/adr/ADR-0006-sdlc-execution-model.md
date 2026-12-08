# ADR-0006: SDLC multi-repositório com LangGraph e Project #1

- **Status:** proposta arquitetural para validação
- **Data:** 2026-12-06
- **Contexto:** Napse Digital coordena sete repositórios e precisa trabalhar em tarefas paralelas, com execução local observável, qualidade consistente e autonomia granular.

## Decisões

1. GitHub Project #1 é o quadro operacional único dos repositórios Napse-Digital. Issues são os work items canônicos; Git continua canônico para código e artefatos versionáveis.
2. Todo pedido passa por intake sem escrita. Antes de criar cada Issue, o planejador classifica repositórios, dependências, critérios de aceite, risco, perfil de entrega, disposição de PR, qualidade e aprovações.
3. A execução multi-repositório usa missão com Issues ligadas. O scheduler coordena um DAG e permite paralelismo em worktrees isoladas; um run escritor por Issue/worktree, com leases e limites de recursos.
4. O padrão de engenharia é configurável por projeto/repositório: `rapid`, `standard`, `strict`. Nenhuma regra local de branch é universalizada.
5. Adotar Conventional Commits, hooks locais `pre-commit`/commit-msg, quality gates no CI e revisão baseada em diff/sha/evidência.
6. LangGraph Python no NAF é o único orquestrador inicial. Temporal fica fora da primeira fase, atrás de uma futura decisão/adaptador se durabilidade e execução distribuída exigirem.
7. Execuções locais são supervisionadas pelo Desktop Main. NAF persiste estado/checkpoints e eventos em SQLite local; SSE + IPC tipado transmite progresso em tempo real ao Renderer.
8. Ações são governadas por grants por ação/recurso/contexto/limites/período. Merge, produção, mudanças destrutivas, permissões, secrets e egress sensível exigem aprovação humana específica, salvo grants explícitos muito delimitados onde permitido.

## Consequências

- O Project #1 concentra o fluxo de trabalho e evita um segundo board.
- O Desktop precisa evoluir de um workspace Git ativo para um registry de múltiplos repositórios.
- O scaffold atual de tasks locais em `.napse/tasks/` torna-se legado de leitura; não recebe novas tarefas.
- SQLite local é estado operacional e projeção, não fonte de verdade de Issues/Project ou código.
- O sistema pode suportar vários runs, mas a capacidade de inferência local é limitada separadamente da quantidade de worktrees.
- O serviço local deve expor apenas loopback e uma API autenticada, nunca diretamente ao Renderer.
- Quality gates rápidos rodam em hooks; suites completas rodam no CI, para não tornar o ciclo de feedback lento.
- Rust pode ser usado no futuro para CLI/cliente, sem duplicar o NAF scheduler/runtime.

## Não objetivos nesta decisão

- Implantar Temporal agora.
- Reescrever Electron ou NAF em Rust.
- Criar novo repositório central.
- Fazer backfill/alterações em Project #1 sem inspecionar sua estrutura atual.
- Ativar workflows, regras de branch, deploys ou auto-merge sem validação específica.

## Evidência e referências

- NAF já usa LangGraph Python no core e tem worker wrapper.
- Desktop já separa Main, Preload e Renderer, com IPC tipado e serviços locais.
- [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
- [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts)
- [LangGraph streaming / HITL](https://docs.langchain.com/oss/python/langgraph/human-in-the-loop)
- [Temporal workflows](https://docs.temporal.io/workflows)
- [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)
