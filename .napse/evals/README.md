# .napse/evals/

Contratos e baselines de avaliação do Harness/Napse Core.

## Invariante

Todo agente interno ou runtime precisa, antes de ativação ou release:

1. Manifesto em `agents/<agent-id>.yaml`.
2. Casos executáveis em `tests/evals/agents/<agent-id>/`.
3. Baseline versionado em `baselines/<agent-id>/`.
4. Resultado PASS rastreável ao commit/configuração avaliada.

Mudanças de prompt, tools, policies, modelo, memória ou workflow invalidam o
resultado anterior e exigem reexecução dos evals afetados.

O Evaluator roda em contexto separado de Planner/Generator/Fixer e não corrige
código. Regressão abaixo do baseline falha o gate. Após 3 falhas consecutivas no
mesmo eval, escalar.

Ver `agents/README.md` para o contrato mínimo.
