# NAF SDK — Progress

Running journal de execução. Atualizado por agentes ao final de cada task.

## 2026-06-04 — Missão 0 (bootstrap)

- [x] Leitura das fontes de verdade: Notion (NAF SDK PRD, Especificação Técnica, Arquitetura Técnica, Arquitetura da Empresa, NOF, Napse Core) + Linear (NAPSE-5, 6, 7, 8, 20).
- [x] Síntese registrada em `.napse/context/product.md` e `.napse/context/architecture.md`.
- [x] Diretório `NAPSE SKD` (vazio, herdado) removido.
- [x] Git inicializado em branch `main`.
- [x] Python 3.12.13 instalado via uv. uv 0.11.19 instalado em `~/.local/bin`.
- [x] `.gitignore` e `.python-version` criados.
- [ ] Contrato `.napse/` completo.
- [ ] `AGENTS.md`, `CLAUDE.md`, `docs/prompts/NAF_SDK_MASTER_PROMPT.md`.
- [ ] Skeleton do monorepo.
- [ ] uv workspace + lockfile.
- [ ] GitHub Actions CI.
- [ ] Registro dos MCPs (Notion, Linear) em Claude Code e Codex.
- [ ] Reconciliação Linear (issues F4, F7, F8, naf-mcp, Napse Core/Harness, outbound MCP, KM Agent, CI/CD; ajustes NAPSE-13/16/18/19).
- [ ] Commit final da Missão 0.

## Decisões aplicadas (origem: Notion + Linear)

- **Stack de dados (NAPSE-7 atualizada 2026-06-04)**: Postgres + Redis + Qdrant + Neo4j entram desde o início, cada um com função distinta. Supera a versão "pgvector-only".
- **Auth (NAPSE-8)**: GoTrue self-hosted + RLS no Postgres.
- **Observabilidade IA (NAPSE-8)**: Langfuse, descartando LangSmith.
- **Runtime (NAPSE-20)**: camada separada. MVP = embedded simples; formalização pós-MVP.
- **Coordenação multiagente (NAPSE-6/20)**: regra de ouro — **NOF especifica · AgentCortex decide · Runtime executa.**
- **GovernanceCortex (NAPSE-5)**: nome único do plano de governança transversal. `ClinicCortex` deixa de existir como nome de plano transversal.

## Pendências para `/state-sync`

- Página Notion "Arquitetura da Empresa" ainda usa `ClinicCortex` como camada de observabilidade — desatualizada vs. NAPSE-5. Atualizar quando state-sync rodar.
- Página NOF está vazia — precisa ser preenchida antes da Missão F8 (Agente de Gestão do Conhecimento).
