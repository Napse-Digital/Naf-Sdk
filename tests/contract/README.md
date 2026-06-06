# tests/contract

Contratos cruzados:

- **REST ↔ MCP**: para cada operation ID de `apps/api`, existe uma tool MCP correspondente em `apps/mcp` com mesmo shape de payload/response.
- Gate `contract_rest_mcp` no CI bloqueia se `apps/mcp` divergir de `apps/api`.

**Regra**: nunca inventar nomes MCP novos. Derivar dos operation IDs canônicos.
