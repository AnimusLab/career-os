"""
CareerOS Command Registry

Responsible for registering and retrieving commands.

The registry is intentionally framework-agnostic.
It should not depend on Typer or Rich.

Commands register themselves here.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable


# ==========================================================
# Command Definition
# ==========================================================

@dataclass(slots=True, frozen=True)
class Command:
    """
    Represents a CareerOS command.
    """

    name: str

    description: str

    handler: Callable[..., object]

    aliases: tuple[str, ...] = field(default_factory=tuple)


# ==========================================================
# Registry
# ==========================================================

class CommandRegistry:
    """
    Stores all registered commands.
    """

    def __init__(self) -> None:

        self._commands: dict[str, Command] = {}

        self._aliases: dict[str, str] = {}

    # ------------------------------------------------------

    def register(self, command: Command) -> None:
        """
        Register a new command.

        Raises
        ------
        ValueError
            If a duplicate command or alias exists.
        """

        if command.name in self._commands:
            raise ValueError(
                f"Command '{command.name}' already registered."
            )

        self._commands[command.name] = command

        for alias in command.aliases:

            if alias in self._aliases:
                raise ValueError(
                    f"Alias '{alias}' already exists."
                )

            self._aliases[alias] = command.name

    # ------------------------------------------------------

    def get(self, name: str) -> Command | None:
        """
        Retrieve a command by name or alias.
        """

        if name in self._commands:
            return self._commands[name]

        alias = self._aliases.get(name)

        if alias:
            return self._commands.get(alias)

        return None

    # ------------------------------------------------------

    def exists(self, name: str) -> bool:
        """
        Check whether a command exists.
        """

        return self.get(name) is not None

    # ------------------------------------------------------

    def all(self) -> list[Command]:
        """
        Return all commands sorted alphabetically.
        """

        return sorted(
            self._commands.values(),
            key=lambda command: command.name,
        )

    # ------------------------------------------------------

    def names(self) -> list[str]:
        """
        Return every registered command name.
        """

        return sorted(self._commands.keys())

    # ------------------------------------------------------

    def clear(self) -> None:
        """
        Clear the registry.
        """

        self._commands.clear()

        self._aliases.clear()