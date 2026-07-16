"""
CareerOS Version Command

Displays the current CareerOS version.
"""

from __future__ import annotations

import typer

from career.constants import APP_NAME, APP_VERSION
from career.services.terminal import TerminalService

terminal = TerminalService()


def version() -> None:
    """
    Display the current CareerOS version.
    """

    terminal.print(f"{APP_NAME} v{APP_VERSION}")


def register(app: typer.Typer) -> None:
    """
    Register the version command.
    """

    app.command(
        name="version",
        help="Display the current CareerOS version.",
    )(version)