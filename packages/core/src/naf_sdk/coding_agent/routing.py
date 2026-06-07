"""Scope classification for the Napse Core coding coordinator."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class TargetAgent(StrEnum):
    CODEX = "codex"
    CLAUDE = "claude"
    SHARED = "shared"


@dataclass(frozen=True)
class ScopeDecision:
    """Result of classifying a development mission."""

    primary_scope: str
    target_agent: TargetAgent
    allowed_scope: tuple[str, ...]
    forbidden_scope: tuple[str, ...]
    confidence: float
    reasons: tuple[str, ...]


CODEX_ALLOWED = (
    "apps/api/**",
    "apps/mcp/**",
    "apps/worker/**",
    "packages/core/**",
    "packages/cli/**",
    "packages/connectors/**",
    "packages/shared/**",
    "tests/**",
    "docs/architecture/**",
    "docs/adr/**",
    ".napse/**",
)
CODEX_FORBIDDEN = ("apps/web/**",)

CLAUDE_ALLOWED = (
    "apps/web/**",
    "packages/shared/**",
    "docs/prompts/**",
    "docs/design/**",
    ".napse/missions/handoffs/**",
)
CLAUDE_FORBIDDEN = (
    "apps/api/**",
    "apps/mcp/**",
    "apps/worker/**",
    "packages/core/**",
    "packages/cli/**",
    "packages/connectors/**",
)


SCOPE_KEYWORDS = {
    "frontend": ("frontend", "ui", "ux", "page", "página", "apps/web", "studio", "design"),
    "backend": ("backend", "fastapi", "api", "endpoint", "route", "apps/api"),
    "mcp": ("mcp", "tool", "connector", "apps/mcp"),
    "cli": ("cli", "command", "comando", "packages/cli", "naf "),
    "worker": ("worker", "langgraph", "graph", "runtime", "apps/worker"),
    "memory": ("memory", "memória", "qdrant", "postgres", "redis", "neo4j"),
    "evals": ("eval", "pytest", "test", "baseline", "gate"),
    "infra": ("docker", "compose", "migration", "infra", "ci", "github actions"),
    "shared": ("packages/shared", "contract", "contrato", "shared"),
    "docs": ("docs/", "documentation", "documentação", "adr", "runbook"),
}


def _score(text: str, keywords: tuple[str, ...]) -> int:
    lowered = text.casefold()
    return sum(1 for keyword in keywords if keyword.casefold() in lowered)


def classify_scope(objective: str) -> ScopeDecision:
    """Classify a mission objective into a worker ownership decision."""

    scores = {scope: _score(objective, keywords) for scope, keywords in SCOPE_KEYWORDS.items()}
    best_scope = max(scores, key=lambda scope: (scores[scope], scope))
    if scores[best_scope] == 0:
        best_scope = "backend"

    if best_scope == "frontend":
        return ScopeDecision(
            primary_scope=best_scope,
            target_agent=TargetAgent.CLAUDE,
            allowed_scope=CLAUDE_ALLOWED,
            forbidden_scope=CLAUDE_FORBIDDEN,
            confidence=0.8,
            reasons=("frontend keywords matched",),
        )

    if best_scope == "shared":
        return ScopeDecision(
            primary_scope=best_scope,
            target_agent=TargetAgent.SHARED,
            allowed_scope=tuple(dict.fromkeys((*CODEX_ALLOWED, *CLAUDE_ALLOWED))),
            forbidden_scope=(),
            confidence=0.7,
            reasons=("shared contract keywords matched",),
        )

    codex_scope = "backend" if best_scope in {"mcp", "cli", "worker", "infra"} else best_scope
    return ScopeDecision(
        primary_scope=codex_scope,
        target_agent=TargetAgent.CODEX,
        allowed_scope=CODEX_ALLOWED,
        forbidden_scope=CODEX_FORBIDDEN,
        confidence=0.8,
        reasons=(f"{best_scope} keywords matched",),
    )


def route_worker(decision: ScopeDecision) -> TargetAgent:
    """Return the selected worker for a scope decision."""

    return decision.target_agent
