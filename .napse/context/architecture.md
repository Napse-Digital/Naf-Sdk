# Contexto de Arquitetura — NAF SDK

> Contexto operacional do NAF. Complementa `docs/architecture/local-first-platform.md`.

## 1. Posição na arquitetura da Napse

```
Napse Digital (local control plane)
  ├── Desktop (Electron/React)
  └── Web local (Next.js/React)
          │
          ▼
     Napse Local API
          │
          ▼
  NAF SDK (general agent framework)
    ├── Agent Registry / Lifecycle
    ├── LangGraph Runtime / Orchestration
    ├── Tools / MCP / Connectors
    ├── Providers / Routing
    ├── Context / Memory / Events
    └── Local Workers
          │
          ├── Local Providers: Ollama
          ├── External APIs: OpenRouter / Anthropic / OpenAI
          ├── Coding Runtimes: Codex / Claude Code (local processes)
          └── GitHub API / Git transport
```

## 2. Camadas

| Camada | Conteúdo | Tecnologia |
|---|---|---|
| Desktop | Control plane nativo e permissões OS | Electron + React + TypeScript |
| Web | Interface alternativa local | Next.js + React + TypeScript |
| Application | REST, autenticação local e contratos | FastAPI |
| Adapter MCP | Tools canônicas | MCP server local |
| Operational | Skills, policies, workflows, validação | Python / NAF |
| Agent Runtime | Registry, lifecycle, graph execution | LangGraph / Python |
| Coding Harness | Engenharia de software, missões e quality gates | Chavess adapter |
| Model providers | Inferência local ou APIs externas opt-in | Ollama, OpenRouter, Anthropic, OpenAI |
| Coding runtime | Processos locais especializados | Codex, Claude Code |
| Source control | Git local + APIs externas autorizadas | Git / GitHub |

## 3. Local-only invariant

Para o produto Napse Digital, API, workers, agentes, coding runtimes, persistência
e estado operacional rodam localmente. Não há backend Napse hospedado para
executar missões remotamente. Serviços externos só entram como APIs de saída
configuradas pelo usuário.

Os serviços HTTP locais devem bindar em loopback por padrão. Acesso LAN/WAN
nunca é habilitado implicitamente.

## 4. Provider/runtime separation

Model Provider Registry descreve endpoint, autenticação, modelos, capabilities,
streaming, tool calling, usage e custo. Coding Agent Runtime Registry descreve
executável, autenticação, sessão, processo, eventos, diretório de trabalho,
approval mode, cancelamento e resultado.

Codex e Claude Code pertencem ao segundo registro. Ollama, OpenRouter,
Anthropic e OpenAI pertencem ao primeiro. Um runtime local pode usar APIs
externas conforme credenciais e políticas do usuário.

## 5. Persistência e secrets

Project state, sessões, mensagens, missões, eventos e histórico persistem
localmente. Git contém os arquivos canônicos versionáveis; banco local pode
manter índices e estado operacional. Segredos e preferências de máquina ficam
no armazenamento protegido pelo SO sempre que suportado.

## 6. Harness Chavess

`tooling/chavess` contém o submodule upstream pinado. `.chavess/` contém o
contrato de engenharia local. `packages/napse-core` oferece o adapter
Python-facing para operações allowlisted do CLI. `.napse/` não é substituído:
ele continua sendo o contrato operacional do NAF.
