"""napse-core — Harness, NOF, missões, tasks, gates e state-sync.

Skills build-time do Napse Core. Ver `docs/prompts/NAF_SDK_MASTER_PROMPT.md`.
"""

from napse_core.roles import BuildAgentContract, BuildAgentRole, default_build_agent_contracts

__version__ = "0.0.0"

__all__ = [
    "BuildAgentContract",
    "BuildAgentRole",
    "__version__",
    "default_build_agent_contracts",
]
