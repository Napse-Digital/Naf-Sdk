"""Chunk documents, code and operational records into MemoryItem candidates."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class MemoryChunk:
    content: str
    source_path: str
    chunk_index: int
    heading_path: tuple[str, ...] = ()
    language: str = "text"
    symbol_name: str | None = None
    symbol_type: str | None = None
    metadata: dict[str, object] | None = None


HEADING_RE = re.compile(r"^(#{1,3})\s+(.+)$")
PY_SYMBOL_RE = re.compile(r"^(class|def)\s+([A-Za-z_][A-Za-z0-9_]*)", re.MULTILINE)
TS_SYMBOL_RE = re.compile(
    r"^(?:export\s+)?(?:class|function|interface|type)\s+([A-Za-z_][A-Za-z0-9_]*)",
    re.MULTILINE,
)


def chunk_markdown(content: str, source_path: str) -> tuple[MemoryChunk, ...]:
    """Split Markdown by H1/H2/H3 while preserving fenced code blocks."""

    chunks: list[MemoryChunk] = []
    heading_stack: list[str] = []
    current_lines: list[str] = []
    current_heading: tuple[str, ...] = ()
    in_code_block = False

    def flush() -> None:
        if current_lines:
            chunks.append(
                MemoryChunk(
                    content="\n".join(current_lines).strip(),
                    source_path=source_path,
                    chunk_index=len(chunks),
                    heading_path=current_heading,
                    language="markdown",
                )
            )
            current_lines.clear()

    for line in content.splitlines():
        if line.startswith("```"):
            in_code_block = not in_code_block
        match = HEADING_RE.match(line) if not in_code_block else None
        if match:
            flush()
            level = len(match.group(1))
            title = match.group(2).strip()
            heading_stack = heading_stack[: level - 1]
            heading_stack.append(title)
            current_heading = tuple(heading_stack)
            current_lines.append(line)
            continue
        current_lines.append(line)
    flush()
    return tuple(chunk for chunk in chunks if chunk.content)


def _language_from_path(source_path: str) -> str:
    suffix = Path(source_path).suffix.lower()
    if suffix == ".py":
        return "python"
    if suffix in {".ts", ".tsx"}:
        return "typescript"
    return "text"


def chunk_code(content: str, source_path: str) -> tuple[MemoryChunk, ...]:
    """Split code by simple top-level symbols, falling back to file chunk."""

    language = _language_from_path(source_path)
    pattern = PY_SYMBOL_RE if language == "python" else TS_SYMBOL_RE
    matches = list(pattern.finditer(content))
    if not matches:
        return (
            MemoryChunk(
                content=content,
                source_path=source_path,
                chunk_index=0,
                language=language,
                metadata={"fallback": "file"},
            ),
        )

    chunks: list[MemoryChunk] = []
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(content)
        symbol_type = match.group(1) if language == "python" else match.group(0).split()[-2]
        symbol_name = match.group(2) if language == "python" else match.group(1)
        chunks.append(
            MemoryChunk(
                content=content[start:end].strip(),
                source_path=source_path,
                chunk_index=index,
                language=language,
                symbol_name=symbol_name,
                symbol_type=symbol_type,
            )
        )
    return tuple(chunks)


def chunk_decision(content: str, source_path: str) -> tuple[MemoryChunk, ...]:
    """Represent one architectural decision as one memory chunk."""

    return (
        MemoryChunk(
            content=content.strip(),
            source_path=source_path,
            chunk_index=0,
            language="markdown",
            metadata={"kind": "decision"},
        ),
    )


def chunk_episode(content: str, source_path: str) -> tuple[MemoryChunk, ...]:
    """Represent one completed mission/session episode as one memory chunk."""

    return (
        MemoryChunk(
            content=content.strip(),
            source_path=source_path,
            chunk_index=0,
            language="json",
            metadata={"kind": "episode"},
        ),
    )
