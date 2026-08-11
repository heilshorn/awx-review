from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from awx_review.model import Change, Failure


@dataclass(slots=True)
class Summary:
    """Aggregated information about changes and failures."""

    changes: int
    hosts: int
    failures: int
    by_module: dict[str, int]
    by_host: dict[str, int]
    failure_details: list[Failure]

def summarize(
    changes: list[Change],
    failures: list[Failure],
) -> Summary:
    """Create a summary from parsed changes and failures."""

    change_hosts = {change.host for change in changes}
    failure_hosts = {failure.host for failure in failures}

    return Summary(
        changes=len(changes),
        hosts=len(change_hosts | failure_hosts),
        failures=len(failures),
        by_module=dict(
            Counter(change.module for change in changes)
        ),
        by_host=dict(
            Counter(change.host for change in changes)
        ),
        failure_details=failures,
    )
