# ADR-0003 — Separar model providers, agent runtimes e MCP

**Status:** Accepted  
**Decisão:** Inferência, processo de agente e ferramentas/contexto são três adapters independentes.

## Contexto

A aplicação precisa conectar Ollama/LM Studio e APIs OpenAI/Anthropic, além de permitir MCPs para trabalhar com ferramentas externas. Confundir MCP com provider limita roteamento e governança.

## Decisão

- ModelProviderPort para inferência e catálogo de modelos.
- AgentRuntimePort para processo, sessão, terminal e lifecycle.
- McpClientPort para tools/resources/prompts.

## Consequências

- Um agente pode usar qualquer provider elegível e um conjunto de tools MCP.
- Permissões para tool são independentes de credenciais do provider.
- Egress policy aplica-se ao provider remoto e ao transporte remoto do MCP.
