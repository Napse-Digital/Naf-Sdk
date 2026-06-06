# infra/ci

Helpers reutilizáveis para o pipeline CI (composite actions, scripts, configs de pyright/ruff específicos do CI).

Workflows ficam em `.github/workflows/`.

## Skill choreography gate

`tools/ci/check_skill_choreography.py` aplica no git/CI a coreografia do Napse
Core: o master prompt precisa declarar quando chamar as skills, os checkpoints
precisam registrar `next_agent`, e PRs com mudanças relevantes precisam atualizar
`.napse/progress.md` e `.napse/context/sources.yaml`.
