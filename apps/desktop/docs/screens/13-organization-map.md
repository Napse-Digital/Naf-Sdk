# UI-13-ORGANIZATION-MAP — Organization Map

**Rota:** `/organization`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Expor mapa integrado da empresa, suas entidades, estruturas e relações.

## 2. Layout e hierarquia visual

Visão em grafo/lista; filtros por domínio/tipo/status; inspector de entidade; relationship timeline; source/provenance; links para projects/tasks/decisions/evidence.

## 3. Dados e origem

Organization, Principal, Team, Customer, Project, Process, Resource, Capability, Relationship, Claim.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Explorar entidade; navegar relação; criar/editar registro autorizado; ver versões; resolver alias/conflito.

## 5. Regras de negócio específicas

IDs canônicos; relações são entidades de primeira classe quando possuem significado/histórico. Claim não aprovado permanece marcado como proposed/hypothesis.

## 6. Estados da tela

Sem dados: mostrar mapa inicial vazio. Relação stale: indicar versão. Conflito de fontes: apresentar alternativas sem sobrescrita automática.

## 7. Eventos e telemetria

entity.*; relationship.*; claim.*; projection.updated.

## 8. Permissões e segurança

Dados sensíveis e de clientes respeitam classificação e isolamento.

## 9. Critérios de aceite

AC-ORG-01: navegação preserva IDs. AC-ORG-02: toda afirmação decisória aponta source refs.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
