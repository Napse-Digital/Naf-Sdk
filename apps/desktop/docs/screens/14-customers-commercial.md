# UI-14-CUSTOMERS-COMMERCIAL — Customers & Commercial

**Rota:** `/customers`, `/commercial`  
**Status da especificação:** normativa  
**Estado no scaffold 0.1:** shell presente; detalhes funcionais conforme `README.md` e `SPEC.md`.

## 1. Objetivo

Conectar relacionamento com clientes, oportunidades, demandas, propostas e contratos.

## 2. Layout e hierarquia visual

Customer list/detail; contacts; interactions; leads; opportunities; stages; offers; proposals; contract refs; demand intake; activity.

## 3. Dados e origem

Customer, Contact, Interaction, Lead, Opportunity, Offer, Contract, Demand.

Cada informação deve expor sua origem canônica, timestamp de atualização e estado de qualidade quando aplicável.

## 4. Ações e interações

Criar/qualificar oportunidade; registrar interação; iniciar demand/discovery; aprovar follow-up; vincular projeto.

## 5. Regras de negócio específicas

Fonte primária por atributo deve ser declarada. Comunicação externa exige policy/consent. Customer data é tenant-isolated e não entra em memória compartilhada sem autorização.

## 6. Estados da tela

Integração não conectada: mostrar registro local se existir e marcar fonte. Dados parciais indicam sync status.

## 7. Eventos e telemetria

customer.*; opportunity.*; interaction.*; demand.created.

## 8. Permissões e segurança

Apenas principals autorizados podem abrir dados comerciais e informações contratuais.

## 9. Critérios de aceite

AC-COMM-01: oportunidade liga a demand/project. AC-COMM-02: envio externo sem approval/grant bloqueado.

## 10. Requisitos transversais

- Respeitar shell, navegação e atalhos definidos em `01-app-shell.md`.
- Não ocultar fonte, freshness, estado de sincronização ou erro de qualidade.
- Não mostrar ação que o principal não pode executar; o backend ainda revalida.
- Não considerar estado do modelo como estado canônico sem write validado.
- Toda mutação preserva histórico, evento e evidência de acordo com a criticidade.
