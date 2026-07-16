"""
Tests for career.registry.CommandRegistry
"""

from __future__ import annotations

import pytest

from career.registry import Command, CommandRegistry


def _noop() -> None:
    return None


def test_register_and_get() -> None:
    registry = CommandRegistry()

    command = Command(name="note", description="Manage notes.", handler=_noop)

    registry.register(command)

    assert registry.get("note") is command
    assert registry.exists("note") is True


def test_register_duplicate_raises() -> None:
    registry = CommandRegistry()

    registry.register(Command(name="note", description="", handler=_noop))

    with pytest.raises(ValueError):
        registry.register(Command(name="note", description="", handler=_noop))


def test_aliases_resolve_to_command() -> None:
    registry = CommandRegistry()

    command = Command(
        name="dashboard",
        description="",
        handler=_noop,
        aliases=("home",),
    )

    registry.register(command)

    assert registry.get("home") is command


def test_duplicate_alias_raises() -> None:
    registry = CommandRegistry()

    registry.register(
        Command(name="dashboard", description="", handler=_noop, aliases=("home",))
    )

    with pytest.raises(ValueError):
        registry.register(
            Command(name="status", description="", handler=_noop, aliases=("home",))
        )


def test_all_returns_sorted_commands() -> None:
    registry = CommandRegistry()

    registry.register(Command(name="version", description="", handler=_noop))
    registry.register(Command(name="init", description="", handler=_noop))

    names = [command.name for command in registry.all()]

    assert names == ["init", "version"]


def test_get_unknown_command_returns_none() -> None:
    registry = CommandRegistry()

    assert registry.get("does-not-exist") is None