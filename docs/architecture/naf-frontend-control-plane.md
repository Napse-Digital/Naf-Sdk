# NAF Frontend — mapa funcional de telas

Data: 2026-06-04
Status: planejamento funcional; identidade visual aguarda imagens de referência.
Linear: NAPSE-34

## Princípios

- Frontend é control plane visual sobre contratos canônicos de `apps/api`/`apps/mcp`.
- Não contém lógica paralela de orquestração.
- Acompanha agentes, missões, tasks, gates, evals, memória, tools e auditoria.
- Configura tools/connectors posteriormente, com escopo tenant-aware.
- O desenho funcional abaixo não define estilo visual, cores, tipografia ou
  composição final; esses itens serão refinados com as imagens de referência.

## Navegação principal

```text
Visão geral
Agentes
Missões e tasks
Gates
Evals
Memória
Tools e conectores
Eventos e auditoria
Configurações
```

## 1. Visão geral

Objetivo: mostrar ao usuário o estado operacional do framework em uma tela.

```text
NAF SDK — MVP                         Ambiente: local

Missão ativa      M0.13 — upstream Chavess + evals
Tasks             1 planejada | 0 executando | 0 bloqueadas
Gates             3 PASS | 1 BLOCKED
Agentes           0 ativos | 1 bloqueado por eval
Tools             0 configuradas | contratos MCP planejados
Checkpoint        pendente nesta sessão

Bloqueios
- pytest/coverage: nenhum teste executável
- knowledge-management: NOF vazio, casos/baseline ausentes
```

Dados: progresso, locks, gates, evals, eventos e checkpoint.
Contratos: `apps/mcp:interna`.

## 2. Agentes

Objetivo: listar agentes e bloquear ativação quando o contrato de eval não passa.

```text
Agente                 Estado     Eval       Sessões   Última execução
knowledge-management   BLOCKED    MISSING    0         —
```

Ações:

- Abrir detalhes.
- Ativar/desativar, condicionado ao gate de eval.
- Ver configuração, policies, tools, memória e workflow.
- Executar eval.

Contratos: Agent, Session, Skill, Workflow, Policy e evals internos.

## 3. Detalhe do agente

Objetivo: explicar por que o agente pode ou não operar.

```text
knowledge-management                     Estado: BLOCKED

Contrato de eval
Manifesto      FOUND
Casos          MISSING
Baseline       MISSING
Último PASS    —
Ativação       DENIED

Bloqueador: NOF ainda não materializado
```

Abas funcionais:

- Visão geral.
- Configuração.
- Skills e tools.
- Workflow.
- Memória.
- Evals.
- Sessões.
- Eventos.

## 4. Missões e tasks

Objetivo: acompanhar o ciclo Planner → Generator → Evaluator → Fixer.

```text
Backlog          Em andamento       Em avaliação       Done
NAPSE-30         —                  —                  M0.12
```

Exibe:

- Missão, task, owner/papel, branch, lock, status e dependências.
- Critérios de aceite e artefatos.
- Gates e resultado do Evaluator.
- Histórico de handoff.

Contratos: Napse Core missions/tasks via `apps/mcp:interna`.

## 5. Gates

Objetivo: tornar qualidade e bloqueios verificáveis.

```text
Gate                         Resultado   Evidência
ruff_format                  PASS        5 files formatted
ruff_check                   PASS        All checks passed
pyright                      PASS        0 errors
pytest_unit / coverage       BLOCKED     0 tests; coverage 0%
eval_contract_per_agent      BLOCKED     cases/baseline ausentes
```

Ações:

- Rodar gate.
- Ver stdout/stderr e artefatos.
- Comparar execuções.
- Escalar após três falhas no mesmo gate.

## 6. Evals

Objetivo: operar a invariante de eval obrigatório por agente.

```text
Agente                 Manifesto   Casos     Baseline   Último PASS   Ativação
knowledge-management   FOUND       MISSING   MISSING    —             DENIED
```

Detalhes:

- Suites, métricas, thresholds e regressões.
- Configuração avaliada: prompt, tools, policies, modelo, memória e workflow.
- Baseline atual e comparação.
- Motivo de invalidação.

## 7. Memória

Objetivo: visualizar memória do sistema e do tenant sem romper isolamento.

Áreas:

- System Memory.
- Tenant Memory.
- Fontes e proveniência.
- Itens por Postgres, Redis, Qdrant e Neo4j.
- Checkpoints e aprendizados de sessão.

Regras:

- Isolamento tenant visível e auditável.
- Nenhum cruzamento de tenant fora de System Memory anonimizada.

## 8. Tools e conectores

Objetivo: configurar posteriormente adapters concretos sem colocá-los no núcleo.

```text
Connector        Capability       Estado        Escopo
—                —                não configurado —
```

Ações futuras:

- Descobrir capabilities MCP.
- Configurar credenciais e escopo tenant-aware.
- Testar saúde.
- Definir policies/permissões.
- Ativar/desativar.
- Ver chamadas e auditoria.

WhatsApp/Evolution aparecem aqui apenas quando houver adapter instalado.

## 9. Eventos e auditoria

Objetivo: explicar o que aconteceu, por quem e com qual contrato.

Filtros:

- Agent, session, workflow, task, tool call, gate, eval e checkpoint.
- Período, status, workspace e correlation ID.

Cada evento exibe:

- Ator/papel.
- Entrada e saída resumidas.
- Política aplicada.
- Evidência e rastreabilidade.
- Escritas externas Notion/Linear.

## 10. Configurações

Áreas:

- Workspace/tenant.
- Auth e RBAC.
- Model providers/OpenRouter.
- Datastores.
- Langfuse.
- MCP inbound/outbound.
- Políticas de checkpoint e retenção.

## Estados globais de UX

Toda tela deve representar explicitamente:

- `loading`
- `empty`
- `ready`
- `blocked`
- `degraded`
- `error`
- `permission_denied`

Bloqueios devem sempre informar causa, evidência e ação necessária.

## Pendência visual

As imagens que o usuário fornecerá definirão:

- Direção visual.
- Layout e densidade.
- Tipografia e cores.
- Componentes e padrões de interação.
- Responsividade.

Essas referências não alteram os contratos funcionais acima.
