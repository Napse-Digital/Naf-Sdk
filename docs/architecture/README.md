# Arquitetura do NAF SDK

Esta pasta contém as especificações arquiteturais vigentes do NAF. Elas descrevem contratos e decisões; o estado implementado deve ser comprovado no código, migrations, testes e CI.

## Documentos de entrada

- [NAF Technical Specification](NAF-TECHNICAL-SPEC.md) — fronteiras, componentes, estado de implementação e próximos incrementos.
- [Local-First Platform Architecture](local-first-platform.md) — execução local, egress externo, rede, persistência e segredos.
- [Deep Agents Migration](deep-agents-migration/README.md) — decisão aceita, arquitetura, requisitos, design, tarefas e validação da adoção.
- [ADR-0009 — Deep Agents Runtime Adoption](../adr/ADR-0009-deep-agents-runtime-adoption.md) — decisão arquitetural e limites da migração.

## Regras de leitura

- Código e testes determinam o comportamento efetivamente implementado.
- ADRs aceitas determinam decisões arquiteturais.
- Especificações definem o comportamento pretendido e critérios de aceite.
- Um componente só muda para implementado quando existe evidência de integração e validação.
- Alterações arquiteturais devem atualizar o documento canônico afetado, não criar uma segunda especificação concorrente.