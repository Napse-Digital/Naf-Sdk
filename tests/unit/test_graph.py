import pytest
from naf_sdk.runtime.graph import create_echo_graph

pytestmark = pytest.mark.unit


def test_echo_graph_returns_response():
    graph = create_echo_graph()
    result = graph.invoke({"message": "hello", "response": ""})
    assert result["response"] == "echo: hello"


def test_echo_graph_preserves_message():
    graph = create_echo_graph()
    result = graph.invoke({"message": "test input", "response": ""})
    assert result["message"] == "test input"
