# SDLC — modelo de execução, qualidade e observabilidade

**Status:** baseline arquitetural proposto para implementação incremental  
**Escopo:** repositórios da organização Napse-Digital, coordenados pelo GitHub Project #1  
**Runtime escolhido para a primeira implementação:** LangGraph Python dentro do NAF SDK  
**Temporal:** não adotado nesta fase  
**Importante:** este documento define arquitetura e contratos; não declara os fluxos abaixo implementados.

## 1. Autoridade e fontes de verdade

- **GitHub Project #1:** quadro operacional único para priorização e acompanhamento dos work items de todos os repositórios Napse-Digital.
- **GitHub Issues:** registro canônico do trabalho acionável, com critérios de aceite, risco, owner, dependências e estratégia de entrega.
- **Git:** fonte de verdade do código, testes, documentação, ADRs, políticas e artefatos versionáveis.
- **Desktop local + SQLite:** projeção operacional local para runs, checkpoints auxiliares, locks, eventos, sessões, outbox e telemetria. Não substitui Issues, Project ou Git.
- **NAF:** framework de agentes e workflows, contratos, policy/evaluation adapters e runtime LangGraph.
- **Chavess:** harness/adapter de engenharia de software, sem identidade ou estado canônico de agentes.
- **GitHub Actions:** CI/CD, validações remotas e eventos de checks.

Não criar um segundo board ou um novo repositório central. O Desktop deve conectar diversos repositórios simultaneamente. A Issue pertence ao repositório responsável; relações e dependências entre Issues representam uma missão multi-repositório. Todos os work items relevantes entram no Project #1.

As tarefas antigas em `.napse/tasks/` continuam legíveis durante a migração. Novas tarefas não devem ser criadas ali.

## 2. Arquitetura de execução

```text
Chat / Napse Desktop / futura CLI
             |
             v
       Task Intake API
       preview -> approval -> create Issue + Project item
             |
             v
        NAF Control Plane
     policy + scheduler + event ledger
             |
             v
       LangGraph Runtime
       /       |        \
  planner   workers   evaluator
              |
        execution adapters
        Chavess / CLI / tests
              |
      isolated Git worktrees
              |
      GitHub / Actions / PRs

NAF event stream -> local event ledger -> Desktop Main -> typed IPC -> Renderer
GitHub changes / Actions checks -> sync adapter -> event ledger + read models
```

**Responsabilidades:**

- **Napse Desktop Main:** supervisiona o processo NAF local, gere workspace/repositórios, processos/PTY, credenciais, IPC e políticas locais. É a fronteira privilegiada do Electron.
- **Preload:** expõe comandos e assinaturas tipadas e allowlisted; nunca IPC genérico.
- **Renderer:** visualiza fila, tarefas, runs, diffs, logs, gates e aprovações; não acessa filesystem, tokens ou processos diretamente.
- **NAF API/Worker:** recebe missões, executa workflows LangGraph, coordena workers, emite eventos estruturados, verifica grants e persiste checkpoints.
- **LangGraph:** controla raciocínio, roteamento, paralelismo por grafo, interrupções, retomada e avaliação dos agentes.
- **Chavess/CLI adapters:** executam o trabalho de engenharia dentro do escopo concedido. O adapter pode ser substituído sem alterar a identidade do agente NAF.

O contrato deve ser comum a todos os repositórios; lint, testes, comandos, proteção de branch, ambiente de deploy e estratégia de PR são configurados por repositório/projeto.

## 3. Intake: analisar antes de criar cada tarefa

A criação começa como **rascunho de intake**, não como Issue imediatamente.

1. Receber o pedido por chat, Desktop ou futuramente CLI.
2. Classificar objetivo, tipo de trabalho, urgência, risco, impacto e resultado esperado.
3. Identificar o(s) repositório(s), paths/componentes prováveis e dependências.
4. Dividir trabalho multi-repositório em Issues específicas, ligadas por um `mission_id` comum e relações explícitas.
5. Definir critérios de aceite e estratégia de teste por Issue.
6. Escolher o perfil de entrega e a disposição de PR para cada Issue.
7. Calcular gates e aprovações humanas exigidos.
8. Apresentar o plano consolidado. Persistir Issues e itens do Project #1 somente após confirmação humana ou grant de intake previamente delimitado.

### Contrato mínimo do intake

Cada Issue executável deve conter: objetivo, contexto e restrições, repositório responsável, owner, critérios de aceite verificáveis, dependências, risco, perfil de entrega, plano de qualidade, disposição de PR, ambientes afetados, grants e aprovações requeridas.

O intake classifica a disposição de PR **antes da criação da Issue**. Depois de o diff existir, o avaliador confirma ou eleva o nível; nunca reduz silenciosamente o rigor inicialmente exigido.

### Superfícies de entrada

Proposta de API NAF (a implementar):

- `POST /v1/intake/preview`: analisa e retorna um plano sem criar Issue ou alterar Project.
- `POST /v1/intake/commit`: grava Issue(s), relações e itens do Project após confirmação/grant.
- `POST /v1/runs`: inicia execução de uma missão aprovada.

Chat, Desktop e uma eventual CLI Rust chamam o mesmo contrato. Rust pode ser cliente/CLI; não será um segundo orquestrador, scheduler, policy engine ou runtime. A escolha da linguagem da interface de criação permanece desacoplada do domínio de intake.

## 4. Paralelismo e isolamento

### 4.1 Unidade de concorrência

- Uma Issue executável corresponde a uma unidade de trabalho rastreável.
- Uma missão pode agrupar várias Issues em diferentes repositórios.
- O scheduler monta um DAG a partir de dependências explícitas. Uma unidade só entra na fila executável quando seus pré-requisitos estiverem concluídos.
- Tarefas independentes podem executar em paralelo, inclusive em repositórios distintos.
- Uma Issue não pode ter dois runs escritores ativos simultaneamente.
- Cada run que altera código recebe worktree isolada. Um writer por worktree; múltiplos writers no mesmo repositório são permitidos apenas em worktrees separadas e sem sobreposição de ownership de paths.
- Arquivos compartilhados, migrações, contratos e lockfiles de workspace exigem uma unidade de integração ou serialização explícita.

### 4.2 Locks e recuperação

Lock por `repository + worktree + issue/run`, com owner, lease, heartbeat e TTL. Locks expirados são recuperados somente após confirmar que o processo proprietário morreu. Nenhum run adota silenciosamente a worktree de outro run.

Retries são limitados e idempotentes. Antes de repetir uma operação externa, o runtime verifica seu resultado anterior. Conflito de Git é sinalizado; o agente pode diagnosticar e propor resolução, mas não sobrescreve trabalho concorrente.

### 4.3 Scheduler e limites locais

O scheduler aplica prioridade, dependências, capacidade de provider, CPU/RAM, fila e fairness. A capacidade é configurável por provider/modelo e host. Perfil inicial conservador para execução local: até **dois worktrees de escrita ativos**, mas apenas **um slot de inferência local pesada**; testes e ferramentas podem rodar em paralelo com limite de CPU configurável. Providers cloud podem ter concorrência própria, sempre subordinada à política de egress e aos limites do provider.

O número de runs não é igual ao número de chamadas simultâneas ao modelo. Quando o recurso local estiver saturado, a missão permanece visível como queued, sem abrir processos concorrentes que provoquem OOM ou degradem o Desktop.

## 5. Estratégia Git, branches, commits e Pull Requests

Não existe uma política única de branch/PR para todos os projetos. Cada projeto/repositório escolhe um perfil; cada tarefa recebe uma decisão explícita no intake. A política específica de um repositório não se torna regra global.

### 5.1 Perfis de entrega

| Perfil | Quando usar | Branch/PR |
|---|---|---|
| `rapid` | Projeto que privilegia ciclo curto e experimentação | Branch muito curta; PR opcional para mudanças pequenas/de baixo risco quando o repositório permitir. Push direto ou auto-merge somente com grant prévio, gates verdes e regras do GitHub satisfeitas. |
| `standard` | Padrão geral | Branch curta por Issue; PR para mudanças de código que mereçam revisão, com CI e avaliação independente. |
| `strict` | Segurança, dados, contratos críticos, release/produção | Branch + PR obrigatórios; revisão humana, suite completa, gates de segurança e aprovação de deploy conforme risco. |

O perfil inicial recomendado é `standard`. O perfil `rapid` deve ser opt-in no projeto que realmente precisa dele. A tarefa pode elevar o rigor do projeto; não pode reduzir restrições legais, de segurança, proteção de dados ou ambiente de produção.

### 5.2 Decisão de PR no intake

Cada tarefa recebe uma das disposições:

- `none`: alteração local/documental ou metadado sem necessidade de integração por PR; continua sujeita a commit e quality gates aplicáveis.
- `draft`: PR antecipado para feedback ou integração incremental, sem declarar pronto.
- `required`: PR revisável obrigatório antes da integração.
- `multi_repo`: PRs independentes por repositório, ligados à mesma missão; integração coordenada por dependências.

Critérios: perfil do projeto, tipo e risco da mudança, impacto em produção, paths compartilhados, número de repositórios, concorrência, facilidade de rollback, cobertura de testes e branch protection existente. A classificação inicial é feita antes da Issue; o diff real é reavaliado antes da criação/publicação do PR.

### 5.3 Branches e commits

Padrão de branch curta: `feat/<issue>-<slug>`, `fix/<issue>-<slug>`, `refactor/<issue>-<slug>`, `hotfix/<issue>-<slug>` ou `docs/<issue>-<slug>`. O nome e as regras podem ser ajustados por repo.

Usar **Conventional Commits** em todos os repositórios:

```text
<type>(<scope>)!: <summary>

[body opcional]

[footer opcional: Closes #123 / BREAKING CHANGE: ...]
```

Types permitidos: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `ci`, `chore`, `revert`. Um commit deve representar uma unidade lógica verificável; não agrupar alterações não relacionadas. Scope indica módulo/repositório quando útil. Breaking change usa `!` e explica impacto/migração.

Título do PR segue a mesma convenção. Corpo do PR deve conter Issue(s) vinculadas, motivo, resumo, riscos, decisões, testes/gates com resultados, evidências, impacto de dados/infra, plano de rollback e necessidade de aprovação.

### 5.4 Ciclo do PR

1. Criar PR somente depois de validar a disposição no intake e reavaliar o diff.
2. Fixar base SHA e head SHA para a revisão.
3. Executar checks exigidos e avaliação independente contra critérios de aceite.
4. Invalidar revisão/evidências se o head SHA mudar.
5. Exibir findings, checks e evidências no Desktop e linkar o estado relevante à Issue/Project.
6. Merge somente se checks, aprovações, branch rules e critérios estiverem satisfeitos.
7. Após merge, executar smoke/deploy checks quando aplicáveis e registrar resultado/rollback.

Conflitos de merge não são resolvidos por LLM em silêncio. Rebase/retarget pode ser automático apenas para operações seguras, sem mudança semântica e com grant; demais casos viram gate humano.

## 6. Quality gates

Os gates são invariantes de qualidade; o perfil controla a profundidade e a aprovação, não elimina verificações básicas.

| Gate | Momento | Validação obrigatória |
|---|---|---|
| QG0 — Intake | Antes da criação da Issue | Escopo, repo(s), critérios, risco, dependências, PR disposition, perfil, plano de testes, approvals e grants. |
| QG1 — Pre-commit | Antes de cada commit | Diff staged válido, formatter/linter rápido, validação de schemas/arquivos afetados e secret scan. |
| QG1b — Commit message | Antes de aceitar o commit | Conventional Commit válido, scope quando aplicável, tamanho de subject e footer de breaking change/Issue. |
| QG2 — CI | Push e PR | Testes de unidade/contrato/integração aplicáveis, lint, typecheck, build, segurança/dependências e validação da mensagem de commit. |
| QG3 — Review | Antes de integrar | Diff versus critérios, avaliação independente, evidências, riscos e aprovação humana quando exigida. Executor não é o único avaliador. |
| QG4 — Merge | Integração | Checks atuais e verdes, review válido para o mesmo head SHA, branch rules, ausência de conflito e grants. |
| QG5 — Pós-merge/deploy | Após integração | Smoke/health checks, evidência de release, monitoramento inicial e rollback acionável quando necessário. |

### 6.1 Hooks locais

Padronizar o hook manager `pre-commit` (Python) nos repositórios, com `.pre-commit-config.yaml` versionado e comandos adaptados ao toolchain de cada repo. Instalação deve fazer parte do bootstrap do desenvolvedor.

- `pre-commit`: `git diff --cached --check`, formatter/linter dos arquivos staged, schema checks relevantes e secret scan (Gitleaks ou equivalente aprovado).
- `commit-msg`: enforce Conventional Commits.
- `pre-push` opcional: smoke rápido, estado do branch e recusa de push acidental para branches protegidas.
- O hook não roda a suíte completa por padrão; validações lentas pertencem ao CI.
- Hooks podem ser ignorados tecnicamente, portanto o CI repete todos os gates críticos. Bypass de emergência exige razão e evento de auditoria.

Comandos por linguagem/repositório são configurados em um manifest de quality profile. Baseline: Python (ruff format/check, pyright, pytest e contract/evals definidos); TypeScript (lint, typecheck, unit tests e build); Rust, quando adotado (cargo fmt, clippy e cargo test). Não exigir Rust nos repositórios que ainda não usam Rust.

## 7. Eventos e acompanhamento em tempo real

### 7.1 Envelope canônico

Todo evento estruturado contém:

```json
{
  "event_id": "uuid",
  "event_type": "run.node_started",
  "schema_version": 1,
  "occurred_at": "ISO-8601",
  "recorded_at": "ISO-8601",
  "sequence": 42,
  "actor": { "type": "human|agent|worker|tool|integration", "id": "..." },
  "repository": "Napse-Digital/repo",
  "issue_id": 123,
  "mission_id": "mission-id",
  "run_id": "run-id",
  "worktree_id": "worktree-id",
  "correlation_id": "uuid",
  "causation_id": "event-id",
  "payload": {},
  "source_ref": "..."
}
```

IDs, schema version, correlation e causation são obrigatórios para eventos críticos. O payload deve ser validado por schema e redigido antes da persistência.

### 7.2 Fontes de evento

- LangGraph: node started/completed, checkpoint, interrupt, resume, state transition e run result.
- Worker/Chavess: process start/exit, terminal output, tool call, changed files, resource usage e cancellation.
- Git local: branch/worktree, status, diff, commit, conflict e push result.
- GitHub: Issue/Project changes, PR opened/updated/closed/merged, review, comment relevante e check status.
- Quality: pre-commit, commit-msg, CI job, test/eval, review finding, gate pass/fail.
- Policy: grant decision, approval requested/approved/rejected/revoked e blocked action.

Não enviar cada token ou linha de terminal ao Project. O Project recebe transições e resumos de negócio; streaming detalhado permanece no Desktop.

### 7.3 Persistência e entrega

- Ledger append-only em SQLite local, com WAL, migrations, índices por `run_id`, `issue_id`, `repository` e timestamp.
- Checkpointer LangGraph persiste estado do grafo; não confundir checkpoint com evento de auditoria.
- Outbox transacional registra atualizações pendentes ao GitHub; retries idempotentes e deduplicação por event/idempotency key.
- Eventos críticos são persistidos antes de serem expostos como concluídos. Output de terminal/token pode ser enviado em chunks efêmeros e logs rotativos, com referências/hashes persistidas no ledger.
- Redação de secrets, tokens, env vars e dados sensíveis ocorre antes de log persistente.
- Retenção e exportação de logs devem ser configuráveis.

### 7.4 Transporte local e UI

- NAF local expõe REST para comandos e read models; `GET /v1/runs/{run_id}/events` via SSE para stream unidirecional, com replay por `Last-Event-ID`.
- Desktop Main conecta ao NAF local e republica eventos por API tipada de Preload/IPC ao Renderer.
- Comandos (pause/resume/cancel/approve) usam IPC validado → Main → NAF API. Não usar WebSocket bidirecional ou IPC genérico sem necessidade demonstrada.
- Serviço NAF escuta somente em `127.0.0.1`, em porta dinâmica, autenticado por token efêmero protegido; Renderer nunca acessa o serviço nem credenciais diretamente.
- Reconexão continua de `sequence`/cursor conhecido; eventos críticos não se perdem. Consumidores são idempotentes e aceitam replay.

O painel deve mostrar por tarefa/repositório/run: queued/running/waiting approval/blocked/succeeded/failed/cancelled; nó atual; agente/modelo/provider; uso e latência; terminal; arquivos/diff; quality gates; checks GitHub; aprovações pendentes; evidência e erros.

### 7.5 Sincronização GitHub

Preferir webhooks quando existir endpoint confiável e já operado. Para Desktop local sem endpoint público, usar polling incremental pela GitHub App API com cursor `updated_at`, paginação, deduplicação e reconciliação periódica. GitHub Actions publica checks/status no SHA correto. O sincronizador distingue falha de conexão de ausência de eventos. Não assumir que o workflow atual de add-to-project faz backfill de Issues/PRs antigos.

## 8. Autonomia e gates humanos

A autonomia é concedida por ação, recurso, contexto, limite, período e versão de policy. O status de um agente nunca concede permissões por si só.

| Ação | Padrão |
|---|---|
| Ler repos, Issues, PRs, diffs, checks, logs e gerar plano | Autônoma |
| Intake preview, classificar risco/PR/gates e dividir missão | Autônoma, sem escrita |
| Criar Issue(s)/Project items após intake aprovado ou grant de intake | Autônoma dentro do grant |
| Criar worktree/branch isolada, editar paths autorizados e executar ferramentas/testes locais | Autônoma dentro do grant da Issue |
| Commit local em branch da tarefa | Autônomo dentro do grant e QG1/QG1b verdes |
| Atualizar status/comentário operacional da Issue e Project | Autônomo dentro de campos e templates permitidos |
| Push da branch, abrir draft PR e atualizar PR | A1 por padrão; pode ser delegado por projeto/tarefa |
| Abrir PR pronto para review | Grant de publicação + QG2/QG3 conforme perfil |
| Auto-merge de mudança low-risk | Somente perfil `rapid`, grant explícito, todos QGs verdes, branch rules respeitadas e rollback viável |
| Merge em branch protegida ou mudança medium/high-risk | Aprovação humana |
| Alterar permissões, secrets, policies, branch protection ou GitHub App | Humano exclusivo |
| Force push, rewrite history, apagar repositório/branch/dados ou resolver conflito destrutivo | Humano exclusivo |
| Deploy de produção, release, migração destrutiva, alteração de dados sensíveis, ação financeira ou comunicação externa | Aprovação humana específica |
| Egress para provider cloud com dados privados | Aprovação/grant de egress por classificação de dado; sem fallback silencioso |

A0 = humano exclusivo; A1 = proposta e aprovação prévia; A2 = execução sob grant e auditoria posterior; A3 = autonomia restrita, reversível e monitorada; A4 não existe.

A aprovação é vinculada ao objeto exato: Issue, repositório, ação, diff/head SHA, ambiente, limites, expiration e policy version. Mudança do diff, head SHA, target ou limite invalida a aprovação relevante.

## 9. LangGraph agora; Temporal depois, se necessário

**Decisão para esta fase: LangGraph como único orquestrador de agentes/workflows.** O NAF já contém graphs LangGraph Python e um worker wrapper; reutilizar e generalizar isso é menor risco do que introduzir um segundo motor agora.

LangGraph fornece a estrutura de execução de agentes, streaming, checkpoints, interrupções e retomada HITL. Usar checkpointer persistente e `thread_id/run_id` estável por execução; separar estado de grafo do ledger de auditoria.

**Temporal não entra no caminho crítico inicial.** Reavaliar quando houver necessidade comprovada de workflows que sobrevivem a longos períodos offline, timers/schedules duráveis, retries/heartbeats de atividades longas, execução distribuída entre máquinas ou recuperação operacional que exceda o checkpointer + scheduler local. Se for incorporado, será uma camada de durabilidade/execução externa por adapter; LangGraph continua responsável pelo grafo de raciocínio. Não manter duas implementações concorrentes do mesmo workflow.

## 10. Estado atual e sequência de implementação

### Já existe (evidência no código consultado)

- Electron Main/Preload/Renderer e canais IPC tipados básicos.
- NAF em Python, LangGraph no core e graph de coding agent.
- NAF API FastAPI, worker wrapper e contratos de WorkflowRun/Event.
- Endpoints de leitura de workflows, eventos, agenda, agents e eval manifests.
- GitHub App instalado na organização e permissões admin/push/pull nos sete repositórios.
- CI Actions básico por repositório e workflow de adicionar novas Issues/PRs ao Project #1 em vários repositórios.

### Ainda não está implementado/validado

- Visibilidade/estrutura e custom fields atuais do Project #1 via API de Projects.
- Intake preview/commit multi-repo.
- Registry simultâneo de vários repositórios no Desktop (o scaffold atual seleciona um workspace ativo).
- Scheduler multi-run, leases, worktrees concorrentes e resource budget.
- Event ledger persistente, outbox e replay/SSE.
- Supervisão de processo/PTY conectada ao NAF e streaming no Desktop.
- Policy engine executável, approval persistence e grants ligados a cada operação.
- Hooks padronizados, commit-msg, quality profiles, CI gates uniformes e templates de PR.
- GitHub event sync com polling incremental/webhook e Project reconciliation/backfill.

### Ordem recomendada

1. **Quality baseline:** aprovar a matriz por repositório em `docs/implementation/QUALITY-BASELINE.md`; implementar QG1/QG1b e QG2 em pilotos controlados antes de ampliar a execução. A baseline é documental e ainda não ativa hooks, workflows ou branch rules.
2. **Contracts + intake:** modelo de Task/Issue/Mission, preflight, risk/PR/profile, criação confirmada e Project #1.
3. **Event backbone local:** SQLite ledger/outbox, NAF event contract, stream SSE/replay, IPC tipado e tela de runs.
4. **Scheduler/worktrees:** leases, DAG/dependencies, resource limits, isolamento e cancel/pause/resume.
5. **PR/review orchestration:** evaluator independente, SHA-pinned findings, approvals e integração conforme perfil.
6. **Post-merge + observability:** deploy/smoke, health, rollback e métricas.

Cada fase termina em evidência automatizada e revisão do comportamento. Nenhum workflow remoto, política ou deploy será ativado só por estar descrito aqui.
