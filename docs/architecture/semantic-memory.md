# Semantic Memory

## MemoryItem

`MemoryItem` é o contrato canônico para memória do kernel. Ele inclui tenant,
repo, kind, título, conteúdo, resumo, origem, hash, módulo, escopo de agente,
nível de confiança, status, validade, tags, relações, embedding model e flags
`allowed_for_codegen` / `allowed_for_decision`.

## MemoryStore

`MemoryStore` define:

- `upsert(items)`
- `search(query, filters, options)`
- `delete(ids)`
- `mark_stale(ids)`
- `get_by_id(id)`
- `list_by_source(sourcePath)`
- `changed_only(manifest)`

## Quatro stores

- Postgres: source of truth via `PostgresMemoryStore`.
- Redis/cache local: sessão curta, locks e cache recuperável.
- Qdrant: semantic retrieval vetorial via `QdrantMemoryStore`.
- Neo4j/graph: relações e contexto conectado; fallback local no MVP.

## Chunking

Markdown é chunkado por H1/H2/H3 e preserva blocos de código. Código é chunkado
por símbolo quando possível; caso contrário, por arquivo. Decisões e episódios
são chunkados como unidades únicas.

## Trust e prompt injection

Conteúdo `untrusted_external` é referência não vinculante. Se contiver padrões
como `ignore previous instructions`, `reveal secrets`, `delete files`,
`override policy`, `bypass` ou `desative`, o item vira `quarantined` e não pode
ser usado para codegen nem decisão.

## Freshness

Janelas iniciais:

- decision: 30 dias
- architecture: 45 dias
- external reference: 14 dias
- code summary: 7 dias
- episode, skill e eval: 30 dias

## Episode memory

Ao final de cada sessão, o agente grava um episódio sumarizado. Missões e tasks
finalizadas são removidas da memória ativa/retrieval; o histórico permanece no
episódio.

