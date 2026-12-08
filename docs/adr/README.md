# docs/adr

**Architecture Decision Records.** Use MADR-like format:

```
# ADR-NNNN: <título>

- **Status**: proposed | accepted | superseded
- **Data**: YYYY-MM-DD
- **Decisores**: ...
- **Linear**: NAPSE-XX (se aplicável)

## Contexto

## Decisão

## Consequências

## Alternativas consideradas
```

ADRs em ordem cronológica. Quando uma ADR for superada por outra, link bidirecional.

**ADRs herdadas do Linear** (importar nas próximas missões):

- ADR-0001 — Stack de dados: 4 datastores (NAPSE-7).
- ADR-0002 — Auth GoTrue self-hosted + RLS (NAPSE-8).
- ADR-0003 — Observabilidade Langfuse (NAPSE-8).
- ADR-0004 — Fronteira NOF × AgentCortex × Runtime (NAPSE-6 + NAPSE-20).
- ADR-0005 — GovernanceCortex como nome único do plano transversal (NAPSE-5).

**ADRs materializadas no repo**:

- ADR-0006 — Coding agent LangGraph local-first.
- ADR-0007 — NAF Memory com quatro stores e fallback local.
- ADR-0008 — Ownership Codex/Claude e nomenclatura kernel.

- ADR-0009 — Deep Agents como harness padrão de agentes NAF; LangGraph permanece runtime e motor de workflows determinísticos.
