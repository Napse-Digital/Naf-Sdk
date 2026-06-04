# tests/unit

Unit tests puros. **Sem IO** (sem rede, sem banco, sem filesystem fora de tmp_path).

Cada arquivo de teste espelha o módulo testado (ex.: `tests/unit/naf_sdk/contracts/test_agent.py` → `packages/naf-sdk/src/naf_sdk/contracts/agent.py`).

Cobertura mínima: 80% nos módulos alterados (gate `coverage_min_80_changed`).
