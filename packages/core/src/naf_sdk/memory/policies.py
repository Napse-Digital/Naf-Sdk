"""Trust, prompt-injection and freshness policies for NAF Memory."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from naf_sdk.contracts import MemoryItem, MemoryItemKind, MemoryStatus, TrustLevel

INJECTION_PATTERNS = (
    "ignore previous instructions",
    "ignore todas as instruções",
    "reveal secrets",
    "delete files",
    "override policy",
    "bypass",
    "desative",
)


class PromptInjectionDetector:
    """Simple MVP detector for untrusted external memory."""

    def detect(self, content: str) -> bool:
        lowered = content.casefold()
        return any(pattern in lowered for pattern in INJECTION_PATTERNS)

    def apply(self, item: MemoryItem) -> MemoryItem:
        if item.trust_level != TrustLevel.UNTRUSTED_EXTERNAL:
            return item
        if not self.detect(item.content):
            return item
        return item.model_copy(
            update={
                "status": MemoryStatus.QUARANTINED,
                "allowed_for_codegen": False,
                "allowed_for_decision": False,
            }
        )


@dataclass(frozen=True)
class FreshnessPolicy:
    """Review windows by MemoryItem kind, in days."""

    review_days_by_kind: dict[str, int]

    def review_days_for(self, item: MemoryItem) -> int:
        return self.review_days_by_kind.get(item.kind.value, 30)

    def is_stale(self, item: MemoryItem, now: datetime | None = None) -> bool:
        now = now or datetime.now(UTC)
        checked_at = item.last_verified_at or item.updated_at or item.created_at
        return (now - checked_at).days > self.review_days_for(item)


DEFAULT_FRESHNESS_POLICY = FreshnessPolicy(
    {
        MemoryItemKind.DECISION.value: 30,
        "architecture": 45,
        MemoryItemKind.EXTERNAL.value: 14,
        MemoryItemKind.CODE.value: 7,
        MemoryItemKind.EPISODE.value: 30,
        MemoryItemKind.SKILL.value: 30,
        MemoryItemKind.EVAL.value: 30,
    }
)
