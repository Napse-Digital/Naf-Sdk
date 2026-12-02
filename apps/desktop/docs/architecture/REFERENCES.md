# Referências técnicas oficiais

Verificadas em 26/11/2026. As referências fundamentam decisões de integração e segurança; capabilities específicas devem ser reconfirmadas durante implementação e atualização de dependências.

## Electron e empacotamento

- Electron security checklist: https://www.electronjs.org/docs/latest/tutorial/security/
- Electron releases: https://releases.electronjs.org/
- Electron 45.5.0 release: https://releases.electronjs.org/release/v45.5.0
- electron-vite: https://electron-vite.org/guide/
- electron-builder: https://www.electron.build/docs/

## Modelos e provedores

- OpenAI TypeScript SDK: https://developers.openai.com/api/docs/libraries
- OpenAI Responses API: https://platform.openai.com/docs/api-reference/responses
- Anthropic TypeScript SDK: https://platform.claude.com/docs/en/api/sdks/typescript
- Anthropic SDK source: https://github.com/anthropics/anthropic-sdk-typescript
- Ollama API introduction: https://github.com/ollama/ollama/blob/main/docs/api/introduction.mdx
- Ollama OpenAI compatibility: https://github.com/ollama/ollama/blob/main/docs/api/openai-compatibility.mdx
- LM Studio developer docs: https://lmstudio.ai/docs/developer
- LM Studio REST API: https://lmstudio.ai/docs/developer/rest
- LM Studio OpenAI-compatible endpoints: https://lmstudio.ai/docs/developer/openai-compat

## MCP

- MCP specification transports (current version observed): https://modelcontextprotocol.io/specification/2026-07-28/basic/transports
- MCP stdio transport: https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio
- MCP Streamable HTTP: https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http
- Official TypeScript SDK: https://github.com/modelcontextprotocol/typescript-sdk
- MCP TypeScript client package: https://github.com/modelcontextprotocol/typescript-sdk/tree/main/packages/client
- MCP SDK package guide: https://github.com/modelcontextprotocol/typescript-sdk/blob/main/docs/get-started/packages.md
- MCP TypeScript SDK v2.4.0 release notes: https://github.com/modelcontextprotocol/typescript-sdk/releases/tag/v2.4.0

## GitHub

- GitHub Apps vs OAuth Apps and permissions: https://docs.github.com/en/apps/building-github-apps/creating-github-apps/about-creating-github-apps
- GitHub App user authorization, Device Flow, PKCE, token refresh: https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-a-user-access-token-for-a-github-app
- GitHub OAuth authorization / loopback / Device Flow: https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps
- GitHub PKCE support announcement: https://github.blog/changelog/2025-07-14-pkce-support-for-oauth-and-github-app-authentication/
- GitHub REST API — repositories: https://docs.github.com/en/rest/repos/repos
- GitHub REST API — pull requests: https://docs.github.com/en/rest/pulls/pulls
- GitHub REST API — checks: https://docs.github.com/en/rest/checks/runs

- Electron safeStorage async API and Linux backend guidance: https://www.electronjs.org/docs/latest/api/safe-storage

## Design consequence

- Electron security recommendations are mandatory for this application because it executes local processes and handles credentials.
- MCP uses JSON-RPC and standard transports; Streamable HTTP has evolved since the original HTTP+SSE transport, so compatibility must follow the selected spec version.
- Ollama and LM Studio expose compatibility layers, but compatibility does not imply every provider capability is supported.
- OpenAI and Anthropic are accessed via their APIs/adapters; MCP is an independent tool/resource connection layer.
