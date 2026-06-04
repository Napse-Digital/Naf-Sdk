# .napse/evals/

Specs e baselines de evaluation para o **Evaluator agent** (contexto separado de Planner/Generator/Fixer).

O Evaluator não corrige código — ele **avalia** o output do Generator contra:

- Casos de eval em `tests/evals/`.
- Baselines salvos aqui (`<eval-name>.baseline.json`).
- Política de regressão: pior que baseline em qualquer eixo = gate falha.

Após 3 falhas consecutivas no mesmo eval, escalar (não retentar em loop).
