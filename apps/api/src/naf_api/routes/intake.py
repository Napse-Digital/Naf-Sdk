"""Task intake API: side-effect-free preview and approval-bound commit port."""

from __future__ import annotations

from typing import Protocol

from fastapi import APIRouter, HTTPException, Request
from naf_sdk.contracts.intake import (
    IntakeCommitRequest,
    IntakeCommitResult,
    IntakePreview,
    IntakePreviewRequest,
)
from naf_sdk.intake import build_intake_preview, verify_intake_preview

router = APIRouter(prefix="/v1/intake", tags=["intake"])


class IntakeApprovalRejectedError(Exception):
    """Raised when the injected commit adapter cannot verify the stored approval."""


class IntakeIdempotencyConflictError(Exception):
    """Raised when an idempotency key is reused with a different plan."""


class IntakeCommitPort(Protocol):
    """Trusted adapter that verifies grants and writes Issues plus Project items."""

    async def commit(
        self,
        command: IntakeCommitRequest,
        *,
        principal_id: str,
    ) -> IntakeCommitResult:
        """Verify exact-plan approval, repo access and Project #1 write authority."""
        ...


@router.post("/preview", response_model=IntakePreview, operation_id="preview_task_intake")
async def preview_task_intake(payload: IntakePreviewRequest) -> IntakePreview:
    """Validate a proposed mission without writing GitHub Issues or Project items."""

    return build_intake_preview(payload)


@router.post("/commit", response_model=IntakeCommitResult, operation_id="commit_task_intake")
async def commit_task_intake(
    payload: IntakeCommitRequest,
    request: Request,
) -> IntakeCommitResult:
    """Commit a preview only through an authenticated, grant-aware adapter."""

    if not verify_intake_preview(payload.preview):
        raise HTTPException(status_code=422, detail="intake_preview_hash_mismatch")

    committer: IntakeCommitPort | None = getattr(
        request.app.state,
        "intake_commit_port",
        None,
    )
    if committer is None:
        raise HTTPException(
            status_code=503,
            detail="intake_commit_adapter_unavailable",
        )

    principal_id = getattr(request.state, "principal_id", None)
    if not isinstance(principal_id, str) or not principal_id.strip():
        raise HTTPException(status_code=401, detail="authenticated_principal_required")

    try:
        return await committer.commit(payload, principal_id=principal_id)
    except IntakeApprovalRejectedError as exc:
        raise HTTPException(status_code=403, detail="intake_approval_rejected") from exc
    except IntakeIdempotencyConflictError as exc:
        raise HTTPException(status_code=409, detail="intake_idempotency_conflict") from exc
