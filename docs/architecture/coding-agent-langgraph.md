# Coding Agent LangGraph

## Visão geral

O primeiro agente de codificação do NAF é o `Napse Core Coordinator`: um grafo
LangGraph Python local-first que entende missões, graphifica o repo, recupera
memória, monta um context pack governado e roteia para Codex ou Claude.

## Fluxo textual

```text
mission/task
↓
mission_ingress
↓
understand_scope
↓
graphify_context
↓
retrieve_memory
↓
build_context_pack
↓
route_worker
├── codex_worker
└── claude_worker
↓
merge_results
↓
run_evals
↓
write_episode_memory
```

## Nós do grafo

- `mission_ingress`: normaliza missão JSON/YAML.
- `understand_scope`: classifica backend, frontend, shared, memory, CLI, MCP,
  worker, infra, docs ou evals.
- `graphify_context`: gera `.napse/context/repo-graph.json` e
  `.napse/context/repo-understanding.json`.
- `retrieve_memory`: valida cache ativo e recupera memória governada.
- `build_context_pack`: separa decisões ativas, contexto confiável, referências
  externas e warnings stale.
- `codex_worker`: MVP stub que gera plano técnico e preserva ownership Codex.
- `claude_worker`: MVP stub que escreve handoff em `.napse/missions/handoffs/`.
- `run_evals`: smoke de retrieval, escopo, stale decision, prompt injection e
  roteamento.
- `write_episode_memory`: grava resumo em `.napse/memory/episodes/`.

## State schema

`CodingAgentState` contém missão, task, repo graph, módulos impactados,
retrieval query, memória recuperada, context pack, target agent, resultados
Codex/Claude, eval result, policy result, episódio, próximos passos e erros.

## Graphify

`Graphify` transforma arquivos locais em módulos, arquivos, testes e docs. A
inferência de impacto usa caminhos e palavras-chave da missão. O objetivo é
montar contexto suficiente para execução local e CI sem depender de LLM.

## Roteamento Codex/Claude

Codex recebe backend, API, CLI, MCP, worker, core, conectores, memória, infra e
evals. Claude recebe frontend, UI, páginas, design system e NAF Studio. Escopo
shared gera decisão compartilhada e pode produzir handoff.

## Caminho CI/CD

O comando `naf mission run <file>` já executa o grafo localmente. Em CI, o
mesmo comando pode rodar após `naf understand repo`, `naf graphify repo`,
`naf memory index`, `naf policy check` e `naf eval run`.

