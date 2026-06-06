# F0-control-plane-chat-contracts

Responsabilidade: missão Codex para expor contratos e read models canônicos de
chat entre core, API, MCP e CLI, permitindo que o frontend `/chat` substitua
mocks por contratos reais sem streaming, persistência real ou stack nova.

## Escopo

- Criar contratos `Message`, `ChatThread` e `ChatTurn` em `naf_sdk.contracts`.
- Adicionar catálogo F0 in-memory determinístico para threads, mensagens e turns.
- Expor endpoints `/v1/chat/*` derivados do mesmo core.
- Adicionar descriptors MCP alinhados aos operation IDs REST.
- Adicionar CLI de inspeção para threads e turns de chat.
- Atualizar testes unitários/contract, checkpoint, fontes e mapa do repositório.

## Fora de escopo

- Streaming/SSE/WebSocket.
- Persistência real de sessões/mensagens.
- Auth real, LLM real, tool dispatch real ou adapters concretos.
- Alterações no frontend.

## Fontes externas

- Notion e Linear não estão callable nesta sessão Codex via tool registry; usar
  cache local `.napse/` e registrar o bloqueio no checkpoint final.
