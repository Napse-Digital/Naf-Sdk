"""Worker-facing wrapper for the NAF Runtime coding-agent graph."""

from __future__ import annotations

from pathlib import Path

from langgraph.graph.state import CompiledStateGraph
from naf_connectors import build_memory_components
from naf_sdk.memory import MemorySettings
from naf_sdk.runtime.coding_agent import create_coding_agent_graph


def create_worker_coding_agent_graph(root: str | Path = ".") -> CompiledStateGraph:
    """Return the coding-agent graph wired to env-configured memory stores.

    Reads NAF_* endpoints; falls back to the deterministic in-memory store/cache/
    graph (seeded from the repo context) when no remote backend is configured.
    """

    settings = MemorySettings.from_env()
    components = build_memory_components(settings, seed_root=root)
    return create_coding_agent_graph(
        root=root,
        memory_store=components.store,
        vector_store=components.vector,
        cache=components.cache,
        graph_memory=components.graph,
        embedder=components.embedder,
    )
