# tests/contract

Contratos cruzados:

- **REST ↔ MCP**: para cada operation ID do `naf-api`, existe uma tool MCP correspondente no `naf-mcp` com mesmo shape de payload/response.
- Gate `contract_rest_mcp` no CI bloqueia se o `naf-mcp` divergir do `naf-api`.

**Regra**: nunca inventar nomes MCP novos. Derivar dos operation IDs canônicos.
