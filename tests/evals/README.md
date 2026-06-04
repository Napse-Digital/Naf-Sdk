# tests/evals

Evaluator suite. Cobre:

- **Tool selection** — agente escolhe a tool certa para a tarefa.
- **Memory recall** — recuperação correta dos 4 stores.
- **Policy enforcement** — PolicySkill barra ações fora de escopo.
- **Response quality** — score mínimo (a definir; baseline em `.napse/evals/`).

Evaluator roda em contexto separado (Planner/Generator/Fixer não veem os baselines). Após 3 falhas no mesmo eval, escalar.

Gate `evals_skills_memory_policy` no CI.
