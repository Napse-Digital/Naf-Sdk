# NAF SDK — Aprendizados

> Memória persistente do agente. Cada entrada é uma lição extraída de execução real, não especulação.

## Convenções

- Formato: `## [YYYY-MM-DD] título curto`
- Cada entrada deve ter: **Contexto** (1 linha), **Lição** (o que mudou), **Origem** (PR/task/incidente).
- Anti-pattern: lições genéricas tipo "ler antes de codar". Só entram lições com pegada concreta.

---

## [2026-06-04] NAPSE-7 foi reescrita; ler comentários, não apenas description

**Contexto**: Issue NAPSE-7 ("Decidir stack de dados") descreve MVP com pgvector-only. Resolução nos comentários inverte para 4 datastores.
**Lição**: o description do Linear é a pergunta original; a decisão fica nos comentários. Sempre ler `list_comments` antes de planejar.
**Origem**: Missão 0 — leitura inicial das fontes.

## [2026-06-04] Página NOF está vazia

**Contexto**: NOF é referência canônica para metodologia de operação. Página existe mas está vazia.
**Lição**: pré-requisito explícito da F8 (Agente de Gestão do Conhecimento) é preencher NOF antes. Bloquear F8 até NOF estar materializado.
**Origem**: Missão 0 — leitura inicial das fontes.

## [2026-06-04] Página "Arquitetura da Empresa" usa nomenclatura morta

**Contexto**: Página ainda lista `ClinicCortex` como camada de observabilidade. NAPSE-5 (Done) substituiu por `GovernanceCortex`.
**Lição**: divergência entre Notion (não atualizado) e Linear (decisão tomada). `/state-sync` precisa propagar Linear → Notion. Tratar Linear como mais recente quando Done > Notion edit timestamp.
**Origem**: Missão 0 — leitura inicial das fontes.
