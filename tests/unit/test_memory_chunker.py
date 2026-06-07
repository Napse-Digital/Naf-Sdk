"""Behavior tests for memory chunking."""

import pytest
from naf_sdk.memory.chunker import chunk_code, chunk_markdown

pytestmark = pytest.mark.unit


def test_markdown_chunking_preserves_heading_path_and_code_blocks():
    chunks = chunk_markdown(
        "# Title\n\nIntro\n\n## Runtime\n\n```python\nprint('ok')\n```\n\nDetails",
        source_path="docs/runtime.md",
    )

    assert [chunk.heading_path for chunk in chunks] == [("Title",), ("Title", "Runtime")]
    assert "```python" in chunks[1].content


def test_code_chunking_extracts_symbols_when_possible():
    chunks = chunk_code(
        "import os\n\nclass Runner:\n    pass\n\ndef execute():\n    return True\n",
        source_path="packages/core/src/runner.py",
    )

    assert [chunk.symbol_name for chunk in chunks] == ["Runner", "execute"]
    assert chunks[0].symbol_type == "class"
    assert chunks[1].language == "python"
