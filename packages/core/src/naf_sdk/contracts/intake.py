"""Typed contracts for preflight task intake and approval-bound commits."""

from __future__ import annotations

import re
from datetime import datetime
from enum import StrEnum
from typing import Literal
from uuid import uuid4

from pydantic import Field, field_validator, model_validator

from naf_sdk.contracts.models import ContractModel

_MIN_REPOSITORIES_FOR_MULTI_REPO = 2


class IntakeRiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DeliveryProfile(StrEnum):
    RAPID = "rapid"
    STANDARD = "standard"
    STRICT = "strict"


class PullRequestDisposition(StrEnum):
    NONE = "none"
    DRAFT = "draft"
    REQUIRED = "required"
    MULTI_REPO = "multi_repo"


class IntakeChangeKind(StrEnum):
    CODE = "code"
    DOCUMENTATION = "documentation"
    CONFIGURATION = "configuration"
    INFRASTRUCTURE = "infrastructure"
    DATA = "data"
    OPERATIONS = "operations"


class IntakeEnvironment(StrEnum):
    LOCAL = "local"
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class IntakeSource(StrEnum):
    CHAT = "chat"
    DESKTOP = "desktop"
    CLI = "cli"


class IntakeQualityGate(StrEnum):
    QG0_INTAKE = "QG0"
    QG1_PRE_COMMIT = "QG1"
    QG1B_COMMIT_MESSAGE = "QG1b"
    QG2_CI = "QG2"
    QG3_REVIEW = "QG3"
    QG4_MERGE = "QG4"
    QG5_POST_MERGE = "QG5"


class IntakeApprovalRequirement(StrEnum):
    CREATE_WORK_ITEMS = "create_work_items"
    HUMAN_REVIEW = "human_review"
    MERGE = "merge"
    PRODUCTION_DEPLOY = "production_deploy"
    CROSS_REPOSITORY_INTEGRATION = "cross_repository_integration"


class IntakeCommitStatus(StrEnum):
    COMMITTED = "committed"
    PARTIAL = "partial"


class IntakeExternalCheckStatus(StrEnum):
    NOT_CHECKED = "not_checked"


class IntakeTaskProposal(ContractModel):
    """One proposed GitHub Issue; no Issue is created by this contract."""

    task_key: str = Field(min_length=2, max_length=64, pattern=r"^[a-z][a-z0-9_-]+$")
    repository: str = Field(min_length=3, max_length=200)
    title: str = Field(min_length=3, max_length=160)
    objective: str = Field(min_length=1, max_length=4000)
    context: str = Field(default="", max_length=12000)
    change_kind: IntakeChangeKind = IntakeChangeKind.CODE
    acceptance_criteria: tuple[str, ...] = Field(min_length=1, max_length=30)
    dependencies: tuple[str, ...] = ()
    risk_level: IntakeRiskLevel = IntakeRiskLevel.MEDIUM
    delivery_profile: DeliveryProfile = DeliveryProfile.STANDARD
    pr_disposition: PullRequestDisposition = PullRequestDisposition.REQUIRED
    target_environment: IntakeEnvironment = IntakeEnvironment.DEVELOPMENT
    quality_profile_id: str = Field(default="default", min_length=2, max_length=100)
    labels: tuple[str, ...] = ()

    @field_validator("repository")
    @classmethod
    def validate_repository(cls, value: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", value):
            raise ValueError("repository must use the owner/name form.")
        owner, name = value.split("/", maxsplit=1)
        if owner in {".", ".."} or name in {".", ".."}:
            raise ValueError("repository owner and name must be valid path segments.")
        return value

    @field_validator("acceptance_criteria")
    @classmethod
    def normalize_acceptance_criteria(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        normalized = tuple(value.strip() for value in values)
        if any(not value for value in normalized):
            raise ValueError("acceptance criteria cannot contain blank items.")
        return normalized

    @field_validator("dependencies")
    @classmethod
    def validate_unique_dependencies(cls, values: tuple[str, ...]) -> tuple[str, ...]:
        if len(values) != len(set(values)):
            raise ValueError("task dependencies must be unique.")
        return values

    @field_validator("quality_profile_id")
    @classmethod
    def validate_quality_profile_id(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*", value):
            raise ValueError("quality_profile_id must be a stable lowercase identifier.")
        return value


class IntakePreviewRequest(ContractModel):
    """Structured proposal supplied by chat, Desktop or a future CLI client."""

    mission_title: str = Field(min_length=3, max_length=180)
    mission_objective: str = Field(min_length=1, max_length=6000)
    source: IntakeSource = IntakeSource.CHAT
    tasks: tuple[IntakeTaskProposal, ...] = Field(min_length=1, max_length=30)

    @model_validator(mode="after")
    def validate_task_graph(self) -> IntakePreviewRequest:
        task_keys = [task.task_key for task in self.tasks]
        if len(task_keys) != len(set(task_keys)):
            raise ValueError("task_key values must be unique within a mission.")

        task_key_set = set(task_keys)
        for task in self.tasks:
            if task.task_key in task.dependencies:
                raise ValueError(f"task {task.task_key!r} cannot depend on itself.")
            missing = set(task.dependencies) - task_key_set
            if missing:
                raise ValueError(
                    f"task {task.task_key!r} references unknown dependencies: {sorted(missing)}."
                )

        remaining = set(task_keys)
        completed: set[str] = set()
        while remaining:
            ready = {
                task.task_key
                for task in self.tasks
                if task.task_key in remaining and set(task.dependencies).issubset(completed)
            }
            if not ready:
                raise ValueError("task dependencies must form an acyclic directed graph.")
            completed.update(ready)
            remaining.difference_update(ready)

        repository_count = len({task.repository for task in self.tasks})
        if repository_count < _MIN_REPOSITORIES_FOR_MULTI_REPO and any(
            task.pr_disposition == PullRequestDisposition.MULTI_REPO for task in self.tasks
        ):
            raise ValueError("multi_repo PR disposition requires at least two repositories.")
        return self


class IntakePlannedTask(ContractModel):
    """Policy-normalized proposal; requested and effective settings remain visible."""

    task_key: str
    repository: str
    title: str
    objective: str
    context: str
    change_kind: IntakeChangeKind
    acceptance_criteria: tuple[str, ...]
    dependencies: tuple[str, ...]
    risk_level: IntakeRiskLevel
    target_environment: IntakeEnvironment
    requested_delivery_profile: DeliveryProfile
    effective_delivery_profile: DeliveryProfile
    requested_pr_disposition: PullRequestDisposition
    effective_pr_disposition: PullRequestDisposition
    quality_profile_id: str
    labels: tuple[str, ...]
    required_quality_gates: tuple[IntakeQualityGate, ...]
    required_human_approvals: tuple[IntakeApprovalRequirement, ...]
    auto_merge_eligible: bool
    auto_merge_authorized: Literal[False] = False
    policy_adjustments: tuple[str, ...] = ()


class IntakePlan(ContractModel):
    """The immutable logical mission plan that is hashed and later approved."""

    mission_id: str
    mission_title: str
    mission_objective: str
    source: IntakeSource
    repositories: tuple[str, ...]
    parallel_groups: tuple[tuple[str, ...], ...]
    required_human_approvals: tuple[IntakeApprovalRequirement, ...]
    tasks: tuple[IntakePlannedTask, ...]
    policy_version: str = "sdlc-intake-v1"
    project_target: Literal["org:Napse-Digital/project:1"] = "org:Napse-Digital/project:1"


class IntakePreview(ContractModel):
    """Read-only preview; external repository and Project access are not implied."""

    preview_id: str
    created_at: datetime
    plan_hash: str = Field(pattern=r"^[0-9a-f]{64}$")
    plan: IntakePlan
    repository_access_status: IntakeExternalCheckStatus = IntakeExternalCheckStatus.NOT_CHECKED
    project_access_status: IntakeExternalCheckStatus = IntakeExternalCheckStatus.NOT_CHECKED
    commit_requires_approval: Literal[True] = True


class IntakeCommitRequest(ContractModel):
    """Commit envelope bound to the exact preview and a separately stored approval."""

    preview: IntakePreview
    approval_id: str = Field(min_length=8, max_length=128)
    idempotency_key: str = Field(
        min_length=8,
        max_length=128,
        pattern=r"^[A-Za-z0-9._:-]+$",
    )


class IntakeCreatedIssue(ContractModel):
    task_key: str
    repository: str
    issue_number: int = Field(ge=1)
    url: str
    project_item_id: str | None = None


class IntakeCommitResult(ContractModel):
    mission_id: str
    status: IntakeCommitStatus
    issues: tuple[IntakeCreatedIssue, ...]
    project_items_created: int = Field(ge=0)
    warnings: tuple[str, ...] = ()


def create_intake_preview_id() -> str:
    """Create an opaque, non-secret identifier for a preview instance."""

    return f"preview_{uuid4().hex}"
