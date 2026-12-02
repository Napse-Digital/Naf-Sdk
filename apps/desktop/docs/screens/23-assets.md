# UI-23-ASSETS — Assets & Capabilities

**Rota:** `/assets`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Promover trabalho validado a capacidades reutilizáveis sob manutenção da Napse.

## 2. Layout e hierarquia visual

Candidates; registry; asset detail; origin missions/results; eval baseline; owner; version; docs; usages; lifecycle and deprecation.

## 3. Dados e origem

Capability, Skill, CapabilityAsset, Component, Playbook, Template, PromotionRecord, EvalRun.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Create candidate; validate repeatability; assign owner; promote; publish internally; version; deprecate.

## 5. Regras de negócio específicas

Single success is insufficient. Promotion requires repeated evidence, evaluator, owner, docs, tests, version, maintenance plan and approval.

## 6. Estados da tela

Candidate incomplete stays candidate; deprecated asset remains searchable with warning.

## 7. Eventos e telemetria

asset.candidate/promoted/versioned/reused/deprecated.

## 8. Permissões e segurança

Promotion of shared org asset requires authorized owner.

## 9. Critérios de aceite

AC-ASSET-01: asset has provenance and eval. AC-ASSET-02: use in second project is traceable.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
