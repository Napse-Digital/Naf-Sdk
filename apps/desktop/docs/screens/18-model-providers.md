# UI-18-MODEL-PROVIDERS — Model Providers & Routing

**Rota:** `/providers`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Conectar, testar, selecionar e governar provedores/modelos locais e externos.

## 2. Layout e hierarquia visual

Provider cards; local/cloud tags; endpoint; auth status; model catalog; model capability detail; default model; routing priorities; budget; egress/data policy; health/tests.

## 3. Dados e origem

Provider, Model, ModelProfile, CredentialRef, Capability, RoutePolicy, UsageRecord.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Adicionar/editar/remover provider; salvar secret; testar; descobrir modelos; escolher default; configurar rota/fallback/limits.

## 5. Regras de negócio específicas

Credential never renderer/Git. Local-first. Cloud fallback opt-in. Model capability declara tools/streaming/context; unsupported behavior is disabled. Test never triggers model billable generation unless explicitly invoked.

## 6. Estados da tela

Offline: preserve saved config. Secret vault unavailable: block save. Endpoint timeout: show last checked and error. Model listing unsupported: manual entry.

## 7. Eventos e telemetria

provider.created/configured/health_changed; model.selected; route.selected; budget.exceeded.

## 8. Permissões e segurança

Secret changes require owner; data egress follows policy.

## 9. Critérios de aceite

AC-PROV-01: Ollama/LM Studio health. AC-PROV-02: cloud key never returned. AC-PROV-03: no automatic cloud fallback.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
