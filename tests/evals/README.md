# tests/evals

Casos executáveis de avaliação, organizados por agente:

```text
tests/evals/agents/<agent-id>/
```

Cada suite cobre, conforme aplicável:

- Tool selection.
- Memory recall e isolamento tenant.
- Policy enforcement.
- Qualidade e grounding da resposta.
- Comportamento específico definido no manifesto do agente.

O contrato vive em `.napse/evals/agents/<agent-id>.yaml`; baselines vivem em
`.napse/evals/baselines/<agent-id>/`.

Evaluator roda em contexto separado. Gates `eval_contract_per_agent` e
`evals_skills_memory_policy` bloqueiam ativação/release. Após 3 falhas no mesmo
eval, escalar.
