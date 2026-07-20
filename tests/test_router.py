"""
Tests for career.language.router.Router
"""

from __future__ import annotations

from pathlib import Path

import pytest

from career.language.entities import EntityExtractor
from career.language.router import Router
from career.services.filesystem import FilesystemService


@pytest.fixture()
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    FilesystemService().initialize_workspace(tmp_path)
    monkeypatch.chdir(tmp_path)
    return tmp_path


# ------------------------------------------------------------------ #
# Drift guard
# ------------------------------------------------------------------ #

def test_every_intent_rule_is_routed_or_is_help() -> None:
    """
    Every intent must either have a Router entry or be the one deliberate
    exception (help.show, routed via injected handler in main.py).
    """

    assert Router.unrouted_intents() == frozenset()


# ------------------------------------------------------------------ #
# Unknown intent
# ------------------------------------------------------------------ #

def test_unknown_intent_is_not_handled(capsys: pytest.CaptureFixture[str]) -> None:
    match = EntityExtractor.extract_text("prepare me for factwise interview")

    result = Router.route(match)

    assert result.handled is False
    assert "didn't understand" in capsys.readouterr().out


# ------------------------------------------------------------------ #
# Not-yet-implemented stubs
# ------------------------------------------------------------------ #

def test_career_apply_reports_not_implemented(capsys: pytest.CaptureFixture[str]) -> None:
    match = EntityExtractor.extract_text("apply to factwise")

    result = Router.route(match)

    assert result.handled is True
    assert "no service built" in capsys.readouterr().out


# ------------------------------------------------------------------ #
# help.show special case
# ------------------------------------------------------------------ #

def test_help_without_injected_handler_falls_back(capsys: pytest.CaptureFixture[str]) -> None:
    match = EntityExtractor.extract_text("help")

    result = Router.route(match)

    assert result.handled is True
    assert "career help" in capsys.readouterr().out


def test_help_with_injected_handler_is_called() -> None:
    match = EntityExtractor.extract_text("help")

    calls: list[str] = []

    result = Router.route(match, help_handler=lambda m: calls.append(m.intent))

    assert result.handled is True
    assert calls == ["help.show"]


# ------------------------------------------------------------------ #
# Missing entity guards
# ------------------------------------------------------------------ #

def test_note_open_without_title_is_not_handled(
    workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # "note open" alone extracts no title — the Router should refuse
    # cleanly rather than call note.open_note(title="").
    match = EntityExtractor.extract_text("note open")

    result = Router.route(match)

    assert result.handled is False
    assert "I need a title" in capsys.readouterr().out


# ------------------------------------------------------------------ #
# typer.Exit handling — the subtle bug this suite exists to catch
# ------------------------------------------------------------------ #

def test_note_open_missing_note_does_not_crash_router(workspace: Path) -> None:
    # note.open_note() raises typer.Exit(1) internally when the note
    # doesn't exist. The Router must catch that, not let it propagate.
    match = EntityExtractor.extract_text('note open "Does Not Exist"')

    result = Router.route(match)

    assert result.handled is False


def test_note_create_duplicate_is_handled_not_crashed(workspace: Path) -> None:
    # note.create() raises typer.Exit(0) for "already exists" — a
    # deliberate non-error stop, not a failure.
    first = EntityExtractor.extract_text('note create "React Hooks"')
    Router.route(first)

    second = EntityExtractor.extract_text('note create "React Hooks"')
    result = Router.route(second)

    assert result.handled is True


# ------------------------------------------------------------------ #
# Real end-to-end routing through to the filesystem
# ------------------------------------------------------------------ #

def test_note_create_via_router_actually_creates_file(workspace: Path) -> None:
    match = EntityExtractor.extract_text('note create "React Hooks" react frontend')

    result = Router.route(match)

    assert result.handled is True
    assert (workspace / "notes" / "react-hooks.md").exists()


def test_project_create_via_router_actually_creates_file(workspace: Path) -> None:
    match = EntityExtractor.extract_text("project create CareerOS")

    result = Router.route(match)

    assert result.handled is True
    assert (workspace / "projects" / "careeros.md").exists()


def test_project_archive_via_router_updates_status(workspace: Path) -> None:
    Router.route(EntityExtractor.extract_text("project create CareerOS"))

    result = Router.route(EntityExtractor.extract_text("project archive CareerOS"))

    assert result.handled is True
    assert (workspace / "projects" / ".archive" / "careeros.md").exists()


def test_dashboard_and_version_route_without_error(
    workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert Router.route(EntityExtractor.extract_text("dashboard")).handled is True
    assert Router.route(EntityExtractor.extract_text("version")).handled is True

    output = capsys.readouterr().out
    assert "CareerOS" in output