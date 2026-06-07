"""Governed context pack construction for coding-agent missions."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from naf_sdk.coding_agent import TargetAgent
from naf_sdk.contracts import MemoryItem, MemoryStatus, TrustLevel


@dataclass(frozen=True)
class ContextPack:
    mission_id: str
    task_id: str
    objective: str
    allowed_scope: tuple[str, ...]
    active_decisions: tuple[MemoryItem, ...]
    trusted_context: tuple[MemoryItem, ...]
    external_references: tuple[MemoryItem, ...]
    stale_context_warnings: tuple[str, ...]
    forbidden_actions: tuple[str, ...]
    relevant_files: tuple[str, ...]
    related_tests: tuple[str, ...]
    retrieved_chunks: tuple[MemoryItem, ...]
    target_agent: TargetAgent
    confidence: float

    def to_dict(self) -> dict[str, object]:
        data = asdict(self)
        data["target_agent"] = self.target_agent.value
        data["active_decisions"] = [item.model_dump(mode="json") for item in self.active_decisions]
        data["trusted_context"] = [item.model_dump(mode="json") for item in self.trusted_context]
        data["external_references"] = [
            item.model_dump(mode="json") for item in self.external_references
        ]
        data["retrieved_chunks"] = [item.model_dump(mode="json") for item in self.retrieved_chunks]
        return data


def build_context_pack(
    mission_id: str,
    task_id: str,
    objective: str,
    target_agent: TargetAgent,
    allowed_scope: tuple[str, ...],
    retrieved_chunks: tuple[MemoryItem, ...],
    relevant_files: tuple[str, ...],
    related_tests: tuple[str, ...],
    forbidden_actions: tuple[str, ...] = (),
    confidence: float = 0.8,
) -> ContextPack:
    """Classify retrieved memory before handing context to a worker."""

    usable_chunks = tuple(
        item for item in retrieved_chunks if item.status != MemoryStatus.QUARANTINED
    )
    stale_ids = tuple(
        item.id
        for item in usable_chunks
        if item.status in {MemoryStatus.STALE, MemoryStatus.DEPRECATED}
    )
    active_chunks = tuple(item for item in usable_chunks if item.status == MemoryStatus.ACTIVE)
    trusted_context = tuple(
        item
        for item in active_chunks
        if item.trust_level
        in {
            TrustLevel.TRUSTED_INTERNAL,
            TrustLevel.SEMI_TRUSTED_INTERNAL,
            TrustLevel.VALIDATED_DECISION,
        }
    )
    active_decisions = tuple(
        item for item in trusted_context if item.trust_level == TrustLevel.VALIDATED_DECISION
    )
    external_references = tuple(
        item for item in active_chunks if item.trust_level == TrustLevel.UNTRUSTED_EXTERNAL
    )
    return ContextPack(
        mission_id=mission_id,
        task_id=task_id,
        objective=objective,
        allowed_scope=allowed_scope,
        active_decisions=active_decisions,
        trusted_context=trusted_context,
        external_references=external_references,
        stale_context_warnings=stale_ids,
        forbidden_actions=forbidden_actions,
        relevant_files=relevant_files,
        related_tests=related_tests,
        retrieved_chunks=usable_chunks,
        target_agent=target_agent,
        confidence=confidence,
    )
