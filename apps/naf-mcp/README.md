# `naf-mcp`

Servidor MCP da Napse. **Adapter MCP fino sobre o SDK.**

## Superfícies

| Superfície | Escopo | Consumidores |
|---|---|---|
| `plataforma` | Primitivas do SDK | Agentes externos (futuro Cortex SDK, Napse Agents) |
| `interna` | Harness, Napse Core, dogfooding | Apenas runtime interno (Claude Code, Codex, agentes internos) |

## Regra crítica

Nomes MCP são **derivados dos operation IDs canônicos do `naf-api`**. Sem contratos paralelos. Quando uma rota REST muda, a tool MCP correspondente muda junto (gate `contract_rest_mcp` no CI).

## Status

🚧 Esqueleto criado na Missão 0. Implementação a partir da F2 (superfície interna primeiro) → F4 (plataforma).
