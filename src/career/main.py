"""
CareerOS

Entry point for the CareerOS CLI.

This module is command registration only — no business logic.
"""

from __future__ import annotations

import typer

from career.commands import dashboard, help as help_command, init, note, projects, version
from career.commands.help import render_help
from career.registry import Command, CommandRegistry

# ============================================================
# CLI
# ============================================================

app = typer.Typer(
    name="career",
    help="CareerOS - Deterministic Career Operating System",
    no_args_is_help=True,
)

registry = CommandRegistry()

# ============================================================
# Command Registration
# ============================================================
#
# Each command module owns its own Typer wiring (register) and business
# logic (its named function). main.py only mounts them and records them
# in the shared registry.

_COMMANDS: tuple[Command, ...] = (
    Command(
        name="dashboard",
        description="Display the CareerOS dashboard.",
        handler=dashboard.dashboard,
    ),
    Command(
        name="init",
        description="Initialize a new CareerOS workspace.",
        handler=init.init,
    ),
    Command(
        name="version",
        description="Display the current CareerOS version.",
        handler=version.version,
    ),
    Command(
        name="help",
        description="List all available CareerOS commands.",
        handler=render_help,
    ),
    Command(
        name="note",
        description="Create, find, and manage notes.",
        handler=note.app,
    ),
    Command(
        name="project",
        description="Create, track, and manage projects.",
        handler=projects.app,
    ),
)

for command in _COMMANDS:
    registry.register(command)

dashboard.register(app)
init.register(app)
version.register(app)

app.add_typer(note.app, name="note")
app.add_typer(projects.app, name="project")


@app.command(
    name="help",
    help="List all available CareerOS commands.",
)
def help() -> None:
    """
    Display all registered CareerOS commands.
    """

    help_command.render_help(registry)


# ============================================================
# Main
# ============================================================

def main() -> None:
    app()


if __name__ == "__main__":
    main()