"""
CareerOS Init Command

Initializes a new CareerOS workspace.
"""

from __future__ import annotations

from pathlib import Path

import typer

from career.services.filesystem import FilesystemService
from career.services.terminal import TerminalService

terminal = TerminalService()


def init(
    path: Path = typer.Argument(
        Path.cwd(),
        help="Directory where the workspace should be created.",
    ),
) -> None:
    """
    Initialize a CareerOS workspace.
    """

    filesystem = FilesystemService()

    try:
        workspace = filesystem.initialize_workspace(path)

        terminal.success("CareerOS workspace initialized successfully.")
        terminal.info(f"Workspace: {workspace}")

    except FileExistsError:

        terminal.warning(
            "A CareerOS workspace already exists here."
        )

        raise typer.Exit(0)

    except Exception as exc:

        terminal.error(str(exc))

        raise typer.Exit(1)


def register(app: typer.Typer) -> None:
    """
    Register the init command.
    """

    app.command(
        name="init",
        help="Initialize a new CareerOS workspace.",
    )(init)