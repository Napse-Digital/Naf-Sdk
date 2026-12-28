"""Conservative GitHub branch cleanup planner and Actions entrypoint."""

from __future__ import annotations

import json
import os
import re
import sys
from collections.abc import Mapping, Sequence
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

JsonObject = Mapping[str, object]
API_ROOT = "https://api.github.com"
PAGE_SIZE = 100


def _object(value: object) -> JsonObject:
    return value if isinstance(value, Mapping) else {}


def _string(value: object) -> str | None:
    return value if isinstance(value, str) else None


def _mentions_branch(branch: str, *values: object) -> bool:
    pattern = re.compile(rf"(?<![A-Za-z0-9_]){re.escape(branch)}(?![A-Za-z0-9_])")
    return any(isinstance(value, str) and pattern.search(value) for value in values)


def _is_referenced(
    branch: str,
    open_pull_requests: Sequence[JsonObject],
    open_issues: Sequence[JsonObject],
) -> bool:
    """Preserve refs used by active PR heads, bases, or issue context."""
    for pull_request in open_pull_requests:
        head = _object(pull_request.get("head"))
        base = _object(pull_request.get("base"))
        if (
            head.get("ref") == branch
            or base.get("ref") == branch
            or _mentions_branch(branch, pull_request.get("title"), pull_request.get("body"))
        ):
            return True

    for issue in open_issues:
        if _mentions_branch(branch, issue.get("title"), issue.get("body")):
            return True

    return False


def plan_branch_deletions(
    *,
    branches: Sequence[JsonObject],
    pull_requests: Sequence[JsonObject],
    open_pull_requests: Sequence[JsonObject],
    open_issues: Sequence[JsonObject],
    comparisons: Mapping[str, JsonObject],
    default_branch: str,
    canonical_branch: str,
    repository: str,
) -> list[dict[str, object]]:
    """Return deletion candidates; this pure planner never performs GitHub writes."""

    merged_heads: dict[tuple[str, str], int | None] = {}
    for pull_request in pull_requests:
        head = _object(pull_request.get("head"))
        base = _object(pull_request.get("base"))
        head_repo = _object(head.get("repo"))
        branch_name = _string(head.get("ref"))
        head_sha = _string(head.get("sha"))
        if (
            pull_request.get("state") == "closed"
            and bool(pull_request.get("merged_at"))
            and base.get("ref") == canonical_branch
            and head_repo.get("full_name") == repository
            and branch_name
            and head_sha
        ):
            number = pull_request.get("number")
            merged_heads[(branch_name, head_sha)] = number if isinstance(number, int) else None

    candidates: list[dict[str, object]] = []
    seen: set[tuple[str, str]] = set()

    for branch in branches:
        name = _string(branch.get("name"))
        head = _object(branch.get("commit"))
        sha = _string(head.get("sha"))
        if not name or not sha or (name, sha) in seen:
            continue
        if name in {canonical_branch, default_branch} or branch.get("protected") is True:
            continue
        if _is_referenced(name, open_pull_requests, open_issues):
            continue

        merged_pr_number = merged_heads.get((name, sha))
        if (name, sha) in merged_heads:
            reason = "merged_pr"
        else:
            comparison = _object(comparisons.get(name))
            if comparison.get("ahead_by") != 0:
                continue
            reason = "fully_contained"

        candidates.append(
            {
                "branch": name,
                "sha": sha,
                "reason": reason,
                "pull_request": merged_pr_number,
            }
        )
        seen.add((name, sha))

    return sorted(candidates, key=lambda candidate: str(candidate["branch"]))


def _api_request(token: str, endpoint: str, *, method: str = "GET") -> object:
    request = Request(
        f"{API_ROOT}/{endpoint.lstrip('/')}",
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "naf-safe-branch-cleanup",
        },
    )
    with urlopen(request, timeout=30) as response:
        payload = response.read()
        return json.loads(payload) if payload else None


def _paginate(token: str, endpoint: str) -> list[JsonObject]:
    results: list[JsonObject] = []
    page = 1
    while True:
        separator = "&" if "?" in endpoint else "?"
        payload = _api_request(token, f"{endpoint}{separator}per_page={PAGE_SIZE}&page={page}")
        if not isinstance(payload, list):
            raise RuntimeError(f"GitHub API returned a non-list for {endpoint}.")
        results.extend(item for item in payload if isinstance(item, Mapping))
        if len(payload) < PAGE_SIZE:
            return results
        page += 1


def _dry_run_from_event() -> bool:
    if os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch":
        return False
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not event_path:
        return True
    try:
        with open(event_path, encoding="utf-8") as handle:
            event = json.load(handle)
    except (OSError, json.JSONDecodeError):
        return True
    inputs = _object(_object(event).get("inputs"))
    return str(inputs.get("dry_run", "true")).lower() not in {"false", "0", "no"}


def _append_summary(lines: Sequence[str]) -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not path:
        return
    with open(path, "a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def _load_repository_snapshot(
    token: str,
    repository: str,
    canonical_branch: str,
) -> tuple[
    str,
    list[JsonObject],
    list[JsonObject],
    list[JsonObject],
    list[JsonObject],
    dict[str, JsonObject],
]:
    metadata = _object(_api_request(token, f"repos/{repository}"))
    default_branch = _string(metadata.get("default_branch")) or ""
    branches = _paginate(token, f"repos/{repository}/branches")
    pull_requests = _paginate(token, f"repos/{repository}/pulls?state=all")
    open_pull_requests = _paginate(token, f"repos/{repository}/pulls?state=open")
    open_issues = [
        issue
        for issue in _paginate(token, f"repos/{repository}/issues?state=open")
        if "pull_request" not in issue
    ]

    comparisons: dict[str, JsonObject] = {}
    for branch in branches:
        name = _string(branch.get("name"))
        if (
            not name
            or name in {canonical_branch, default_branch}
            or branch.get("protected") is True
            or _is_referenced(name, open_pull_requests, open_issues)
        ):
            continue

        encoded_base = quote(canonical_branch, safe="")
        encoded_head = quote(name, safe="")
        try:
            comparison = _object(
                _api_request(
                    token,
                    f"repos/{repository}/compare/{encoded_base}...{encoded_head}",
                )
            )
        except HTTPError as error:
            print(f"branch-cleanup: compare unavailable for {name}: HTTP {error.code}")
            continue

        ahead_by = comparison.get("ahead_by")
        if isinstance(ahead_by, int):
            comparisons[name] = {"ahead_by": ahead_by}

    return (
        default_branch,
        branches,
        pull_requests,
        open_pull_requests,
        open_issues,
        comparisons,
    )


def _apply_deletion_plan(
    token: str,
    repository: str,
    candidates: Sequence[Mapping[str, object]],
    *,
    dry_run: bool,
) -> tuple[list[str], list[str], list[str]]:
    deleted: list[str] = []
    skipped: list[str] = []
    failures: list[str] = []

    for candidate in candidates:
        name = str(candidate["branch"])
        expected_sha = str(candidate["sha"])
        current = _object(
            _api_request(
                token,
                f"repos/{repository}/branches/{quote(name, safe='')}",
            )
        )
        current_sha = _string(_object(current.get("commit")).get("sha"))
        if current_sha != expected_sha:
            skipped.append(f"{name}: ref moved after planning")
            continue

        if dry_run:
            skipped.append(f"{name}: dry-run ({candidate['reason']})")
            continue

        try:
            _api_request(
                token,
                f"repos/{repository}/git/refs/heads/{quote(name, safe='/')}",
                method="DELETE",
            )
            deleted.append(f"{name} ({candidate['reason']})")
        except HTTPError as error:
            failures.append(f"{name}: delete failed with HTTP {error.code}")

    return deleted, skipped, failures


def _summary_lines(
    repository: str,
    default_branch: str,
    dry_run: bool,
    candidates: Sequence[Mapping[str, object]],
    deleted: Sequence[str],
    skipped: Sequence[str],
    failures: Sequence[str],
) -> list[str]:
    return [
        "# Repository branch cleanup",
        f"- Repository: {repository}",
        "- Canonical branch: main",
        f"- GitHub default branch (protected): {default_branch}",
        f"- Mode: {'DRY RUN' if dry_run else 'DELETE'}",
        f"- Candidates: {len(candidates)}",
        f"- Deleted: {len(deleted)}",
        f"- Skipped: {len(skipped)}",
        f"- Failed: {len(failures)}",
        "",
        "## Deleted",
        *(f"- {item}" for item in deleted),
        "",
        "## Skipped",
        *(f"- {item}" for item in skipped),
        "",
        "## Failures",
        *(f"- {item}" for item in failures),
    ]


def main() -> int:
    """Plan, revalidate and delete only proven obsolete branch refs."""
    token = os.environ.get("GITHUB_TOKEN")
    repository = os.environ.get("GITHUB_REPOSITORY")
    if not token or not repository or "/" not in repository:
        print(
            "branch-cleanup: GITHUB_TOKEN and GITHUB_REPOSITORY are required.",
            file=sys.stderr,
        )
        return 2

    try:
        dry_run = _dry_run_from_event()
        snapshot = _load_repository_snapshot(token, repository, "main")
        (
            default_branch,
            branches,
            pull_requests,
            open_pull_requests,
            open_issues,
            comparisons,
        ) = snapshot
        candidates = plan_branch_deletions(
            branches=branches,
            pull_requests=pull_requests,
            open_pull_requests=open_pull_requests,
            open_issues=open_issues,
            comparisons=comparisons,
            default_branch=default_branch,
            canonical_branch="main",
            repository=repository,
        )
        deleted, skipped, failures = _apply_deletion_plan(
            token,
            repository,
            candidates,
            dry_run=dry_run,
        )
        summary = _summary_lines(
            repository,
            default_branch,
            dry_run,
            candidates,
            deleted,
            skipped,
            failures,
        )
        print("\n".join(summary))
        _append_summary(summary)
        return 1 if failures else 0
    except (HTTPError, OSError, RuntimeError, ValueError) as error:
        print(f"branch-cleanup: failed closed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
