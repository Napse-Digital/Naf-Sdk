# NAPSE-30 — napse-core: capacidades de engenharia e integração opcional

**Status local**: planejada; escopo sujeito à reconciliação com os contratos atuais
**Linear**: NAPSE-30

## Decisão vigente

NAF SDK é responsável pela identidade, construção, capacidades, configuração,
runtime, governança e memória persistente dos agentes. Chavess é uma ferramenta
opcional especializada em engenharia de software. Não é agent factory, não é
runtime NAF e não é requisito para desenvolver, testar ou executar o produto.

O código vendorizado fica em tooling/chavess. O diretório .chavess/ é gerado,
ignorado pelo Git e descartável. O adapter em napse-core é uma integração
opcional e allowlisted. O contrato durável do NAF permanece em .napse/, docs/,
código e histórico Git.

## Evidência histórica

- O upstream Chavess foi validado em 2026-06-04 com typecheck e 16 testes.
- O audit original não reconhecia nativamente Python/uv/pyproject.toml nem o
  contrato .napse/.
- A implementação atual do adapter não equivale a expor uma ferramenta ativa
  para agentes; isso requer integração explícita e avaliação separada.

## Critérios de aceite — se a integração opcional for mantida

- [ ] Adapter detecta Python 3.12, uv, pyproject, testes e GitHub Actions.
- [ ] Adapter mantém allowlist, timeout, shell=False e banco local explícito.
- [ ] Ausência de Chavess não bloqueia import, testes, runtime ou desenvolvimento NAF.
- [ ] Operações internas de engenharia são expostas somente por contratos NAF
  autorizados, sem vazar contratos upstream.
- [ ] Todo agente NAF continua exigindo manifesto, casos, baseline e PASS.
- [ ] Checkpoints e memória durável pertencem ao NAF; estado Chavess é descartável.
- [ ] Testes provam que a integração é opcional e que a ausência do vendor é
  tratada sem falha do produto.
