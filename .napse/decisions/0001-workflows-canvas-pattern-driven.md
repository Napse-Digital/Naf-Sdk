# Decisão 0001 — Canvas de Workflows é pattern-driven (arestas derivadas)

Data: 2026-06-06 · Status: aceita · Origem: sessão `grill-with-docs` (F0-frontend-workflows)

## Contexto

A referência `.temp/fluxos.png` sugere um editor de grafo livre (arrastar blocos,
desenhar arestas arbitrárias). Mas o domínio diz outra coisa:

- O contrato `WorkflowDefinition` (`packages/core/src/naf_sdk/contracts/models.py`)
  é `{ id, name, pattern: WorkflowPattern, version, steps: WorkflowStep[] }`.
- **Não existem arestas no contrato.** A topologia do grafo é construída pelo
  runtime a partir do `pattern`, via 6 builders LangGraph determinísticos em
  `packages/core/src/naf_sdk/runtime/patterns.py` (`create_classify_and_act_graph`,
  `create_fanout_and_synthesize_graph`, etc.).

## Decisão

O canvas `/workflows` é **pattern-driven**, não um editor de DAG livre:

1. O fluxo tem um `WorkflowPattern`; o canvas renderiza a topologia *daquele*
   padrão com os `WorkflowStep` como nós.
2. **Arestas são render-only**, calculadas por `deriveFlow(def)` a partir do
   `pattern` — nunca persistidas nem enviadas ao backend (sem shape paralelo).
3. Edição em F0: selecionar nó → editar config; adicionar bloco da paleta (anexa
   um `WorkflowStep`); trocar o fluxo ativo. `nodesConnectable={false}`.
4. Autoria de arestas arbitrárias fica **adiada** até (e se) o contrato ganhar um
   campo de grafo — isso seria uma missão de contrato do Codex, não do frontend.

## Consequências

- Frontend permanece contract-true; quando existir `GET /workflows`
  (`list_workflows`, missão Codex `F0-control-plane-workflows-readmodel`), o canvas
  troca o mock por client sem mudar o shape.
- Se o produto exigir DAG livre no futuro, reabrir esta decisão + criar contrato
  de grafo (arestas) no core primeiro.

## Alternativa rejeitada

Editor de arestas livre agora: rejeitado por inventar um shape que o backend não
consome (anti-pattern "contratos paralelos").

## Relacionada

- [[0002-settings-control-plane-config]] — aplica a mesma postura contract-first:
  contrato novo (ex.: `ControlPlaneConfig`) é missão do Codex, não invenção do frontend.
