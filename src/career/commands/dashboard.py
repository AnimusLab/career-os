"""
CareerOS Dashboard Command

Displays the CareerOS dashboard.
"""

from __future__ import annotations

import typer

from career.constants import WELCOME_MESSAGE
from career.services.terminal import TerminalService

terminal = TerminalService()


def dashboard() -> None:
    """
    Display the CareerOS dashboard.
    """

    terminal.header()

    terminal.panel(
        WELCOME_MESSAGE,
        title="Welcome",
    )

    terminal.success("CareerOS initialized")

    terminal.success("Sprint 1 running")

    terminal.print()

    terminal.print("[bold]Next Steps[/bold]")

    terminal.print("  • help")

    terminal.print("  • version")

    terminal.print("  • init")

    terminal.rule()


def register(app: typer.Typer) -> None:
    """
    Register the dashboard command.
    """

    app.command(
        name="dashboard",
        help="Display the CareerOS dashboard.",
    )(dashboard)