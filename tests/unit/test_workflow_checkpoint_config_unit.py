"""Pure workflow checkpoint config contract tests."""

from pydantic import BaseModel

import pytest

from naf_sdk.runtime.checkpoint import _safe_serializer, workflow_checkpoint_config

pytestmark = pytest.mark.unit


def test_checkpoint_config_uses_server_generated_workflow_run_id() -> None:
    assert workflow_checkpoint_config("run-123") == {"configurable": {"thread_id": "run-123"}}


@pytest.mark.parametrize("run_id", ["", "  ", "\n"])
def test_checkpoint_config_rejects_empty_run_identity(run_id: str) -> None:
    with pytest.raises(ValueError, match="workflow_run_id"):
        workflow_checkpoint_config(run_id)


def test_checkpoint_serializer_round_trips_safe_workflow_state() -> None:
    serializer = _safe_serializer()
    payload = {"count": 2, "messages": [{"role": "assistant", "content": "done"}]}

    serialized = serializer.dumps_typed(payload)

    assert serializer.loads_typed(serialized) == payload


@pytest.mark.parametrize(
    "payload",
    [
        {"api_key": "must-not-persist"},
        {"config": {"Authorization": "must-not-persist"}},
        {"messages": [{"tool_token": "must-not-persist"}]},
        {"credentials": [{"private_key": "must-not-persist"}]},
    ],
)
def test_checkpoint_serializer_rejects_sensitive_nested_field_names(
    payload: dict[str, object],
) -> None:
    with pytest.raises(ValueError, match="sensitive field name"):
        _safe_serializer().dumps_typed(payload)


def test_checkpoint_serializer_rejects_sensitive_fields_on_pydantic_models() -> None:
    class SensitiveState(BaseModel):
        api_secret: str

    with pytest.raises(ValueError, match="sensitive field name"):
        _safe_serializer().dumps_typed(SensitiveState(api_secret="must-not-persist"))
