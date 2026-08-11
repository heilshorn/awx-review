from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class Change:
    """Represents a single change reported by AWX."""

    host: str
    task: str
    module: str

    role: str | None = None
    play: str | None = None

    path: str | None = None
    task_path: str | None = None

    module_args: dict[str, Any] | None = None
    diff: Any = None
