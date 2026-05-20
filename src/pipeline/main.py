import typer

from .db import close_pool
from .db.migrations import MigrationRunner
from .server import run

app = typer.Typer()


@app.callback()
def callback(ctx: typer.Context) -> None:
    ctx.call_on_close(close_pool)


@app.command()
def migrate() -> None:
    runner = MigrationRunner()
    runner.run()


@app.command()
def run_server() -> None:
    run(host="localhost", port=8000)


if __name__ == "__main__":
    app()
