# `naf-connectors`

Registry and adapter contracts for generic tool/connectors.

This package does not implement concrete WhatsApp, Evolution, Slack or ERP
adapters yet. It exposes framework-level connector metadata so API, CLI, MCP
and frontend can share one catalog while concrete adapters are authorized in
later slices.
