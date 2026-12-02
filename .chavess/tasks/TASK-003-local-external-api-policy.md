# TASK-003 — Local-Only Runtime and Opt-in External API Egress

## Objective
Make local execution an invariant while supporting deliberate outbound connections to user-selected APIs.

## Scope
- Desktop, Web, NAF API, workers, agents, coding runtimes and persistence run locally.
- Ollama is a local provider.
- OpenRouter, Anthropic/Claude, OpenAI and GitHub are outbound APIs initiated locally.
- Codex and Claude Code are local coding-agent runtimes, not model providers.
- No hosted Napse execution mode.
- No silent local-to-cloud fallback.
- Local HTTP/MCP binds to loopback by default.
- Egress, destination and data categories are visible and governed.

## Gates
- Review local-only docs for contradictory remote-execution language.
- Add contract tests for provider/runtime registry separation.
- Add tests proving cloud fallback is disabled by default.
- Add tests proving local API binds to loopback by default.

## Current status
Architecture and product context updated. Runtime enforcement and contract tests remain pending.
