# Relatório — Harness, NAF CLI e Frontend

Data: 2026-06-04

## Escopo

Este relatório consolida:

1. O papel do Chavess como engine/control plane upstream do Harness, encapsulado
   pelo adapter Napse Core.
2. A regra de eval obrigatório por agente.
3. As telas e comandos planejados da NAF CLI.
4. O mapa funcional de telas do frontend NAF SDK.

## Artefatos

- `docs/architecture/harness-chavess-audit.md`
- `docs/architecture/naf-cli-control-plane.md`
- `docs/architecture/naf-frontend-control-plane.md`

## Decisões

- `.napse/` é a única nomenclatura e contrato portátil exposto.
- Chavess é upstream técnico; seus nomes e contratos ficam encapsulados.
- Napse Core é dono do adapter e expõe o Harness via `apps/mcp:interna`.
- CLI e frontend usam os mesmos contratos canônicos e não orquestram em paralelo.
- Todo agente exige manifesto, casos, baseline e PASS antes de ativação/release.
- Toda sessão termina com cache checkpoint.

## Estado dos gates

- Ruff format: PASS.
- Ruff check: PASS.
- Pyright: PASS.
- Pytest/coverage: BLOCKED — 0 testes executáveis e cobertura 0%.
- Chavess upstream typecheck: PASS.
- Chavess upstream tests: PASS — 7 arquivos, 16 testes.

## Pendências

- Materializar adapter Chavess → Napse Core em NAPSE-30.
- Implementar NAF CLI após estabilização dos contratos em NAPSE-35.
- Refinar a identidade visual do frontend após o usuário fornecer referências.
- Implementar testes unitários e cobertura para fechar o gate local.
- Publicar este relatório no Notion após as ferramentas do plugin Notion serem
  carregadas em uma nova sessão.

## Ordem recomendada

1. Publicar este relatório no hub NAF SDK do Notion.
2. Sincronizar NAPSE-30, NAPSE-34 e NAPSE-35 no Linear.
3. Implementar testes mínimos para destravar pytest/coverage.
4. Reexecutar gates e criar o commit de checkpoint.
5. Iniciar F0 funcional apenas com estado externo/local reconciliado.
