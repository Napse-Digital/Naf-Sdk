"""Safe local adapter from NAF build tooling to the Chavess Engineering CLI.

Chavess remains an independent, pinned toolkit. This adapter invokes only
explicitly supported CLI commands, runs from the local submodule and never
uses a shell to interpolate user input.
"""

from __future__ import annotations

import subprocess
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path


_ALLOWED_COMMANDS: frozenset[tuple[str, ...]] = frozenset(
    {
        ("init",),
        ("audit",),
        ("mission", "create"),
        ("mission", "list"),
        ("plan",),
        ("task", "create"),
        ("task", "list"),
        ("run",),
        ("gates",),
        ("evaluate",),
        ("memory", "sync"),
    }
)
_BLOCKED_OPTIONS = frozenset(
    {
        "--ai",
        "--api-key",
        "--command",
        "--cwd",
        "--db",
        "--force",
        "--host",
        "--http",
        "--mode",
        "--port",
    }
)


@dataclass(frozen=True, slots=True)
class ChavessResult:
    """Result of a local Chavess CLI invocation."""

    command: tuple[str, ...]
    return_code: int
    stdout: str
    stderr: str

    @property
    def succeeded(self) -> bool:
        return self.return_code == 0


class ChavessAdapterError(RuntimeError):
    """Raised when the Chavess CLI cannot be safely invoked."""


class ChavessAdapter:
    """Invoke the pinned Chavess CLI for one local project workspace."""

    def __init__(
        self,
        workspace_root: str | Path,
        *,
        harness_root: str | Path | None = None,
        executable: Sequence[str] = ("pnpm",),
        timeout_seconds: int = 300,
    ) -> None:
        self.workspace_root = Path(workspace_root).expanduser().resolve()
        self.harness_root = (
            Path(harness_root).expanduser().resolve()
            if harness_root is not None
            else (self.workspace_root / "tooling" / "chavess").resolve()
        )
        self.executable = tuple(executable)
        self.timeout_seconds = timeout_seconds

        if not self.workspace_root.is_dir():
            raise ChavessAdapterError(
                f"Workspace does not exist or is not a directory: {self.workspace_root}"
            )
        if not self.executable or any(not item.strip() for item in self.executable):
            raise ChavessAdapterError("A non-empty Chavess executable is required.")
        if timeout_seconds < 1 or timeout_seconds > 3600:
            raise ChavessAdapterError("timeout_seconds must be between 1 and 3600.")

    def is_available(self) -> bool:
        """Return whether the Chavess submodule has been initialized locally."""

        return (
            (self.harness_root / "package.json").is_file()
            and (self.harness_root / "cli" / "src" / "index.ts").is_file()
        )

    def invoke(
        self,
        arguments: Sequence[str],
        *,
        timeout_seconds: int | None = None,
    ) -> ChavessResult:
        """Run an allowlisted Chavess command against the configured workspace."""

        argv = tuple(str(argument) for argument in arguments)
        self._validate_arguments(argv)

        if not self.is_available():
            raise ChavessAdapterError(
                "Chavess is not initialized. Run "
                "'git submodule update --init --recursive' and install its pnpm "
                "dependencies."
            )

        timeout = (
            timeout_seconds if timeout_seconds is not None else self.timeout_seconds
        )
        if timeout < 1 or timeout > 3600:
            raise ChavessAdapterError("timeout_seconds must be between 1 and 3600.")

        command = (
            *self.executable,
            "chavess",
            *argv,
            "--cwd",
            str(self.workspace_root),
        )
        completed = subprocess.run(
            command,
            cwd=self.harness_root,
            capture_output=True,
            check=False,
            text=True,
            timeout=timeout,
            shell=False,
        )
        return ChavessResult(
            command=command,
            return_code=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
        )

    def initialize(
        self,
        *,
        name: str = "Napse Platform",
        description: str = "",
    ) -> ChavessResult:
        args = ["init", "--name", name]
        if description:
            args.extend(["--description", description])
        return self.invoke(args)

    def audit(self) -> ChavessResult:
        return self.invoke(["audit", "--json"])

    def create_mission(self, title: str, objective: str) -> ChavessResult:
        return self.invoke(["mission", "create", title, "--objective", objective])

    def plan(self, mission_identifier: str | None = None) -> ChavessResult:
        args = ["plan"]
        if mission_identifier:
            args.extend(["--mission", mission_identifier])
        return self.invoke(args)

    def list_tasks(self) -> ChavessResult:
        return self.invoke(["task", "list"])

    def run_gates(self, task_identifier: str | None = None) -> ChavessResult:
        args = ["gates"]
        if task_identifier:
            args.append(task_identifier)
        return self.invoke(args)

    def evaluate(self, task_identifier: str) -> ChavessResult:
        return self.invoke(["evaluate", task_identifier])

    @staticmethod
    def _validate_arguments(arguments: tuple[str, ...]) -> None:
        if not arguments:
            raise ChavessAdapterError("A Chavess command is required.")
        if any("\x00" in item or "\n" in item or "\r" in item for item in arguments):
            raise ChavessAdapterError(
                "Command arguments cannot contain control characters."
            )
        if any(
            item in _BLOCKED_OPTIONS
            or item.split("=", 1)[0] in _BLOCKED_OPTIONS
            for item in arguments
        ):
            raise ChavessAdapterError(
                "The requested option is reserved or requires a separate approval path."
            )

        command = (
            arguments[:2]
            if arguments[0] in {"mission", "task", "memory"}
            else arguments[:1]
        )
        if command not in _ALLOWED_COMMANDS:
            raise ChavessAdapterError(
                f"Chavess command is not allowlisted: {' '.join(command)}"
            )
