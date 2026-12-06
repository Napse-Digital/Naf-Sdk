"""API tests for side-effect-free intake and fail-closed commit handling."""

from http import HTTPStatus

import pytest
from fastapi.testclient import TestClient

from naf_api.app import create_app

pytestmark = pytest.mark.unit


_SHA256_HEX_LENGTH = 64

PREVIEW_BODY = {
    "mission_title": "Implement intake preview",
    "mission_objective": "Validate tasks before creating GitHub work items.",
    "source": "chat",
    "tasks": [
        {
            "task_key": "naf_contracts",
            "repository": "Napse-Digital/Naf-Sdk",
            "title": "Add intake contracts",
            "objective": "Define an immutable intake preview.",
            "change_kind": "code",
            "acceptance_criteria": ["Schema is strict.", "Hash binds approval to the exact plan."],
            "risk_level": "medium",
            "delivery_profile": "standard",
            "pr_disposition": "required",
            "target_environment": "development",
            "quality_profile_id": "python_core",
        }
    ],
}


def test_intake_preview_returns_hash_and_no_external_access_claims() -> None:
    client = TestClient(create_app())

    response = client.post("/v1/intake/preview", json=PREVIEW_BODY)

    assert response.status_code == HTTPStatus.OK
    body = response.json()
    assert len(body["plan_hash"]) == _SHA256_HEX_LENGTH
    assert body["repository_access_status"] == "not_checked"
    assert body["project_access_status"] == "not_checked"
    assert body["commit_requires_approval"] is True
    assert body["plan"]["tasks"][0]["effective_pr_disposition"] == "required"


def test_intake_commit_fails_closed_without_commit_adapter() -> None:
    client = TestClient(create_app())
    preview = client.post("/v1/intake/preview", json=PREVIEW_BODY).json()

    response = client.post(
        "/v1/intake/commit",
        json={
            "preview": preview,
            "approval_id": "approval_123456",
            "idempotency_key": "intake-commit-123456",
        },
    )

    assert response.status_code == HTTPStatus.SERVICE_UNAVAILABLE
    assert response.json()["detail"] == "intake_commit_adapter_unavailable"


def test_intake_commit_rejects_tampered_preview_before_adapter_lookup() -> None:
    client = TestClient(create_app())
    preview = client.post("/v1/intake/preview", json=PREVIEW_BODY).json()
    preview["plan"]["mission_objective"] = "Altered after approval."

    response = client.post(
        "/v1/intake/commit",
        json={
            "preview": preview,
            "approval_id": "approval_123456",
            "idempotency_key": "intake-commit-123456",
        },
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert response.json()["detail"] == "intake_preview_hash_mismatch"


class RecordingCommitter:
    def __init__(self) -> None:
        self.called = False

    async def commit(self, command, *, principal_id: str):
        self.called = True
        raise PermissionError("not used by this test")


def test_intake_commit_requires_authenticated_principal_when_adapter_exists() -> None:
    committer = RecordingCommitter()
    client = TestClient(create_app(intake_commit_port=committer))
    preview = client.post("/v1/intake/preview", json=PREVIEW_BODY).json()

    response = client.post(
        "/v1/intake/commit",
        json={
            "preview": preview,
            "approval_id": "approval_123456",
            "idempotency_key": "intake-commit-123456",
        },
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert committer.called is False
