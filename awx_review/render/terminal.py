from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.pretty import Pretty
from rich.text import Text
from awx_review.model import Change


console = Console()


def _display_task_path(task_path: str | None) -> str:
    """Return a user-friendly task file path."""

    if not task_path:
        return "-"

    prefix = "/runner/project/"

    if task_path.startswith(prefix):
        return task_path[len(prefix):]

    return task_path

def render(changes: list[Change]) -> None:
    """Render changes to the terminal."""

    if not changes:
        console.print("[green]No changes detected.[/green]")
        return

    for change in changes:
        console.print()

        console.print(
            Panel.fit(
                f"[bold]{change.task}[/bold]\n\n"
                f"Host      : {change.host}\n"
                f"Role      : {change.role or '-'}\n"
                f"Module    : {change.module}\n"
                f"Task file : {_display_task_path(change.task_path)}\n"
                f"Target    : {change.path or '-'}",
                title=f"[{change.host}]",
            )
        )

        _render_diff(change.diff)


def _render_diff(diff) -> None:
    """Render an Ansible diff/result."""

    if not diff:
        return

    # Ansible prepared output, for example package installation.
    if isinstance(diff, dict) and "prepared" in diff:
        _render_text(diff["prepared"])
        return

    # Structured before/after diff, for example file module.
    if (
        isinstance(diff, dict)
        and "before" in diff
        and "after" in diff
    ):
        _render_before_after(diff)
        return

    # List-based diff, for example copy module.
    if isinstance(diff, list):
        _render_list_diff(diff)
        return

    # Plain text diff.
    if isinstance(diff, str):
        _render_text(diff)
        return

    # Unknown structured output.
    if isinstance(diff, dict):
        console.print(Pretty(diff))
        return

    console.print(Pretty(diff))


def _render_before_after(diff: dict) -> None:
    """Render a structured before/after diff."""

    before = diff.get("before")
    after = diff.get("after")

    if isinstance(before, dict) and isinstance(after, dict):
        for key in sorted(set(before) | set(after)):
            old = before.get(key)
            new = after.get(key)

            if old == new:
                continue

            console.print(f"[red]- {key}: {old}[/red]")
            console.print(f"[green]+ {key}: {new}[/green]")

        return

    console.print(f"[red]- {before}[/red]")
    console.print(f"[green]+ {after}[/green]")


def _render_list_diff(diff: list) -> None:
    """Render a list-based Ansible diff."""

    for item in diff:
        if not isinstance(item, dict):
            console.print(Pretty(item))
            continue

        before = item.get("before")
        after = item.get("after")

        if before is not None or after is not None:
            if before is not None:
                for line in str(before).splitlines():
                    console.print(Text(f"- {line}", style="red"))

            if after is not None:
                for line in str(after).splitlines():
                    console.print(Text(f"+ {line}", style="green"))

            continue

        console.print(Pretty(item))

def _render_text(text: str) -> None:
    """Render plain text, highlighting diff-style lines."""

    for line in text.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            console.print(f"[green]{line}[/green]")
        elif line.startswith("-") and not line.startswith("---"):
            console.print(f"[red]{line}[/red]")
        else:
            console.print(line)
