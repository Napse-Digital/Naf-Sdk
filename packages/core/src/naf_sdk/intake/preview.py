"""Pure policy planner for multi-repository task intake."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from uuid import uuid4

from naf_sdk.contracts.intake import (
    DeliveryProfile,
    IntakeApprovalRequirement,
    IntakeChangeKind,
    IntakeEnvironment,
    IntakePlan,
    IntakePlannedTask,
    IntakePreview,
    IntakePreviewRequest,
    IntakeQualityGate,
    IntakeRiskLevel,
    IntakeTaskProposal,
    PullRequestDisposition,
    create_intake_preview_id,
)

_PROFILE_RANK = {
    DeliveryProfile.RAPID: 0,
    DeliveryProfile.STANDARD: 1,
    DeliveryProfile.STRICT: 2,
}

_REVIEWABLE_CHANGE_KINDS = {
    IntakeChangeKind.CODE,
    IntakeChangeKind.CONFIGURATION,
    IntakeChangeKind.INFRASTRUCTURE,
    IntakeChangeKind.DATA,
    IntakeChangeKind.OPERATIONS,
}


def _parallel_groups(request: IntakePreviewRequest) -> tuple[tuple[str, ...], ...]:
    remaining = {task.task_key for task in request.tasks}
    completed: set[str] = set()
    groups: list[tuple[str, ...]] = []

    while remaining:
        ready = sorted(
            task.task_key
            for task in request.tasks
            if task.task_key in remaining and set(task.dependencies).issubset(completed)
        )
        if not ready:
            raise ValueError("task dependencies must form an acyclic directed graph.")
        groups.append(tuple(ready))
        completed.update(ready)
        remaining.difference_update(ready)

    return tuple(groups)


def _effective_profile(
    requested: DeliveryProfile,
    risk: IntakeRiskLevel,
    environment: IntakeEnvironment,
) -> DeliveryProfile:
    if risk == IntakeRiskLevel.CRITICAL or environment == IntakeEnvironment.PRODUCTION:
        minimum = DeliveryProfile.STRICT
    elif risk == IntakeRiskLevel.HIGH:
        minimum = DeliveryProfile.STANDARD
    elif risk == IntakeRiskLevel.MEDIUM:
        minimum = DeliveryProfile.STANDARD
    else:
        minimum = DeliveryProfile.RAPID
    return max((requested, minimum), key=lambda profile: _PROFILE_RANK[profile])


def _plan_task(proposal: IntakeTaskProposal) -> IntakePlannedTask:
    effective_profile = _effective_profile(
        proposal.delivery_profile,
        proposal.risk_level,
        proposal.target_environment,
    )
    effective_pr = proposal.pr_disposition
    adjustments: list[str] = []

    requires_pr = (
        proposal.risk_level in {IntakeRiskLevel.HIGH, IntakeRiskLevel.CRITICAL}
        or proposal.target_environment == IntakeEnvironment.PRODUCTION
        or effective_profile == DeliveryProfile.STRICT
        or (
            effective_profile == DeliveryProfile.STANDARD
            and proposal.change_kind in _REVIEWABLE_CHANGE_KINDS
        )
    )
    if requires_pr and effective_pr in {
        PullRequestDisposition.NONE,
        PullRequestDisposition.DRAFT,
    }:
        effective_pr = PullRequestDisposition.REQUIRED
        adjustments.append("PR disposition elevated to required by risk/profile policy.")

    if effective_profile != proposal.delivery_profile:
        adjustments.append(
            f"Delivery profile elevated from {proposal.delivery_profile.value} "
            f"to {effective_profile.value}."
        )

    gates = [
        IntakeQualityGate.QG0_INTAKE,
        IntakeQualityGate.QG1_PRE_COMMIT,
        IntakeQualityGate.QG1B_COMMIT_MESSAGE,
        IntakeQualityGate.QG2_CI,
    ]
    needs_independent_review = (
        proposal.risk_level != IntakeRiskLevel.LOW
        or effective_profile == DeliveryProfile.STRICT
        or effective_pr != PullRequestDisposition.NONE
    )
    if needs_independent_review:
        gates.append(IntakeQualityGate.QG3_REVIEW)
    if effective_pr != PullRequestDisposition.NONE:
        gates.append(IntakeQualityGate.QG4_MERGE)
    if proposal.target_environment in {
        IntakeEnvironment.STAGING,
        IntakeEnvironment.PRODUCTION,
    }:
        gates.append(IntakeQualityGate.QG5_POST_MERGE)

    approvals: list[IntakeApprovalRequirement] = []
    needs_human_review = (
        proposal.risk_level in {IntakeRiskLevel.HIGH, IntakeRiskLevel.CRITICAL}
        or effective_profile == DeliveryProfile.STRICT
        or proposal.target_environment in {
            IntakeEnvironment.STAGING,
            IntakeEnvironment.PRODUCTION,
        }
    )
    if needs_human_review:
        approvals.append(IntakeApprovalRequirement.HUMAN_REVIEW)
    if effective_pr != PullRequestDisposition.NONE:
        approvals.append(IntakeApprovalRequirement.MERGE)
    if proposal.target_environment == IntakeEnvironment.PRODUCTION:
        approvals.append(IntakeApprovalRequirement.PRODUCTION_DEPLOY)

    auto_merge_eligible = (
        effective_profile == DeliveryProfile.RAPID
        and proposal.risk_level == IntakeRiskLevel.LOW
        and proposal.target_environment != IntakeEnvironment.PRODUCTION
        and effective_pr == PullRequestDisposition.REQUIRED
    )

    return IntakePlannedTask(
        task_key=proposal.task_key,
        repository=proposal.repository,
        title=proposal.title,
        objective=proposal.objective,
        context=proposal.context,
        change_kind=proposal.change_kind,
        acceptance_criteria=proposal.acceptance_criteria,
        dependencies=proposal.dependencies,
        risk_level=proposal.risk_level,
        target_environment=proposal.target_environment,
        requested_delivery_profile=proposal.delivery_profile,
        effective_delivery_profile=effective_profile,
        requested_pr_disposition=proposal.pr_disposition,
        effective_pr_disposition=effective_pr,
        quality_profile_id=proposal.quality_profile_id,
        labels=proposal.labels,
        required_quality_gates=tuple(gates),
        required_human_approvals=tuple(approvals),
        auto_merge_eligible=auto_merge_eligible,
        auto_merge_authorized=False,
        policy_adjustments=tuple(adjustments),
    )


def hash_intake_plan(plan: IntakePlan) -> str:
    """Hash the canonical JSON representation used for approval binding."""

    payload = plan.model_dump(mode="json")
    # mission_id is an execution identity, not part of the proposal semantics.
    # Excluding it makes equivalent requests produce the same approval hash.
    payload.pop("mission_id", None)
    canonical = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def verify_intake_preview(preview: IntakePreview) -> bool:
    """Return true only when the preview payload still matches its signed hash."""

    return hash_intake_plan(preview.plan) == preview.plan_hash


def build_intake_preview(request: IntakePreviewRequest) -> IntakePreview:
    """Build a side-effect-free preview and calculate derived policy gates."""

    repositories = tuple(sorted({task.repository for task in request.tasks}))
    plans = tuple(_plan_task(task) for task in request.tasks)

    mission_approvals: list[IntakeApprovalRequirement] = [
        IntakeApprovalRequirement.CREATE_WORK_ITEMS
    ]
    if len(repositories) > 1:
        mission_approvals.append(
            IntakeApprovalRequirement.CROSS_REPOSITORY_INTEGRATION
        )

    plan = IntakePlan(
        mission_id=f"mission_{uuid4().hex}",
        mission_title=request.mission_title,
        mission_objective=request.mission_objective,
        source=request.source,
        repositories=repositories,
        parallel_groups=_parallel_groups(request),
        required_human_approvals=tuple(mission_approvals),
        tasks=plans,
    )
    return IntakePreview(
        preview_id=create_intake_preview_id(),
        created_at=datetime.now(UTC),
        plan_hash=hash_intake_plan(plan),
        plan=plan,
    )
