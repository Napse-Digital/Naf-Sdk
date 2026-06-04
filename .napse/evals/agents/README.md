# Contrato de eval por agente

Cada arquivo `<agent-id>.yaml` declara o gate de qualidade obrigatório de um
agente interno ou runtime.

Campos mínimos:

- `agent_id`, `version` e `status`.
- Fontes de especificação e configuração avaliadas.
- Suites obrigatórias e seus casos.
- Métricas, thresholds e política de regressão.
- Caminho do baseline.
- Evidência do último resultado aprovado.
- Condições que invalidam o resultado.

Estados permitidos:

- `draft`: contrato incompleto; agente não pode ser ativado.
- `blocked`: contrato conhecido, mas bloqueado por fonte ou implementação.
- `active`: contrato completo e último resultado PASS.
- `retired`: agente desativado; baseline preservado para auditoria.

O gate `eval_contract_per_agent` bloqueia ativação/release quando o manifesto,
os casos, o baseline ou o último PASS estiverem ausentes.
