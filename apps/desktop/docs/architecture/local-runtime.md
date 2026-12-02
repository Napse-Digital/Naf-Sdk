# Local Runtime and External API Egress

Napse Digital runs locally. The Desktop process, API, workers, local database, session history, Git operations and coding-agent child processes remain on the user's device.

The application may connect to external APIs when the user explicitly configures them. These are outbound connections from a local process, not remote Napse execution.

## Required separation
- Model providers: Ollama (local), OpenRouter, Anthropic/Claude API, OpenAI API and compatible endpoints.
- Coding-agent runtimes: Codex and Claude Code, launched locally and supervised by the local platform.
- Source control: local Git operations plus optional GitHub API/transport.

## Egress policy
Each mission must identify whether it can use local-only inference or may send context externally. Provider choice and fallback must be visible. No silent cloud fallback is allowed. Credentials remain in the local OS-backed vault. The UI should identify provider, model/runtime, outbound destination, and the categories of data being transmitted.

## Local network security
Bind local APIs to loopback by default. Enabling HTTP MCP on a non-loopback interface requires explicit confirmation, authentication and an allowlist. The local API must not be exposed to a LAN/WAN merely because the desktop UI is open.
