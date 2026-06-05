import naf_api
import naf_mcp
import pytest
from naf_sdk import contracts
from naf_sdk.contracts import (
    AgentSpec,
    EvalManifest,
    Event,
    MemoryItem,
    ToolConnector,
    WorkflowDefinition,
    WorkflowRun,
)

pytestmark = pytest.mark.contract


def test_public_contracts_have_stable_schema_titles_for_surfaces():
    schemas = {
        model.__name__: model.model_json_schema()["title"]
        for model in (
            AgentSpec,
            WorkflowDefinition,
            WorkflowRun,
            ToolConnector,
            MemoryItem,
            Event,
            EvalManifest,
        )
    }

    assert schemas == {
        "AgentSpec": "AgentSpec",
        "WorkflowDefinition": "WorkflowDefinition",
        "WorkflowRun": "WorkflowRun",
        "ToolConnector": "ToolConnector",
        "MemoryItem": "MemoryItem",
        "Event": "Event",
        "EvalManifest": "EvalManifest",
    }


def test_surface_packages_import_without_defining_parallel_contracts():
    assert naf_api.__version__ == "0.0.0"
    assert naf_mcp.__version__ == "0.0.0"
    assert contracts.AgentSpec is AgentSpec
