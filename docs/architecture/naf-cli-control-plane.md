# NAF CLI — telas e comandos planejados

Data: 2026-06-04
Status: planejamento; implementação em NAPSE-35 após estabilização dos contratos.

## Princípios

- CLI é control plane sobre contratos canônicos de `naf-api`/`naf-mcp`.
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
| `napse status` | resumo de missão, tasks, gates, evals e bloqueios | `naf-mcp:interna` |
| `napse audit` | auditoria do projeto e do Harness Napse Core | `naf-mcp:interna` |
| `napse mission list` | missões, status e progresso | `naf-mcp:interna` |
| `napse task list` | board de tasks e locks | `naf-mcp:interna` |
| `napse gates run <task>` | execução e evidência dos gates | `naf-mcp:interna` |
| `napse eval run <agent>` | suites, baseline, regressões e PASS/FAIL | `naf-mcp:interna` |
| `napse checkpoint` | checkpoint obrigatório da sessão | `naf-mcp:interna` |
| `napse tools list` | capabilities e saúde dos conectores | `naf-api`/`naf-mcp` |
| `napse tools configure <id>` | configuração posterior tenant-aware | `naf-api`/`naf-mcp` |
| `napse mcp serve` | sobe a superfície MCP configurada | `naf-mcp` |

## Tela `napse status`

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

## Tela `napse eval run <agent>`

```text
Agent: knowledge-management
Manifest: FOUND        Cases: MISSING        Baseline: MISSING
Status: BLOCKED
Reason: NOF ainda não materializado

Activation: DENIED
```

## Tela `napse checkpoint`

```text
Checkpoint de sessão
[x] .napse/progress.md
[x] .napse/context/sources.yaml
[x] .napse/memory/LEARNINGS.md
[x] contextos duráveis aplicáveis

Resultado: PASS
```
