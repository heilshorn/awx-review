from __future__ import annotations

from rich.console import Console
from rich.panel import Panel

from awx_review.model import Change

console = Console()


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
                f"Host   : {change.host}\n"
                f"Role   : {change.role or '-'}\n"
                f"Module : {change.module}\n"
                f"Task file : {change.task_path or '-'}\n"
                f"Target    : {change.path or '-'}",
                title="Change",
            )
        )

        _render_diff(change.diff)


def _render_diff(diff):

    if not diff:
        return

    #
    # before/after dictionary
    #
    if (
        isinstance(diff, dict)
        and "before" in diff
        and "after" in diff
        and isinstance(diff["before"], dict)
        and isinstance(diff["after"], dict)
    ):

        before = diff["before"]
        after = diff["after"]

        for key in sorted(set(before) | set(after)):

            old = before.get(key)
            new = after.get(key)

            if old == new:
                continue

            console.print(f"[red]- {key}: {old}[/red]")
            console.print(f"[green]+ {key}: {new}[/green]")

        return

    #
    # unified diff (template, copy, ...)
    #
    if isinstance(diff, str):

        for line in diff.splitlines():

            if line.startswith("+"):
                console.print(f"[green]{line}[/green]")

            elif line.startswith("-"):
                console.print(f"[red]{line}[/red]")

            else:
                console.print(line)

        return

    console.print(diff)
