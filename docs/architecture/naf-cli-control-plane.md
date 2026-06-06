# NAF CLI — telas e comandos planejados

Data: 2026-06-04
Status: F0 bootstrap iniciado em `packages/cli` com stdlib `argparse`.

## Princípios

- CLI é control plane sobre contratos canônicos de `apps/api`/`apps/mcp`.
- Não contém orquestração paralela.
- Configura tools/connectors posteriormente, sem embutir adapters concretos no SDK.
- Exibe progresso, gates, evals, auditoria e checkpoint.
- Identidade `NAPSE` desenhada com caracteres `@`.

## Entrada

```text
@@@   @@@   @@@@@@   @@@@@@@    @@@@@@   @@@@@@@
@@@@  @@@  @@@  @@@  @@@  @@@  @@@       @@@
@@ @@ @@@  @@@@@@@@@  @@@@@@@    @@@@@@   @@@@@@
@@  @@@@@  @@@  @@@  @@@             @@@  @@@
@@   @@@@  @@@  @@@  @@@        @@@@@@   @@@@@@@

NAPSE control plane
```

## Comandos planejados

| Comando | Tela/resultado | Contrato canônico |
|---|---|---|
| `naf status` | resumo de missão, fase e regra de ouro | `apps/mcp:interna` |
| `naf audit` | auditoria do projeto e do Harness Napse Core | `apps/mcp:interna` |
| `naf mission list` | missões, status e progresso | `apps/mcp:interna` |
| `naf task list` | board de tasks e locks | `apps/mcp:interna` |
| `naf gates` | lista gates obrigatórios locais/CI | `apps/mcp:interna` |
| `naf eval run <agent>` | suites, baseline, regressões e PASS/FAIL | `apps/mcp:interna` |
| `naf checkpoint` | checkpoint obrigatório da sessão | `apps/mcp:interna` |
| `naf tools list` | capabilities e saúde dos conectores | `apps/api`/`apps/mcp` |
| `naf tools test <id>` | teste de adapter; F0 reprova adapters planejados | `apps/api`/`apps/mcp` |
| `naf mcp serve` | sobe a superfície MCP configurada | `apps/mcp` |

## Tela `naf status`

```text
Projeto: NAF SDK — MVP                 Branch: main
Missão: M0.13                          Estado: DONE

Tasks       1 planejada   0 executando   0 bloqueadas
Gates       ruff PASS | pyright PASS | pytest BLOCKED (0 tests)
Agent evals knowledge-management BLOCKED (NOF vazio)
Checkpoint  pendente nesta sessão

Harness     Napse Core adapter: PLANNED (NAPSE-30)
Upstream    Chavess engine: HEALTHY
```

## Tela `naf eval run <agent>`

```text
Agent: knowledge-management
Manifest: FOUND        Cases: MISSING        Baseline: MISSING
Status: BLOCKED
Reason: NOF ainda não materializado

Activation: DENIED
```

## Tela `naf checkpoint`

```text
Checkpoint de sessão
[x] .napse/progress.md
[x] .napse/context/sources.yaml
[x] .napse/memory/LEARNINGS.md
[x] contextos duráveis aplicáveis

Resultado: PASS
```
