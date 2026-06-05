"""Build-time agent roles used by the Napse Core harness."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class BuildAgentRole(StrEnum):
    PLANNER = "planner"
    GENERATOR = "generator"
    EVALUATOR = "evaluator"
    FIXER = "fixer"


@dataclass(frozen=True)
class BuildAgentContract:
    role: BuildAgentRole
    description: str
    may_write_files: bool
    requires_eval: bool = True
    checkpoint_required: bool = True
    sensitive_actions_require_approval: bool = True


def default_build_agent_contracts() -> tuple[BuildAgentContract, ...]:
    """Return the default self-construction roles for Napse Core."""

    return (
        BuildAgentContract(
            role=BuildAgentRole.PLANNER,
            description="Reads sources and produces approved plans before code changes.",
            may_write_files=False,
        ),
        BuildAgentContract(
            role=BuildAgentRole.GENERATOR,
            description="Implements approved plans under task locks.",
            may_write_files=True,
        ),
        BuildAgentContract(
            role=BuildAgentRole.EVALUATOR,
            description="Runs gates and evals without fixing its own findings.",
            may_write_files=False,
        ),
        BuildAgentContract(
            role=BuildAgentRole.FIXER,
            description="Fixes evaluator findings and escalates after repeated failures.",
            may_write_files=True,
        ),
    )
