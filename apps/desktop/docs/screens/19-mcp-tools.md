# UI-19-MCP-TOOLS — MCP Servers & Tool Catalog

**Rota:** `/mcp`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Cadastrar MCP servers, descobrir tools/resources/prompts e controlar sua execução.

## 2. Layout e hierarquia visual

Server list; transport; command/url; auth health; discovered tools/resources/prompts; schema viewer; allow/deny; scopes; execution log.

## 3. Dados e origem

MCPServer, ToolSpec, ResourceSpec, PromptSpec, ToolGrant, ToolExecution, AuditEvent.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Add/edit/connect/disconnect; discover; enable/disable tool; test read; call tool; review logs; revoke permission.

## 5. Regras de negócio específicas

Server connection != tool grant. Writes A1 default. Validate server origin, args/env, command allowlist, host and TLS. Tool outputs untrusted.

## 6. Estados da tela

Server unreachable: offline; keep config. Schema malformed: do not enable tool. Auth expired: request reauth.

## 7. Eventos e telemetria

mcp.server_connected/disconnected; tool.discovered/enabled/disabled/called; policy.denied.

## 8. Permissões e segurança

Grant por tool, action, resource and context.

## 9. Critérios de aceite

AC-MCP-01: tool call without grant denied. AC-MCP-02: stdio stdout protocol stays pure. AC-MCP-03: HTTP origin validation.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
