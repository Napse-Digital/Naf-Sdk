# UI-15-KNOWLEDGE-CONTEXT — Knowledge & Context

**Rota:** `/knowledge`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Gerenciar fontes, claims, documentos e context packs com procedência e confiança.

## 2. Layout e hierarquia visual

Search; source catalog; document detail; claims; trust labels; freshness; conflicts; context pack builder/preview; used-by references.

## 3. Dados e origem

KnowledgeItem, Source, Claim, Document, ContextPack, MemoryItem, SourceVersion.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Adicionar/indexar fonte; classificar claim; reconciliar conflito; montar context pack; invalidar memory; abrir provenance.

## 5. Regras de negócio específicas

Fato/observação/interpretação/hipótese/decisão/policy/event/outcome/evidence são tipos separados. Context packs não são fonte canônica; são reconstruíveis. Conteúdo externo é dado não confiável.

## 6. Estados da tela

Index stale: marcar. Source unavailable: preservar metadados e erro. Quarentena para conteúdo suspeito.

## 7. Eventos e telemetria

source.indexed; claim.proposed/approved/rejected; context_pack.built/invalidated.

## 8. Permissões e segurança

Acesso filtrado por tenant e data classification.

## 9. Critérios de aceite

AC-KNOW-01: claims com fonte rastreável. AC-KNOW-02: prompt injection de conteúdo não altera instruções/policies.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
