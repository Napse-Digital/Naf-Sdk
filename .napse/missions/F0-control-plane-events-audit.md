# F0-control-plane-events-audit

Responsabilidade: missão Codex para expor um read model canônico de `Event`
entre core, API, MCP e CLI, preparando a futura página `/logs` sem persistência
real, stack nova ou alterações no frontend.

## Escopo

- Reusar o contrato `Event` existente em `naf_sdk.contracts`.
- Adicionar catálogo F0 in-memory determinístico para eventos de control plane.
- Expor `GET /v1/events` com `operation_id="list_events"`.
- Expor descriptor MCP `napse_list_events` derivado do mesmo operation ID.
- Adicionar CLI `naf events list` com filtros e banner `NAPSE`.
- Atualizar testes, checkpoint, fontes e mapa do repositório.

## Fora de escopo

- Frontend `/logs`.
- Persistência real de eventos/auditoria.
- Streaming, SchedulerSkill, auth real ou adapters concretos.
- Contratos de chat, reservados para `F0-control-plane-chat-contracts`.

## Fontes externas

- Notion e Linear não estão callable nesta sessão Codex via tool registry; usar
  cache local `.napse/` e registrar o bloqueio no checkpoint final.
