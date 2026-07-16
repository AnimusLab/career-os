"""
CareerOS Help Command

Displays every registered CareerOS command.

Unlike the other command modules, help does not register itself directly —
it needs the CommandRegistry to be fully populated first, so main.py binds
it once every other command has registered.
"""

from __future__ import annotations

from career.registry import CommandRegistry
from career.services.terminal import TerminalService

terminal = TerminalService()


def render_help(registry: CommandRegistry) -> None:
    """
    Print every registered command and its description.
    """

    terminal.header()

    terminal.print("[bold]Available Commands[/bold]")

    terminal.print()

    for command in registry.all():

        terminal.print(f"  [cyan]{command.name}[/cyan]  {command.description}")

    terminal.rule()