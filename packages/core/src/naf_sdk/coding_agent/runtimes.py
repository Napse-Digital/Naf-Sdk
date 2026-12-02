"""Safe local adapters for Codex CLI and Claude Code."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

_MIN_TIMEOUT_SECONDS = 1
_MAX_TIMEOUT_SECONDS = 3600
_MAX_PROMPT_CHARS = 200_000
_ALLOWED_CREDENTIAL_ENV = frozenset(
    {
        "ANTHROPIC_API_KEY",
        "ANTHROPIC_AUTH_TOKEN",
        "OPENAI_API_KEY",
        "OPENROUTER_API_KEY",
    }
)
_BASE_ENV = frozenset(
    {
        "APPDATA",
        "CLAUDE_CONFIG_DIR",
        "CODEX_HOME",
        "COMSPEC",
        "HOME",
        "LANG",
        "LC_ALL",
        "LOCALAPPDATA",
        "PATH",
        "PATHEXT",
        "SYSTEMROOT",
        "SystemRoot",
        "TEMP",
        "TERM",
        "TMP",
        "TMPDIR",
        "USERPROFILE",
        "XDG_CONFIG_HOME",
        "XDG_DATA_HOME",
    }
)
_MISSION_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
_BRANCH_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,119}$")


class CodingRuntime(StrEnum):
    """Supported local coding-agent CLIs."""

    CODEX = "codex"
    CLAUDE_CODE = "claude_code"


class WorkspacePermission(StrEnum):
    """Filesystem permission granted to the coding agent."""

    READ_ONLY = "read_only"
    WORKSPACE_WRITE = "workspace_write"


@dataclass(frozen=True, slots=True)
class CodingRuntimeRequest:
    """Validated request to start a local coding-agent process."""

    runtime: CodingRuntime
    repository_root: Path
    workspace_path: Path
    prompt: str
    permission: WorkspacePermission = WorkspacePermission.READ_ONLY
    approved_write: bool = False
    write_approval_id: str | None = None
    allow_external_egress: bool = False
    external_egress_approval_id: str | None = None
    local_model_provider: str = "ollama"
    local_model_base_url: str | None = None
    credential_env: tuple[str, ...] = ()
    timeout_seconds: int = 1800


@dataclass(frozen=True, slots=True)
class CodingRuntimeResult:
    """Auditable outcome from a local coding-agent process."""

    runtime: str
    status: str
    executable: str
    command: tuple[str, ...]
    workspace_path: str
    permission: str
    external_egress: bool
    approval_id: str | None
    return_code: int | None
    stdout: str
    stderr: str
    events: tuple[dict[str, Any], ...]
    duration_seconds: float
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable execution record without unbounded logs."""

        return {
            "runtime": self.runtime,
            "status": self.status,
            "executable": self.executable,
            "command": list(self.command),
            "workspace_path": self.workspace_path,
            "permission": self.permission,
            "external_egress": self.external_egress,
            "approval_id": self.approval_id,
            "return_code": self.return_code,
            "stdout": self.stdout[-20_000:],
            "stderr": self.stderr[-10_000:],
            "events": list(self.events[-200:]),
            "duration_seconds": round(self.duration_seconds, 3),
            "error": self.error,
        }


@dataclass(frozen=True, slots=True)
class CodingWorktree:
    """Result of preparing an isolated local Git worktree."""

    path: Path
    branch: str
    created: bool


class CodingRuntimePolicyError(ValueError):
    """Raised when a runtime request violates local execution policy."""


def prepare_coding_worktree(
    repository_root: str | Path,
    mission_id: str,
    *,
    branch: str | None = None,
) -> CodingWorktree:
    """Create one isolated worktree below .napse/worktrees for a coding mission."""

    repository = Path(repository_root).expanduser().resolve()
    if not repository.is_dir():
        raise CodingRuntimePolicyError("Repository directory does not exist.")
    if not _MISSION_ID_PATTERN.fullmatch(mission_id):
        raise CodingRuntimePolicyError("Mission identifier contains unsupported characters.")

    branch_name = branch or f"agent/{mission_id}"
    if (
        not _BRANCH_PATTERN.fullmatch(branch_name)
        or ".." in branch_name
        or branch_name.endswith("/")
    ):
        raise CodingRuntimePolicyError("Branch name is invalid for a managed coding worktree.")

    worktrees_root = repository / ".napse" / "worktrees"
    worktree_path = (worktrees_root / mission_id).resolve()
    if not worktree_path.is_relative_to(worktrees_root.resolve()):
        raise CodingRuntimePolicyError("Worktree path escapes the managed worktrees directory.")
    if worktree_path.exists():
        raise CodingRuntimePolicyError("A worktree path already exists for this mission.")

    worktrees_root.mkdir(parents=True, exist_ok=True)
    try:
        completed = subprocess.run(
            [
                "git",
                "-C",
                str(repository),
                "worktree",
                "add",
                "-b",
                branch_name,
                str(worktree_path),
                "HEAD",
            ],
            capture_output=True,
            check=False,
            text=True,
            timeout=120,
            shell=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise CodingRuntimePolicyError(
            f"Git could not prepare the isolated worktree: {error}"
        ) from error
    if completed.returncode != 0:
        raise CodingRuntimePolicyError(
            f"Git could not create the isolated worktree: {completed.stderr[-2000:]}"
        )
    return CodingWorktree(path=worktree_path, branch=branch_name, created=True)


def _is_loopback_url(value: str) -> bool:
    parsed = urlsplit(value)
    try:
        _ = parsed.port
    except ValueError:
        return False
    return parsed.scheme == "http" and parsed.hostname in {
        "localhost",
        "127.0.0.1",
        "::1",
    }


def _validate_workspace_permission(
    request: CodingRuntimeRequest,
    repository_root: Path,
    workspace_path: Path,
) -> None:
    if request.permission != WorkspacePermission.WORKSPACE_WRITE:
        return

    worktrees_root = (repository_root / ".napse" / "worktrees").resolve()
    if not workspace_path.is_relative_to(worktrees_root) or workspace_path == worktrees_root:
        raise CodingRuntimePolicyError(
            "Writable coding missions must use an isolated "
            ".napse/worktrees/<mission> directory."
        )
    if not request.approved_write or not request.write_approval_id:
        raise CodingRuntimePolicyError(
            "Writable coding execution requires an explicit approval identifier."
        )


def _validate_model_configuration(request: CodingRuntimeRequest) -> None:
    if request.allow_external_egress:
        if not request.external_egress_approval_id:
            raise CodingRuntimePolicyError(
                "External model/API egress requires a recorded approval identifier."
            )
        return

    if request.runtime == CodingRuntime.CODEX:
        if request.local_model_provider not in {"ollama", "lmstudio"}:
            raise CodingRuntimePolicyError(
                "Local-only Codex execution supports Ollama or LM Studio."
            )
    elif not request.local_model_base_url or not _is_loopback_url(request.local_model_base_url):
        raise CodingRuntimePolicyError(
            "Claude Code local-only execution requires a loopback model endpoint."
        )


def _validate_credentials(request: CodingRuntimeRequest) -> None:
    invalid_env = set(request.credential_env) - _ALLOWED_CREDENTIAL_ENV
    if invalid_env:
        raise CodingRuntimePolicyError(
            f"Credential environment variables are not allowlisted: {sorted(invalid_env)}"
        )
    if request.credential_env and not request.allow_external_egress:
        raise CodingRuntimePolicyError(
            "External provider credentials cannot be passed in local-only mode."
        )


def _validate_request(request: CodingRuntimeRequest) -> tuple[Path, Path]:
    repository_root = request.repository_root.expanduser().resolve()
    workspace_path = request.workspace_path.expanduser().resolve()

    if not repository_root.is_dir() or not workspace_path.is_dir():
        raise CodingRuntimePolicyError("Repository and workspace directories must exist.")
    if not workspace_path.is_relative_to(repository_root):
        raise CodingRuntimePolicyError("Workspace must remain inside the selected repository.")
    if not request.prompt.strip() or len(request.prompt) > _MAX_PROMPT_CHARS:
        raise CodingRuntimePolicyError("Prompt must contain between 1 and 200000 characters.")
    if not _MIN_TIMEOUT_SECONDS <= request.timeout_seconds <= _MAX_TIMEOUT_SECONDS:
        raise CodingRuntimePolicyError("Runtime timeout must be between 1 and 3600 seconds.")

    _validate_workspace_permission(request, repository_root, workspace_path)
    _validate_model_configuration(request)
    _validate_credentials(request)

    return repository_root, workspace_path


def build_runtime_command(
    request: CodingRuntimeRequest,
    executable: str,
    workspace_path: Path,
) -> tuple[str, ...]:
    """Build a CLI argv vector without invoking a shell."""

    if request.runtime == CodingRuntime.CODEX:
        sandbox = (
            "workspace-write"
            if request.permission == WorkspacePermission.WORKSPACE_WRITE
            else "read-only"
        )
        command = [
            executable,
            "exec",
            "--json",
            "--cd",
            str(workspace_path),
            "--sandbox",
            sandbox,
        ]
        if not request.allow_external_egress:
            command.extend(["--oss", "--local-provider", request.local_model_provider])
        command.append("-")
        return tuple(command)

    permission_mode = (
        "acceptEdits" if request.permission == WorkspacePermission.WORKSPACE_WRITE else "plan"
    )
    return (
        executable,
        "-p",
        "--output-format",
        "json",
        "--permission-mode",
        permission_mode,
        request.prompt,
    )


def _child_environment(request: CodingRuntimeRequest) -> dict[str, str]:
    environment = {key: value for key, value in os.environ.items() if key in _BASE_ENV}
    for key in request.credential_env:
        value = os.environ.get(key)
        if value:
            environment[key] = value
    if request.runtime == CodingRuntime.CLAUDE_CODE and request.local_model_base_url:
        environment["ANTHROPIC_BASE_URL"] = request.local_model_base_url.rstrip("/")
    return environment


def _parse_events(runtime: CodingRuntime, stdout: str) -> tuple[dict[str, Any], ...]:
    events: list[dict[str, Any]] = []
    if runtime == CodingRuntime.CODEX:
        for line in stdout.splitlines():
            try:
                payload = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(payload, dict):
                continue
            event = {
                key: payload.get(key)
                for key in ("type", "thread_id", "turn_id", "status")
                if key in payload
            }
            item = payload.get("item")
            if isinstance(item, dict):
                event["item"] = {
                    key: item.get(key) for key in ("type", "id", "status") if key in item
                }
            events.append(event)
    elif stdout.strip():
        try:
            payload = json.loads(stdout)
        except json.JSONDecodeError:
            payload = None
        if isinstance(payload, dict):
            events.append(
                {
                    key: payload.get(key)
                    for key in ("type", "subtype", "session_id", "duration_ms", "is_error")
                    if key in payload
                }
            )
    return tuple(events)


def run_coding_runtime(request: CodingRuntimeRequest) -> CodingRuntimeResult:
    """Run Codex or Claude Code locally under the declared policy."""

    _, workspace_path = _validate_request(request)
    executable_name = "codex" if request.runtime == CodingRuntime.CODEX else "claude"
    executable = shutil.which(executable_name)

    if executable is None:
        return CodingRuntimeResult(
            runtime=request.runtime.value,
            status="unavailable",
            executable=executable_name,
            command=(),
            workspace_path=str(workspace_path),
            permission=request.permission.value,
            external_egress=request.allow_external_egress,
            approval_id=request.external_egress_approval_id or request.write_approval_id,
            return_code=None,
            stdout="",
            stderr="",
            events=(),
            duration_seconds=0.0,
            error=f"{executable_name} CLI was not found on PATH.",
        )

    command = build_runtime_command(request, executable, workspace_path)
    started = time.monotonic()
    try:
        completed = subprocess.run(
            command,
            cwd=workspace_path,
            env=_child_environment(request),
            input=request.prompt if request.runtime == CodingRuntime.CODEX else None,
            capture_output=True,
            check=False,
            text=True,
            timeout=request.timeout_seconds,
            shell=False,
        )
        duration = time.monotonic() - started
        return CodingRuntimeResult(
            runtime=request.runtime.value,
            status="succeeded" if completed.returncode == 0 else "failed",
            executable=executable,
            command=command,
            workspace_path=str(workspace_path),
            permission=request.permission.value,
            external_egress=request.allow_external_egress,
            approval_id=request.external_egress_approval_id or request.write_approval_id,
            return_code=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            events=_parse_events(request.runtime, completed.stdout),
            duration_seconds=duration,
            error=None
            if completed.returncode == 0
            else "Coding runtime exited with a non-zero status.",
        )
    except subprocess.TimeoutExpired as error:
        duration = time.monotonic() - started
        stdout = error.stdout or ""
        stderr = error.stderr or ""
        return CodingRuntimeResult(
            runtime=request.runtime.value,
            status="timed_out",
            executable=executable,
            command=command,
            workspace_path=str(workspace_path),
            permission=request.permission.value,
            external_egress=request.allow_external_egress,
            approval_id=request.external_egress_approval_id or request.write_approval_id,
            return_code=None,
            stdout=stdout.decode(errors="replace") if isinstance(stdout, bytes) else stdout,
            stderr=stderr.decode(errors="replace") if isinstance(stderr, bytes) else stderr,
            events=(),
            duration_seconds=duration,
            error=f"Runtime exceeded {request.timeout_seconds} seconds.",
        )


__all__ = [
    "CodingRuntime",
    "CodingRuntimePolicyError",
    "CodingRuntimeRequest",
    "CodingRuntimeResult",
    "CodingWorktree",
    "WorkspacePermission",
    "build_runtime_command",
    "prepare_coding_worktree",
    "run_coding_runtime",
]
