from __future__ import annotations

from typing import Any

from awx_review.model import Change


def _path_from_diff(diff: Any) -> str | None:
    """Extract the affected path from an Ansible diff."""

    if isinstance(diff, dict):
        before = diff.get("before")

        if isinstance(before, dict):
            path = before.get("path")
            if path:
                return path

        path = diff.get("before_header")
        if path:
            return path

    if isinstance(diff, list):
        for item in diff:
            if not isinstance(item, dict):
                continue

            path = item.get("before_header")
            if path:
                return path

            before = item.get("before")

            if isinstance(before, dict):
                path = before.get("path")
                if path:
                    return path

    return None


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

        module_args = (
            res.get("invocation", {})
            .get("module_args", {})
        )

        diff = res.get("diff")

        path = (
            _path_from_diff(diff)
            or module_args.get("dest")
            or res.get("path")
            or res.get("dest")
        )

        change = Change(
            host=data.get("host", ""),
            play=data.get("play"),
            role=data.get("role"),
            task=data.get("task", ""),
            module=data.get(
                "resolved_action",
                data.get("task_action", ""),
            ),
            path=path,
            task_path=data.get("task_path"),
            module_args=module_args,
            diff=diff,
        )

        changes.append(change)

    return changes
