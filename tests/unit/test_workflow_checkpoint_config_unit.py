"""Pure workflow checkpoint config contract tests."""

import pytest

from naf_sdk.runtime.checkpoint import workflow_checkpoint_config

pytestmark = pytest.mark.unit


def test_checkpoint_config_uses_server_generated_workflow_run_id() -> None:
    assert workflow_checkpoint_config("run-123") == {
        "configurable": {"thread_id": "run-123"}
    }


@pytest.mark.parametrize("run_id", ["", "  ", "\n"])
def test_checkpoint_config_rejects_empty_run_identity(run_id: str) -> None:
    with pytest.raises(ValueError, match="workflow_run_id"):
        workflow_checkpoint_config(run_id)
