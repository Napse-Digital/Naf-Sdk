"""Safety tests for automatic cleanup of obsolete Git branches."""

import pytest

from tools.ci.branch_cleanup import plan_branch_deletions

REPOSITORY = "Napse-Digital/Naf-Sdk"


def branch(name: str, sha: str, *, protected: bool = False) -> dict[str, object]:
    return {"name": name, "commit": {"sha": sha}, "protected": protected}


def merged_pr(
    name: str,
    sha: str,
    *,
    base: str = "main",
    repository: str = REPOSITORY,
    merged: bool = True,
) -> dict[str, object]:
    return {
        "state": "closed",
        "merged_at": "2026-12-18T20:00:00Z" if merged else None,
        "base": {"ref": base},
        "head": {"ref": name, "sha": sha, "repo": {"full_name": repository}},
        "number": 42,
    }


def test_delete_branch_when_exact_head_matches_merged_pr():
    result = plan_branch_deletions(
        branches=[branch("feat/done", "abc")],
        pull_requests=[merged_pr("feat/done", "abc")],
        open_pull_requests=[],
        open_issues=[],
        comparisons={},
        default_branch="codex/stale",
        canonical_branch="main",
        repository=REPOSITORY,
    )

    assert result == [
        {"branch": "feat/done", "sha": "abc", "reason": "merged_pr", "pull_request": 42}
    ]


def test_never_delete_branch_that_moved_after_merged_pr():
    result = plan_branch_deletions(
        branches=[branch("feat/done", "newer-commit")],
        pull_requests=[merged_pr("feat/done", "abc")],
        open_pull_requests=[],
        open_issues=[],
        comparisons={"feat/done": {"ahead_by": 0}},
        default_branch="codex/stale",
        canonical_branch="main",
        repository=REPOSITORY,
    )

    assert result == [
        {
            "branch": "feat/done",
            "sha": "newer-commit",
            "reason": "fully_contained",
            "pull_request": None,
        }
    ]


def test_never_delete_branch_referenced_by_an_open_pull_request():
    result = plan_branch_deletions(
        branches=[branch("feat/active", "abc")],
        pull_requests=[merged_pr("feat/active", "abc")],
        open_pull_requests=[{"head": {"ref": "feat/active"}, "body": "working on it"}],
        open_issues=[],
        comparisons={"feat/active": {"ahead_by": 0}},
        default_branch="codex/stale",
        canonical_branch="main",
        repository=REPOSITORY,
    )

    assert result == []


def test_never_delete_branch_named_in_an_open_issue():
    result = plan_branch_deletions(
        branches=[branch("feat/runtime-boundary", "abc")],
        pull_requests=[merged_pr("feat/runtime-boundary", "abc")],
        open_pull_requests=[],
        open_issues=[
            {
                "title": "Runtime migration",
                "body": "Continue work in `feat/runtime-boundary`.",
            }
        ],
        comparisons={},
        default_branch="codex/stale",
        canonical_branch="main",
        repository=REPOSITORY,
    )

    assert result == []


@pytest.mark.parametrize("name", ["main", "codex/stale"])
def test_never_delete_canonical_or_configured_default_branch(name):
    result = plan_branch_deletions(
        branches=[branch(name, "abc")],
        pull_requests=[merged_pr(name, "abc")],
        open_pull_requests=[],
        open_issues=[],
        comparisons={name: {"ahead_by": 0}},
        default_branch="codex/stale",
        canonical_branch="main",
        repository=REPOSITORY,
    )

    assert result == []


def test_never_delete_protected_branch():
    result = plan_branch_deletions(
        branches=[branch("release/stable", "abc", protected=True)],
        pull_requests=[merged_pr("release/stable", "abc")],
        open_pull_requests=[],
        open_issues=[],
        comparisons={},
        default_branch="codex/stale",
        canonical_branch="main",
        repository=REPOSITORY,
    )

    assert result == []


def test_delete_unreferenced_branch_only_when_compare_has_zero_ahead_commits():
    result = plan_branch_deletions(
        branches=[branch("claude/old-work", "old-sha")],
        pull_requests=[],
        open_pull_requests=[],
        open_issues=[],
        comparisons={"claude/old-work": {"ahead_by": 0}},
        default_branch="codex/stale",
        canonical_branch="main",
        repository=REPOSITORY,
    )

    assert result == [
        {
            "branch": "claude/old-work",
            "sha": "old-sha",
            "reason": "fully_contained",
            "pull_request": None,
        }
    ]


@pytest.mark.parametrize(
    "comparison",
    [{"ahead_by": 1}, None],
)
def test_keep_branch_with_unique_or_unverified_commits(comparison):
    comparisons = {"feature/unique": comparison} if comparison is not None else {}
    result = plan_branch_deletions(
        branches=[branch("feature/unique", "unique-sha")],
        pull_requests=[],
        open_pull_requests=[],
        open_issues=[],
        comparisons=comparisons,
        default_branch="codex/stale",
        canonical_branch="main",
        repository=REPOSITORY,
    )

    assert result == []


def test_ignore_merged_pull_requests_from_forks_or_noncanonical_base():
    fork_pr = merged_pr("feature/fork", "fork-sha", repository="someone/Naf-Sdk")
    old_base_pr = merged_pr("feature/old-base", "old-sha", base="codex/stale")

    result = plan_branch_deletions(
        branches=[
            branch("feature/fork", "fork-sha"),
            branch("feature/old-base", "old-sha"),
        ],
        pull_requests=[fork_pr, old_base_pr],
        open_pull_requests=[],
        open_issues=[],
        comparisons={},
        default_branch="codex/stale",
        canonical_branch="main",
        repository=REPOSITORY,
    )

    assert result == []


def test_preserve_branch_used_as_base_by_an_open_pull_request():
    result = plan_branch_deletions(
        branches=[branch("feat/base", "abc")],
        pull_requests=[merged_pr("feat/base", "abc")],
        open_pull_requests=[
            {
                "head": {"ref": "feat/stacked"},
                "base": {"ref": "feat/base"},
                "title": "Stacked work",
                "body": "",
            }
        ],
        open_issues=[],
        comparisons={},
        default_branch="codex/stale",
        canonical_branch="main",
        repository=REPOSITORY,
    )
    assert result == []
