<!--
  CONTEXT.md — Glossário do control plane visual da Napse (apps/web).
  Responsabilidade: linguagem de produto Napse-facing usada na UI. Não é spec nem
  scratchpad de implementação — apenas termos. Decisões de UI ficam em DESIGN.md;
  decisões arquiteturais em .napse/decisions/ e docs/adr/.
-->

# Napse — Control Plane (apps/web)

Frontend que **observa, configura e opera** sobre os contratos canônicos de
`apps/api`/`apps/mcp`. Este glossário fixa a linguagem **Napse-facing** (a que
aparece na tela); o backend pode usar o termo técnico equivalente nos contratos.

## Language

**Workspace**:
A fronteira de isolamento do cliente na UI — onde vivem connectors tenant-scoped,
memória de tenant e RLS. É o rótulo de produto para o que o backend chama _tenant_.
_Avoid_: Tenant (só em contrato/backend, nunca na UI), Conta, Organização, Projeto.

**Ambiente**:
O alvo de deploy para o qual o control plane aponta (`local`, `staging`, `prod`).
Eixo **separado** do Workspace e read-only; já exibido como chip no topbar.
_Avoid_: Environment (usar pt-BR), Stage, Instância.
