# ADR-0004 — Autonomia e autorização por ação

**Status:** Accepted  
**Decisão:** Grants e autonomia são definidos por principal, ação, recurso, contexto, limites e período.

## Contexto

Um agente especialista não deve obter autoridade universal por ser designado coordenador, executor ou governance agent.

## Decisão

Adotar níveis A0–A3 como classificação auxiliar. A4 não existe. A policy engine e grant são obrigatórios para toda mutação sensível; ações sem grant não recebem autonomia implícita.

## Consequências

- A UI apresenta escopo e consequências antes da aprovação.
- Tools externas e GitHub writes começam em A1.
- Revogação bloqueia ações futuras.
- Resultado HITL não pode ser marcado aprovado por agente executor.
