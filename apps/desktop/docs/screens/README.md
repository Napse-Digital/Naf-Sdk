# UI Catalog — Napse Digital

Este diretório documenta individualmente todas as telas previstas na SPEC. A ordem abaixo reflete o mapa da aplicação, não uma ordem de implementação obrigatória. Os arquivos 01–25 são requisitos de interface e regras de interação; um módulo só passa a “implementado” quando suas integrações, estados e critérios de aceite foram testados.

| ID | Tela | Documento |
|---|---|---|
| UI-01-APP-SHELL | App Shell & Global Navigation | [`01-app-shell.md`](01-app-shell.md) |
| UI-02-OVERVIEW | Overview / Operational Dashboard | [`02-overview.md`](02-overview.md) |
| UI-03-TODO | Todo Board / List / Inbox | [`03-todo.md`](03-todo.md) |
| UI-04-TASK-DETAIL | Task Detail / Creation / Edit | [`04-task-detail.md`](04-task-detail.md) |
| UI-05-PROJECTS | Projects | [`05-projects.md`](05-projects.md) |
| UI-06-OPERATIONS | Operations / Missions / Workflows | [`06-operations.md`](06-operations.md) |
| UI-07-AGENT-REGISTRY | Agent Registry | [`07-agent-registry.md`](07-agent-registry.md) |
| UI-08-AGENT-SESSIONS | Agent Sessions / Execution Monitor | [`08-agent-sessions.md`](08-agent-sessions.md) |
| UI-09-AGENT-CHAT | Agent Conversation | [`09-agent-chat.md`](09-agent-chat.md) |
| UI-10-REPOSITORIES | Repositories / Git Workspace | [`10-repositories.md`](10-repositories.md) |
| UI-11-BRANCHES-WORKTREES | Branches / Worktrees | [`11-branches-worktrees.md`](11-branches-worktrees.md) |
| UI-12-REVIEW-CENTER | Review Center / Pull Request Detail | [`12-review-center.md`](12-review-center.md) |
| UI-13-ORGANIZATION-MAP | Organization Map | [`13-organization-map.md`](13-organization-map.md) |
| UI-14-CUSTOMERS-COMMERCIAL | Customers & Commercial | [`14-customers-commercial.md`](14-customers-commercial.md) |
| UI-15-KNOWLEDGE-CONTEXT | Knowledge & Context | [`15-knowledge-context.md`](15-knowledge-context.md) |
| UI-16-DECISIONS | Decisions | [`16-decisions.md`](16-decisions.md) |
| UI-17-APPROVALS | Approvals | [`17-approvals.md`](17-approvals.md) |
| UI-18-MODEL-PROVIDERS | Model Providers & Routing | [`18-model-providers.md`](18-model-providers.md) |
| UI-19-MCP-TOOLS | MCP Servers & Tool Catalog | [`19-mcp-tools.md`](19-mcp-tools.md) |
| UI-20-GOVERNANCE | Governance & Autonomy | [`20-governance.md`](20-governance.md) |
| UI-21-QUALITY-INCIDENTS | Quality, Evaluation & Incidents | [`21-quality-incidents.md`](21-quality-incidents.md) |
| UI-22-FINANCE | Finance & Cost Analysis | [`22-finance.md`](22-finance.md) |
| UI-23-ASSETS | Assets & Capabilities | [`23-assets.md`](23-assets.md) |
| UI-24-INTEGRATIONS-GITHUB | Integrations / GitHub Connection | [`24-integrations-github.md`](24-integrations-github.md) |
| UI-25-SETTINGS | Settings / Local Security | [`25-settings.md`](25-settings.md) |

## Padrão de documentação de tela

Cada especificação registra objetivo, layout, dados e origem, ações, regras de negócio, estados vazios/loading/offline/error/stale, eventos, permissões e critérios de aceite. Ao alterar uma tela, atualizar o documento correspondente e os IDs FR/BR aplicáveis.

## Estado do scaffold 0.1

- Implementadas como fluxos reais: shell, workspace Git, inicialização da pasta `.napse`, Todo básico, status Git e teste básico de conectividade de provedores.
- Exibidas como módulos documentados, ainda não conectados: projects completos, operations, agents, agent sessions/chat, PR review, organization map, customers, knowledge, decisions, approvals, MCP, governance, quality, finance, assets e GitHub OAuth/PR API.
- Módulos desconectados usam empty states e dependências explícitas. Não exibem dados inventados.
