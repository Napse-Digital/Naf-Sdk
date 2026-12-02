# Napse Platform — Product Context

Napse Digital is a local-first, local-only application for operating the Napse agent platform from a desktop control plane. The application, NAF runtime, workers, local persistence and coding-agent processes run on the user's machine.

Local-only does not mean offline-only. The user may explicitly connect local processes to external APIs such as GitHub, OpenRouter, Anthropic/Claude, OpenAI and other configured model services. Ollama is accessed through its local API. Codex and Claude Code are coding-agent runtimes, not model-provider names.

External inference can transmit selected prompts, context and artifacts to the configured provider. Egress must be opt-in, visible, attributable to a provider, and controllable per provider or mission.

The NAF SDK is the general agent framework. Chavess is the mandatory engineering harness/toolkit used for development governance and exposed as a specialized capability to coding agents. The Desktop is the user-facing control plane. The locally served Web UI is an alternative interface to the same local platform.
