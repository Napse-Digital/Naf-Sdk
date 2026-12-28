# Handoff de implementação

**Snapshot:** 2026-12-28  
**Baseline verificada:** 57c8a4547d4479628b6c4e2c436dc775b7473eda

- A migração do workspace operacional antigo foi preservada em docs/legacy/napse-workspace/.
- Contextos derivados, mapas, context packs, tarefas e memória antigos foram arquivados fora de .napse/. O diretório de continuidade contém apenas README, project-state, sources, tasks/README e progress.
- O .napse/tasks/ não espelha mais Issues do Linear nem afirma ser fonte de WorkUnits.
- O NAF atual está em Napse-Digital/napse-agent-framework; ALDC mantém registro e lifecycle de engenharia.
- Este repositório é referência histórica. Não reutilizar pressupostos de arquitetura, Desktop, Cortex ou runtime sem reconciliação explícita com os contratos vigentes.

**Continuidade:** trabalhar aqui apenas quando solicitado para manutenção histórica ou recuperação seletiva de ativos.
