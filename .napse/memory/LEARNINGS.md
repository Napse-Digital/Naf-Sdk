# NAF SDK — Aprendizados

> Memória persistente do agente. Cada entrada é uma lição extraída de execução real, não especulação.

## Convenções

- Formato: `## [YYYY-MM-DD] título curto`
- Cada entrada deve ter: **Contexto** (1 linha), **Lição** (o que mudou), **Origem** (PR/task/incidente).
- Anti-pattern: lições genéricas tipo "ler antes de codar". Só entram lições com pegada concreta.

---

## [2026-06-04] NAPSE-7 foi reescrita; ler comentários, não apenas description

**Contexto**: Issue NAPSE-7 ("Decidir stack de dados") descreve MVP com pgvector-only. Resolução nos comentários inverte para 4 datastores.
**Lição**: o description do Linear é a pergunta original; a decisão fica nos comentários. Sempre ler `list_comments` antes de planejar.
**Origem**: Missão 0 — leitura inicial das fontes.

## [2026-06-04] Página NOF está vazia

**Contexto**: NOF é referência canônica para metodologia de operação. Página existe mas está vazia.
**Lição**: pré-requisito explícito da F8 (Agente de Gestão do Conhecimento) é preencher NOF antes. Bloquear F8 até NOF estar materializado.
**Origem**: Missão 0 — leitura inicial das fontes.

## [2026-06-04] Página "Arquitetura da Empresa" usa nomenclatura morta

**Contexto**: Página ainda lista `ClinicCortex` como camada de observabilidade. NAPSE-5 (Done) substituiu por `GovernanceCortex`.
**Lição**: divergência entre Notion (não atualizado) e Linear (decisão tomada). `/state-sync` precisa propagar Linear → Notion. Tratar Linear como mais recente quando Done > Notion edit timestamp.
**Origem**: Missão 0 — leitura inicial das fontes.

## [2026-06-04] Conectores concretos não pertencem ao núcleo do framework

**Contexto**: PRD/Linear misturavam Conversation Layer e WhatsApp/Evolution com o escopo atual do NAF SDK.
**Lição**: o NAF SDK implementa contratos e mecânica genérica de Tool/Connector via MCP. Canais concretos são adapters substituíveis, planejados agora e configurados posteriormente por CLI/frontend.
**Origem**: M0.12 `/state-sync` — Notion + Linear NAPSE-13/29/31/34/35.

## [2026-06-04] Toda sessão termina com cache checkpoint

**Contexto**: escritas em Notion e Linear ficaram temporariamente à frente do cache local durante a reconciliação.
**Lição**: antes de encerrar qualquer sessão, atualizar no mínimo `.napse/progress.md` e `.napse/context/sources.yaml`; registrar aprendizados/contextos quando houver mudança durável. CLI/frontend melhoram visibilidade, mas não substituem esse checkpoint.
**Origem**: decisão explícita do usuário durante M0.12 `/state-sync`.

## [2026-06-04] Upstream técnico não pode vazar nomenclatura

**Contexto**: o Chavess fornece a engine/control plane upstream do Harness, enquanto o Napse Core define a experiência e os contratos Napse.
**Lição**: encapsular o upstream atrás do adapter Napse Core. `.napse/` é a única nomenclatura exposta; agentes, CLI, frontend e MCP não podem depender dos nomes ou contratos internos do Chavess.
**Origem**: decisão explícita do usuário durante M0.13.

## [2026-06-04] Eval é contrato de ativação por agente

**Contexto**: `/eval-suite` existia como gate genérico, sem contrato obrigatório para cada agente.
**Lição**: todo agente interno ou runtime precisa de manifesto, casos, baseline e PASS próprios antes de ativação/release. Mudanças de prompt, tools, policies, modelo, memória ou workflow invalidam o resultado anterior.
**Origem**: decisão explícita do usuário durante M0.13.

## [2026-06-05] Dynamic workflow primeiro prova topologia, depois LLM

**Contexto**: as telas de referência e o padrão Claude Dynamic Workflows exigem
orquestração complexa, mas o repo ainda estava no bootstrap LangGraph echo.
**Lição**: implementar primeiro os 6 padrões como graphs determinísticos com
funções injetáveis; só depois adicionar OpenRouter/LLM, persistence,
interrupts/HITL e eventos. Isso preserva testes estáveis e evita acoplar
produto visual a comportamento ainda não validado.
**Origem**: M0.14 — Dynamic Workflows e contratos de control plane.

## [2026-06-05] MCP e CLI devem derivar contratos, não criar shapes

**Contexto**: F0 iniciou backend/API, CLI, MCP, CI e memória em paralelo ao futuro frontend Claude.
**Lição**: o MCP fica preso aos operation IDs de `apps/api`, e CLI/frontend só exibem/operam contratos compartilhados. O gate `contract_rest_mcp` e o mapa do repositório reduzem divergência entre superfícies.
**Origem**: F0 — Backend/CLI/MCP/CI/memória.

## [2026-06-05] LangSmith precisa de state-sync apesar de dependência transitiva

**Contexto**: `uv sync` instalou `langsmith` via dependências LangChain/LangGraph.
**Lição**: dependência transitiva não autoriza provider de observabilidade. Implementar somente `TraceProvider` neutro até Notion/Linear registrarem Langfuse + LangSmith como decisão reconciliada.
**Origem**: F0 — Backend/CLI/MCP/CI/memória.

## [2026-06-06] Encerramento de agente precisa apontar o próximo executor

**Contexto**: Codex e Claude passaram a trabalhar em branches paralelas e o usuário precisa acompanhar continuidade e responsabilidade.
**Lição**: nenhum agente encerra como DONE sem registrar `next_agent` e sem tentar mergear sua branch em `main` e pushar `main`. Falha de merge/push vira bloqueio explícito, não sucesso parcial.
**Origem**: F0 — Regra de encerramento multiagente.

## [2026-06-07] `napse\napse agents` é área operacional reutilizável

**Contexto**: os worktrees `naf-codex-*` foram movidos para `C:\Users\Usuário\Desktop\napse\napse agents`, fora do checkout canônico `naf sdk`.
**Lição**: tratar essa pasta como lixo operacional reutilizável: útil para worktrees, rascunhos e futuros projetos paralelos como CORTEXos, mas nunca como fonte canônica do `naf sdk`. O repo canônico continua sendo `C:\Users\Usuário\Desktop\naf sdk`; entregas só contam após commit/merge/push.
**Origem**: F2 — Coding Coordinator / ajuste explícito do usuário.

## [2026-06-07] CORTEXos nasce fora do NAF SDK

**Contexto**: o usuário confirmou que CORTEXos é projeto paralelo e será construído sob o kernel, não dentro do repositório `naf sdk`.
**Lição**: evitar criar `Cortex engines` ou módulos `CORTEXos` no SDK. Dentro deste repo, usar `Napse Core Coordinator`, `Coding Coordinator`, `NAF Memory`, `Graphify` e context packs; CORTEXos fica como consumidor/produto paralelo.
**Origem**: F2 — Coding Coordinator / nomenclatura.

## [2026-06-07] Cada agente atualiza sua própria task externa

**Contexto**: a regra anterior centralizava Notion/Linear no Codex para a slice do Coding Coordinator.
**Lição**: a partir de agora, Codex e Claude atualizam a própria task no Notion e no Linear quando as tools estiverem callable. Um agente pode citar entrega do par, mas deve creditar o autor e não substituir o state-sync externo da task do outro.
**Origem**: correção explícita do usuário após F2 — Coding Coordinator.

## [2026-06-07] Skills de memória do Napse Core ainda são catálogo, não código

**Contexto**: Notion lista `/context-pack`, `/session-summarize`, `/memory-write`, `/memory-retrieve` e `/checkpoint`, mas `packages/napse-core` só contém README e roles.
**Lição**: não bloquear execução procurando comandos inexistentes no Napse Core. Por enquanto, a implementação prática de contexto/memória vive em `packages/core/src/naf_sdk/memory/*`, no grafo do Coding Coordinator e nos checkpoints `.napse/*`.
**Origem**: preparação da missão Claude `F2-memory-production-wiring`.

## [2026-06-07] `.napse/progress.md` deve ser snapshot, não diário infinito

**Contexto**: o arquivo acumulou bloqueios e next_agents já superados, fazendo missões concluídas reaparecerem como memória ativa.
**Lição**: manter `progress.md` como estado atual e mover o histórico detalhado para Git/Notion/Linear. Saídas geradas como repo graph, context packs e episódios smoke são cache regenerável e devem ficar ignoradas.
**Origem**: higiene de cache operacional após preparação da missão Claude de memória.
