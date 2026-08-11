from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.pretty import Pretty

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
                f"Host      : {change.host}\n"
                f"Role      : {change.role or '-'}\n"
                f"Module    : {change.module}\n"
                f"Task file : {change.task_path or '-'}\n"
                f"Target    : {change.path or '-'}",
                title=f"[{change.host}]",
            )
        )

        _render_diff(change.diff)


def _render_diff(diff) -> None:
    """Render an Ansible diff/result."""

    if not diff:
        return

    if isinstance(diff, dict) and "prepared" in diff:
        _render_text(diff["prepared"])
        return

    if (
        isinstance(diff, dict)
        and "before" in diff
        and "after" in diff
    ):
        _render_before_after(diff)
        return

    if isinstance(diff, str):
        _render_text(diff)
        return

    if isinstance(diff, dict):
        console.print(Pretty(diff))
        return

    console.print(Pretty(diff))

def _render_before_after(diff: dict) -> None:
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

    console.print("[red]-[/red]", before)
    console.print("[green]+[/green]", after)


def _render_text(text: str) -> None:
    for line in text.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            console.print(f"[green]{line}[/green]")
        elif line.startswith("-") and not line.startswith("---"):
            console.print(f"[red]{line}[/red]")
        else:
            console.print(line)
