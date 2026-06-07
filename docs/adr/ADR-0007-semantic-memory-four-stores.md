# ADR-0007: NAF Memory com quatro stores e fallback local

- **Status**: accepted
- **Data**: 2026-06-07
- **Decisores**: Codex, humano
- **Linear**: NAPSE-14, NAPSE-30

## Contexto

O Notion e o master prompt exigem memória em quatro stores desde o MVP:
Postgres, Redis, Qdrant e Neo4j. O código anterior tinha apenas interfaces e
adapters in-memory.

## Decisão

Implementar a interface `MemoryStore`, `PostgresMemoryStore`, adapter Qdrant
HTTP em `packages/connectors`, cache local Redis-shaped e graph store local
compatível com Neo4j como fallback. Qdrant e Postgres são concretos quando
configurados; execução local continua funcionando sem infraestrutura externa.

Memória ativa deve excluir missões/tasks finalizadas. O histórico durável fica
em memória episódica sumarizada.

## Consequências

- Qdrant melhora retrieval, mas não bloqueia o grafo.
- Postgres é o source of truth quando `POSTGRES_DSN` estiver configurado.
- Epsódios podem ser recuperados; missões/tasks concluídas não voltam como
instrução ativa.

## Alternativas consideradas

- pgvector-only: rejeitado pela decisão canônica de quatro datastores.
- Apenas in-memory: insuficiente para o caminho de CI/CD e continuidade.

