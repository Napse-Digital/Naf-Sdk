# `apps/mcp` (`naf-mcp`)

Servidor MCP da Napse. **Adapter MCP fino sobre o SDK.**

## Superfícies

| Superfície | Escopo | Consumidores |
|---|---|---|
| `plataforma` | Primitivas do SDK | Agentes externos (futuro Cortex SDK, Napse Agents) |
| `interna` | Harness, Napse Core, dogfooding | Apenas runtime interno (Claude Code, Codex, agentes internos) |

## Regra crítica

Nomes MCP são **derivados dos operation IDs canônicos de `apps/api`**. Sem contratos paralelos. Quando uma rota REST muda, a tool MCP correspondente muda junto (gate `contract_rest_mcp` no CI).

## Status

🚧 F0 possui descritores MCP dependency-free e teste de alinhamento REST/MCP.
O binding com SDK MCP concreto entra em slice posterior autorizado.
