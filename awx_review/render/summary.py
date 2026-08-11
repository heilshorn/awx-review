from __future__ import annotations

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from awx_review.summary import Summary


console = Console()


def render_summary(job: dict, summary: Summary) -> None:
    """Render a change summary to the terminal."""

    if summary.changes == 0:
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
