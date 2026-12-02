# Auditoria — Fronteira NAF / Chavess

Data de reconciliação: 2026-12-02

## Veredicto

Chavess é uma ferramenta opcional de engenharia de software, não uma camada do
runtime NAF, um agent factory ou um requisito para desenvolver/operar o produto.
NAF é a fonte de verdade para identidade, construção, capacidades, configuração,
runtime, governança e memória persistente dos agentes.

## Delimitação

- NAF SDK: identidade, construção, lifecycle, capacidades, runtime, políticas e
  memória durável dos agentes.
- Chavess: ferramenta auxiliar para planejamento, execução, gates e avaliação
  de tarefas de engenharia de software.
- tooling/chavess/: código upstream vendorizado e pinado.
- .chavess/: contexto operacional local gerado, ignorado pelo Git e descartável.
- .napse/ e docs/: contexto canônico e durável do NAF/produto.
- GitHub Actions: executor de CI/CD; Chavess pode orquestrar ou registrar o ciclo,
  mas não substitui os runners.

## Correções implementadas nesta revisão

- O adapter passa explicitamente o caminho de .chavess/state.sqlite ao CLI,
  alinhado com o bootstrap local.
- O adapter trata timeout e falha de inicialização do processo como erros de
  domínio e mantém allowlist, argumentos separados e shell=False.
- O adapter reporta Chavess como integração opcional e não menciona submodules.
- O diretório .chavess/ deixou de ser versionado como requisito; seus documentos
  históricos permanecem recuperáveis no commit anterior e seu contexto canônico
  foi consolidado em docs/ e .napse/.
- Criado workflow independente para typecheck, testes, build e init/audit de
  fixture descartável do vendor.
- Criado workflow mensal para detectar novo commit upstream. Atualização exige
  revisão humana e PR dedicado; não há sincronização automática de código.

## Limites que continuam explícitos

- A existência do adapter não prova que o NAF o exponha como ferramenta ativa
  a um agente; a integração de produto deve ser validada separadamente.
- O harness não é um sandbox de segurança para executar código não confiável.
- Approval Center, isolamento de processo/rede, streaming/cancelamento e demais
  capacidades de execução continuam sujeitos às suas próprias implementações
  e avaliações.
- Não considerar a ferramenta pronta para execução autônoma irrestrita.
