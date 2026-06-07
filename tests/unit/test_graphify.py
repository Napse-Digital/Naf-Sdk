"""Behavior tests for Graphify repo mapping."""

from pathlib import Path

import pytest
from naf_sdk.graphify import graphify_repository, impacted_modules_for_task

pytestmark = pytest.mark.unit


def test_graphify_repository_maps_modules_files_tests_and_docs(tmp_path: Path):
    (tmp_path / "packages/core/src/naf_sdk/runtime").mkdir(parents=True)
    (tmp_path / "tests/unit").mkdir(parents=True)
    (tmp_path / "docs/architecture").mkdir(parents=True)
    (tmp_path / "packages/core/src/naf_sdk/runtime/graph.py").write_text("def run():\n    pass\n")
    (tmp_path / "tests/unit/test_graph.py").write_text("def test_run():\n    assert True\n")
    (tmp_path / "docs/architecture/runtime.md").write_text("# Runtime\n")

    graph = graphify_repository(tmp_path)

    assert "packages/core" in graph.modules
    assert "packages/core/src/naf_sdk/runtime/graph.py" in graph.files
    assert "tests/unit/test_graph.py" in graph.tests
    assert graph.files["packages/core/src/naf_sdk/runtime/graph.py"].module == "packages/core"


def test_impacted_modules_for_task_uses_paths_and_keywords(tmp_path: Path):
    (tmp_path / "apps/api/src/naf_api").mkdir(parents=True)
    (tmp_path / "apps/web/src/app").mkdir(parents=True)
    (tmp_path / "apps/api/src/naf_api/main.py").write_text("app = object()\n")
    (tmp_path / "apps/web/src/app/page.tsx").write_text("export default function Page() {}\n")
    graph = graphify_repository(tmp_path)

    impacted = impacted_modules_for_task("Add API contract for dashboard", graph)

    assert "apps/api" in impacted.modules
    assert "apps/api/src/naf_api/main.py" in impacted.relevant_files
