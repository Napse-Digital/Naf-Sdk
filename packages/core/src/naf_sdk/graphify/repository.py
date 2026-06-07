"""Graphify a repository into modules, files and likely impact areas."""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass, field
from pathlib import Path

IGNORED_DIRS = {
    ".git",
    ".venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".next",
    ".turbo",
}
MIN_MODULE_PATH_PARTS = 2


@dataclass(frozen=True)
class GraphFile:
    path: str
    module: str
    kind: str
    language: str
    source_hash: str


@dataclass(frozen=True)
class RepoGraph:
    root: str
    modules: dict[str, tuple[str, ...]] = field(default_factory=dict)
    files: dict[str, GraphFile] = field(default_factory=dict)
    tests: tuple[str, ...] = ()
    docs: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, object]:
        return {
            "root": self.root,
            "modules": {key: list(value) for key, value in self.modules.items()},
            "files": {key: asdict(value) for key, value in self.files.items()},
            "tests": list(self.tests),
            "docs": list(self.docs),
        }


@dataclass(frozen=True)
class ImpactedModules:
    modules: tuple[str, ...]
    relevant_files: tuple[str, ...]
    related_tests: tuple[str, ...]
    related_docs: tuple[str, ...]


def _module_for(path: str) -> str:
    parts = path.split("/")
    if len(parts) >= MIN_MODULE_PATH_PARTS and parts[0] in {"packages", "apps"}:
        return f"{parts[0]}/{parts[1]}"
    if parts[0] in {"tests", "docs", ".napse", "infra", "agents"}:
        return parts[0]
    return "root"


def _language_for(path: str) -> str:
    suffix = Path(path).suffix.lower()
    return {
        ".py": "python",
        ".ts": "typescript",
        ".tsx": "typescript",
        ".js": "javascript",
        ".jsx": "javascript",
        ".md": "markdown",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".json": "json",
        ".toml": "toml",
    }.get(suffix, "text")


def _kind_for(path: str) -> str:
    if path.startswith("tests/"):
        return "test"
    if path.startswith("docs/"):
        return "doc"
    if path.startswith(".napse/"):
        return "operational"
    if Path(path).suffix.lower() in {".py", ".ts", ".tsx", ".js", ".jsx"}:
        return "code"
    return "asset"


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def _iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in IGNORED_DIRS for part in path.relative_to(root).parts):
            continue
        files.append(path)
    return sorted(files)


def graphify_repository(root: str | Path) -> RepoGraph:
    """Create a deterministic repository graph from local files."""

    root_path = Path(root).resolve()
    graph_files: dict[str, GraphFile] = {}
    modules: dict[str, list[str]] = {}
    tests: list[str] = []
    docs: list[str] = []

    for file_path in _iter_files(root_path):
        relative = file_path.relative_to(root_path).as_posix()
        module = _module_for(relative)
        graph_file = GraphFile(
            path=relative,
            module=module,
            kind=_kind_for(relative),
            language=_language_for(relative),
            source_hash=_hash_file(file_path),
        )
        graph_files[relative] = graph_file
        modules.setdefault(module, []).append(relative)
        if graph_file.kind == "test":
            tests.append(relative)
        if graph_file.kind == "doc":
            docs.append(relative)

    return RepoGraph(
        root=str(root_path),
        modules={key: tuple(value) for key, value in sorted(modules.items())},
        files=graph_files,
        tests=tuple(tests),
        docs=tuple(docs),
    )


def impacted_modules_for_task(task_text: str, graph: RepoGraph) -> ImpactedModules:  # noqa: PLR0912
    """Infer modules likely impacted by a task using paths and domain keywords."""

    lowered = task_text.casefold()
    scored: dict[str, int] = {}
    for module, files in graph.modules.items():
        score = 0
        if module.casefold() in lowered:
            score += 5
        for token in module.replace("/", " ").split():
            if token.casefold() in lowered:
                score += 2
        for file_path in files:
            name = Path(file_path).stem.casefold()
            if name and name in lowered:
                score += 1
        if score:
            scored[module] = score

    if "api" in lowered or "endpoint" in lowered or "backend" in lowered:
        scored["apps/api"] = scored.get("apps/api", 0) + 5
    if "frontend" in lowered or "page" in lowered or "ui" in lowered:
        scored["apps/web"] = scored.get("apps/web", 0) + 5
    if "memory" in lowered or "memória" in lowered or "qdrant" in lowered:
        scored["packages/core"] = scored.get("packages/core", 0) + 4
        scored["packages/connectors"] = scored.get("packages/connectors", 0) + 3
    if "cli" in lowered or "command" in lowered:
        scored["packages/cli"] = scored.get("packages/cli", 0) + 4
    if "worker" in lowered or "langgraph" in lowered:
        scored["apps/worker"] = scored.get("apps/worker", 0) + 4

    selected = tuple(
        module
        for module, _ in sorted(scored.items(), key=lambda item: (-item[1], item[0]))
        if module in graph.modules
    )
    if not selected and "packages/core" in graph.modules:
        selected = ("packages/core",)

    relevant_files = tuple(file for module in selected for file in graph.modules.get(module, ()))
    related_tests = tuple(
        test for test in graph.tests if any(Path(file).stem in test for file in relevant_files)
    )
    related_docs = tuple(
        doc for doc in graph.docs if any(module.split("/")[-1] in doc for module in selected)
    )
    return ImpactedModules(
        modules=selected,
        relevant_files=relevant_files,
        related_tests=related_tests,
        related_docs=related_docs,
    )
