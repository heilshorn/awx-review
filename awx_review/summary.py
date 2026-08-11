from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from awx_review.model import Change


@dataclass(slots=True)
class Summary:
    """Aggregated information about a set of changes."""

    changes: int
    hosts: int
    by_module: dict[str, int]
    by_host: dict[str, int]


def summarize(changes: list[Change]) -> Summary:
    """Create a summary from parsed changes."""

    return Summary(
        changes=len(changes),
        hosts=len({change.host for change in changes}),
        by_module=dict(
            Counter(change.module for change in changes)
        ),
        by_host=dict(
            Counter(change.host for change in changes)
        ),
    )
