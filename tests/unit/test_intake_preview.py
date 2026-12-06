"""Tests for multi-repository intake planning and risk-derived gates."""

import pytest
from naf_sdk.contracts.intake import (
    DeliveryProfile,
    IntakeApprovalRequirement,
    IntakePreviewRequest,
    IntakeTaskProposal,
    IntakeQualityGate,
    IntakeRiskLevel,
    PullRequestDisposition,
)
from naf_sdk.intake import build_intake_preview, verify_intake_preview
from pydantic import ValidationError

pytestmark = pytest.mark.unit


def proposal(**overrides: object) -> IntakeTaskProposal:
    values: dict[str, object] = {
        "task_key": "api_contracts",
        "repository": "Napse-Digital/Naf-Sdk",
        "title": "Add intake contracts",
        "objective": "Create validated intake preview contracts.",
        "change_kind": "code",
        "acceptance_criteria": [
            "Contract rejects invalid tasks.",
            "Tests cover policy derivation.",
        ],
        "risk_level": "low",
        "delivery_profile": "rapid",
        "pr_disposition": "required",
        "target_environment": "development",
        "quality_profile_id": "python_core",
    }
    values.update(overrides)
    return IntakeTaskProposal.model_validate(values)


def test_preview_groups_independent_tasks_and_preserves_dependencies() -> None:
    request = IntakePreviewRequest(
        mission_title="Implement task intake",
        mission_objective="Create a safe cross-repository intake preview.",
        tasks=(
            proposal(),
            proposal(
                task_key="desktop_registry",
                repository="Napse-Digital/napse-digital-desktop",
                title="Prepare multi-repository registry",
                objective="Add a repository registry to the Desktop.",
                dependencies=("api_contracts",),
                delivery_profile="standard",
                risk_level="medium",
            ),
            proposal(
                task_key="docs",
                repository="Napse-Digital/napse-foundations",
                title="Document intake workflow",
                objective="Document how tasks enter the SDLC.",
                change_kind="documentation",
                pr_disposition="none",
                delivery_profile="rapid",
            ),
        ),
    )

    preview = build_intake_preview(request)

    assert preview.plan.repositories == (
        "Napse-Digital/Naf-Sdk",
        "Napse-Digital/napse-digital-desktop",
        "Napse-Digital/napse-foundations",
    )
    assert preview.plan.parallel_groups == (("api_contracts", "docs"), ("desktop_registry",))
    assert preview.plan.required_human_approvals == (
        IntakeApprovalRequirement.CREATE_WORK_ITEMS,
        IntakeApprovalRequirement.CROSS_REPOSITORY_INTEGRATION,
    )
    planned = {task.task_key: task for task in preview.plan.tasks}
    assert planned["api_contracts"].auto_merge_eligible is True
    assert planned["api_contracts"].auto_merge_authorized is False
    assert planned["desktop_registry"].effective_delivery_profile == DeliveryProfile.STANDARD
    assert IntakeQualityGate.QG3_REVIEW in planned["desktop_registry"].required_quality_gates
    assert verify_intake_preview(preview) is True


def test_high_risk_task_elevates_profile_pr_and_approval() -> None:
    request = IntakePreviewRequest(
        mission_title="Change sensitive integration",
        mission_objective="Modify an integration with high operational risk.",
        tasks=(
            proposal(
                risk_level="high",
                delivery_profile="rapid",
                pr_disposition="none",
                change_kind="infrastructure",
            ),
        ),
    )

    task = build_intake_preview(request).plan.tasks[0]

    assert task.effective_delivery_profile == DeliveryProfile.STANDARD
    assert task.effective_pr_disposition == PullRequestDisposition.REQUIRED
    assert task.auto_merge_eligible is False
    assert IntakeApprovalRequirement.HUMAN_REVIEW in task.required_human_approvals
    assert IntakeApprovalRequirement.MERGE in task.required_human_approvals
    assert any("elevated" in adjustment for adjustment in task.policy_adjustments)


def test_production_task_is_strict_and_requires_post_merge_approval() -> None:
    request = IntakePreviewRequest(
        mission_title="Production migration",
        mission_objective="Apply an additive production migration.",
        tasks=(
            proposal(
                risk_level="low",
                delivery_profile="rapid",
                pr_disposition="draft",
                target_environment="production",
                change_kind="data",
            ),
        ),
    )

    task = build_intake_preview(request).plan.tasks[0]

    assert task.effective_delivery_profile == DeliveryProfile.STRICT
    assert task.effective_pr_disposition == PullRequestDisposition.REQUIRED
    assert IntakeQualityGate.QG5_POST_MERGE in task.required_quality_gates
    assert IntakeApprovalRequirement.HUMAN_REVIEW in task.required_human_approvals
    assert IntakeApprovalRequirement.PRODUCTION_DEPLOY in task.required_human_approvals
    assert task.auto_merge_authorized is False


def test_documentation_only_rapid_task_can_choose_no_pr() -> None:
    request = IntakePreviewRequest(
        mission_title="Update docs",
        mission_objective="Improve an internal runbook.",
        tasks=(
            proposal(
                change_kind="documentation",
                pr_disposition="none",
                delivery_profile="rapid",
            ),
        ),
    )

    task = build_intake_preview(request).plan.tasks[0]

    assert task.effective_pr_disposition == PullRequestDisposition.NONE
    assert IntakeQualityGate.QG3_REVIEW not in task.required_quality_gates
    assert IntakeQualityGate.QG4_MERGE not in task.required_quality_gates


@pytest.mark.parametrize(
    "tasks",
    [
        (proposal(dependencies=("missing_task",)),),
        (
            proposal(task_key="task_a", dependencies=("task_b",)),
            proposal(task_key="task_b", dependencies=("task_a",)),
        ),
        (
            proposal(task_key="task_a"),
            proposal(task_key="task_a"),
        ),
        (proposal(pr_disposition="multi_repo"),),
    ],
)
def test_invalid_dependency_graph_and_multi_repo_disposition_are_rejected(
    tasks: tuple[IntakeTaskProposal, ...],
) -> None:
    with pytest.raises(ValidationError):
        IntakePreviewRequest(
            mission_title="Invalid intake",
            mission_objective="Must fail validation.",
            tasks=tasks,
        )


def test_preview_hash_detects_plan_tampering() -> None:
    preview = build_intake_preview(
        IntakePreviewRequest(
            mission_title="Hash-bound approval",
            mission_objective="A changed objective must invalidate approval.",
            tasks=(proposal(),),
        )
    )
    tampered_plan = preview.plan.model_copy(
        update={"mission_objective": "Tampered after approval."}
    )
    tampered_preview = preview.model_copy(update={"plan": tampered_plan})

    assert verify_intake_preview(preview) is True
    assert verify_intake_preview(tampered_preview) is False


def test_medium_risk_cannot_remain_on_rapid_profile() -> None:
    request = IntakePreviewRequest(
        mission_title="Medium risk",
        mission_objective="A medium-risk code change.",
        tasks=(
            proposal(risk_level=IntakeRiskLevel.MEDIUM, delivery_profile=DeliveryProfile.RAPID),
        ),
    )

    task = build_intake_preview(request).plan.tasks[0]

    assert task.effective_delivery_profile == DeliveryProfile.STANDARD


def test_equivalent_requests_produce_the_same_plan_hash() -> None:
    request = IntakePreviewRequest(
        mission_title="Deterministic preview",
        mission_objective="Equivalent proposals must have the same plan hash.",
        tasks=(proposal(),),
    )

    first = build_intake_preview(request)
    second = build_intake_preview(request)

    assert first.plan.mission_id != second.plan.mission_id
    assert first.plan_hash == second.plan_hash
