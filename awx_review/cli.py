import typer

from awx_review.api import AwxClient
from awx_review.parser import parse_job_events
from awx_review.render.terminal import render
from requests import HTTPError
app = typer.Typer()


@app.command()
def job(job_id: int):
    """Show basic information about an AWX job."""

    client = AwxClient()

    job = client.job(job_id)

    typer.echo(f"Job {job['id']}")
    typer.echo(f"Name   : {job['name']}")
    typer.echo(f"Status : {job['status']}")
    typer.echo(f"Started: {job['started']}")

@app.command()
def events(job_id: int):
    client = AwxClient()

    events = client.job_events(job_id)

    typer.echo(f"{len(events)} events loaded")

@app.command()
def changes(job_id: int):
    client = AwxClient()

    try:
        events = client.job_events(job_id)
    except HTTPError as exc:
        if exc.response.status_code == 404:
            typer.secho(
                f"Job {job_id} has no job events "
                "(probably not an Ansible job).",
                fg=typer.colors.RED,
            )
            raise typer.Exit(1)

        raise

    changes = parse_job_events(events)

    render(changes)


def main():
    app()


if __name__ == "__main__":
    main()
