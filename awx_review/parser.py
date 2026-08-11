from __future__ import annotations

from awx_review.model import Change


def parse_job_events(events: list[dict]) -> list[Change]:
    """Convert AWX job events into Change objects."""

    changes: list[Change] = []

    for event in events:

        if event.get("event") != "runner_on_ok":
            continue

        data = event.get("event_data", {})
        res = data.get("res", {})

        if not res.get("changed"):
            continue

        change = Change(
            host=data.get("host", ""),
            play=data.get("play"),
            role=data.get("role"),
            task=data.get("task", ""),
            module=data.get("resolved_action", data.get("task_action", "")),
            path=res.get("path") or res.get("dest"),
            task_path=data.get("task_path"),
            diff=res.get("diff"),
        )

        changes.append(change)

    return changes
