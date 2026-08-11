from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from awx_review.summary import Summary


console = Console()


def render_summary(job: dict, summary: Summary) -> None:
    """Render a change summary to the terminal."""

    if not summary.changes and not summary.failure_details:
        console.print("[green]No changes detected.[/green]")
        return
    console.print(
        Panel.fit(
            f"[bold]AWX Job {job['id']}[/bold]\n\n"
            f"Name   : {job['name']}\n"
            f"Status : {job['status']}\n"
            f"Started: {job['started']}",
            title="Job",
        )
    )

    table = Table(title="Change Summary")

    table.add_column("Metric")
    table.add_column("Value", justify="right")

    table.add_row("Changes", str(summary.changes))
    table.add_row("Hosts", str(summary.hosts))
    table.add_row("Failures", str(summary.failures))

    console.print(Panel(table))

    console.print()

    module_table = Table(title="Changes by module")

    module_table.add_column("Module")
    module_table.add_column("Changes", justify="right")

    for module, count in sorted(summary.by_module.items()):
        module_table.add_row(module, str(count))

    console.print(module_table)

    console.print()

    host_table = Table(title="Changes by host")

    host_table.add_column("Host")
    host_table.add_column("Changes", justify="right")

    for host, count in sorted(summary.by_host.items()):
        host_table.add_row(host, str(count))

    console.print(host_table)
    _render_failures(summary.failure_details)

def _render_failures(failures) -> None:
    """Render detailed AWX failures."""

    if not failures:
        return

    console.print()
    console.print("[bold red]Failures[/bold red]")

    table = Table()

    table.add_column("Host")
    table.add_column("Task")
    table.add_column("Module")

    for failure in failures:
        table.add_row(
            failure.host or "-",
            failure.task or "-",
            failure.module or "-",
        )

    console.print(table)

    for failure in failures:
        console.print()

        task_path = failure.task_path or "-"
        task_path = task_path.removeprefix("/runner/project/")

        title = f"{failure.host} / {failure.task}"

        details = (
            f"[bold]Module :[/bold] {failure.module or '-'}\n"
            f"[bold]Task file :[/bold] {task_path}\n"
            f"[bold]Event :[/bold] {failure.event or '-'}\n\n"
            f"{failure.message or 'No error message available.'}"
        )

        console.print(
            Panel(
                details,
                title=title,
                border_style="red",
            )
        )
