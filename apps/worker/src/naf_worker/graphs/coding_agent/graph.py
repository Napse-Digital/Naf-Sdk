"""Worker-facing wrapper for the NAF Runtime coding-agent graph."""

from __future__ import annotations

from pathlib import Path

from langgraph.graph.state import CompiledStateGraph
from naf_sdk.runtime.coding_agent import create_coding_agent_graph


def create_worker_coding_agent_graph(root: str | Path = ".") -> CompiledStateGraph:
    """Return the local-first coding-agent graph for worker execution."""

    return create_coding_agent_graph(root=root)
