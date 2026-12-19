"""Shared wall-clock and monotonic-clock interface for deterministic runtime tests."""

from __future__ import annotations

import time
from datetime import UTC, datetime
from typing import Protocol


class Clock(Protocol):
    """Injectable time source; wall and monotonic clocks are intentionally separate."""

    def now(self) -> datetime:
        """Return timezone-aware UTC wall time."""

        ...

    def monotonic(self) -> float:
        """Return a monotonic counter suitable for elapsed-duration measurements."""

        ...


class SystemClock:
    """Production clock backed by the standard library."""

    def now(self) -> datetime:
        return datetime.now(UTC)

    def monotonic(self) -> float:
        return time.perf_counter()
