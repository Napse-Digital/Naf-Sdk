# UI-07-AGENT-REGISTRY — Agent Registry

**Rota:** `/agents` e `/agents/:id`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Catalogar agentes e capacidades sem conceder autoridade pelo nome do papel.

## 2. Layout e hierarquia visual

Tabela de agentes; owner; versão; purpose; model profile; runtime; tools; memory; policies; autonomy map; eval baseline; recent runs; status.

## 3. Dados e origem

AgentSpec, AgentVersion, CapabilitySpec, ModelProfile, ToolSpec, Policy, Grant, EvalManifest, AgentRun.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Criar proposta; versionar contrato; executar sandbox; avaliar; ativar/suspender/retirar; inspecionar execuções.

## 5. Regras de negócio específicas

Agente novo segue proposal→contract→sandbox→eval→approval→active. Owner humano obrigatório. Alteração em prompt/model/tool/policy exige eval relevante.

## 6. Estados da tela

Draft sem eval não pode executar produção. Provider indisponível impede run e mostra motivo.

## 7. Eventos e telemetria

agent.proposed/versioned/evaluated/activated/suspended/retired.

## 8. Permissões e segurança

Status `active` não significa grant irrestrito. Ações são autorizadas individualmente.

## 9. Critérios de aceite

AC-AGENT-01: agente ativo tem owner/contract/eval. AC-AGENT-02: mudança relevante exige reavaliação.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
