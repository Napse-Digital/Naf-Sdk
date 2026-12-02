"""napse-core — Harness, NOF, missions, tasks, gates and state synchronization."""

from napse_core.chavess_adapter import (
    ChavessAdapter,
    ChavessAdapterError,
    ChavessResult,
)
from napse_core.roles import BuildAgentContract, BuildAgentRole, default_build_agent_contracts

__version__ = "0.0.0"

__all__ = [
    "BuildAgentContract",
    "BuildAgentRole",
    "ChavessAdapter",
    "ChavessAdapterError",
    "ChavessResult",
    "__version__",
    "default_build_agent_contracts",
]
