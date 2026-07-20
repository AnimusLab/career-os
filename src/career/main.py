"""
CareerOS

Entry point for the CareerOS CLI.

This module is command registration only — no business logic.
"""

from __future__ import annotations

import sys

import typer

from career.commands import dashboard, help as help_command, init, note, projects, version
from career.commands.help import render_help
from career.language.entities import EntityExtractor
from career.language.intents import IntentDetector
from career.language.router import Router
from career.language.tokenizer import Tokenizer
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
#
# Known Typer subcommands (dashboard, init, version, help, note, project)
# dispatch through Typer exactly as before — their own argument parsing,
# confirmations, and help text are unchanged. Anything else typed after
# `career` — apply, rejected, next, today, or any free-English sentence —
# falls through to the language pipeline instead of Typer's "No such
# command" error.

KNOWN_COMMAND_NAMES: frozenset[str] = frozenset(command.name for command in _COMMANDS)


def _run_free_text(args: list[str]) -> None:
    """
    Run raw CLI arguments through the full language pipeline:

        Tokenizer -> Intent Detector -> Entity Extractor -> Router

    Uses Tokenizer.from_words, not Tokenizer.tokenize — the shell has
    already split and unquoted these arguments, so they must be treated
    as pre-formed tokens, not re-parsed as one raw string.
    """

    tokens = Tokenizer.from_words(args)

    intent_match = IntentDetector.detect(tokens)

    entity_match = EntityExtractor.extract(intent_match)

    result = Router.route(
        entity_match,
        help_handler=lambda match: help_command.render_help(registry),
    )

    raise SystemExit(0 if result.handled else 1)


def main() -> None:

    args = sys.argv[1:]

    is_flag = bool(args) and args[0].startswith("-")

    is_known_command = bool(args) and args[0] in KNOWN_COMMAND_NAMES

    if args and not is_flag and not is_known_command:
        _run_free_text(args)
        return

    app()


if __name__ == "__main__":
    main()