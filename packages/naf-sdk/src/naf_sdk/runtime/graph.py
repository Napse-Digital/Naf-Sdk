"""Minimal LangGraph echo graph — proves the runtime works."""

from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, StateGraph
from langgraph.graph.state import CompiledStateGraph


class EchoState(TypedDict):
    message: str
    response: str


def _echo(state: EchoState) -> dict[str, str]:
    return {"response": f"echo: {state['message']}"}


def create_echo_graph() -> CompiledStateGraph:
    """Build and compile a trivial echo graph.

    Used in F0 to verify LangGraph is operational.
    Real agent graphs replace this in F2.
    """
    builder = StateGraph(EchoState)
    builder.add_node("echo", _echo)
    builder.set_entry_point("echo")
    builder.add_edge("echo", END)
    return builder.compile()
