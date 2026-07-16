"""
CLI tests for career note create/list/open/search/delete/archive.
"""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from career.main import app


def test_note_create_and_open(runner: CliRunner, workspace: Path) -> None:
    create_result = runner.invoke(app, ["note", "create", "React Hooks", "react", "frontend"])
    assert create_result.exit_code == 0
    assert "Created note" in create_result.stdout

    open_result = runner.invoke(app, ["note", "open", "React Hooks"])
    assert open_result.exit_code == 0
    assert "React Hooks" in open_result.stdout


def test_note_create_duplicate_warns(runner: CliRunner, workspace: Path) -> None:
    runner.invoke(app, ["note", "create", "React Hooks"])

    result = runner.invoke(app, ["note", "create", "React Hooks"])

    assert result.exit_code == 0
    assert "already exists" in result.stdout


def test_note_list_empty(runner: CliRunner, workspace: Path) -> None:
    result = runner.invoke(app, ["note", "list"])

    assert result.exit_code == 0
    assert "No notes yet" in result.stdout


def test_note_list_shows_tags(runner: CliRunner, workspace: Path) -> None:
    runner.invoke(app, ["note", "create", "React Hooks", "react", "frontend"])

    result = runner.invoke(app, ["note", "list"])

    assert "React Hooks" in result.stdout
    assert "react" in result.stdout


def test_note_search_finds_keyword_in_body(runner: CliRunner, workspace: Path) -> None:
    runner.invoke(app, ["note", "create", "Python Notes"])

    note_path = workspace / "notes" / "python-notes.md"
    note_path.write_text(note_path.read_text() + "\nAsyncio is powerful.\n")

    result = runner.invoke(app, ["note", "search", "asyncio"])

    assert result.exit_code == 0
    assert "Python Notes" in result.stdout


def test_note_search_no_matches(runner: CliRunner, workspace: Path) -> None:
    runner.invoke(app, ["note", "create", "Python Notes"])

    result = runner.invoke(app, ["note", "search", "kubernetes"])

    assert "No notes match" in result.stdout


def test_note_open_missing_note_errors(runner: CliRunner, workspace: Path) -> None:
    result = runner.invoke(app, ["note", "open", "Does Not Exist"])

    assert result.exit_code == 1


def test_note_archive_moves_note_out_of_list(runner: CliRunner, workspace: Path) -> None:
    runner.invoke(app, ["note", "create", "Old Note"])

    archive_result = runner.invoke(app, ["note", "archive", "Old Note"])
    assert archive_result.exit_code == 0

    list_result = runner.invoke(app, ["note", "list"])
    assert "Old Note" not in list_result.stdout

    # Archived notes should still be openable.
    open_result = runner.invoke(app, ["note", "open", "Old Note"])
    assert open_result.exit_code == 0


def test_note_delete_requires_confirmation(runner: CliRunner, workspace: Path) -> None:
    runner.invoke(app, ["note", "create", "Temp Note"])

    declined = runner.invoke(app, ["note", "delete", "Temp Note"], input="n\n")
    assert declined.exit_code == 0
    assert (workspace / "notes" / "temp-note.md").exists()

    confirmed = runner.invoke(app, ["note", "delete", "Temp Note"], input="y\n")
    assert confirmed.exit_code == 0
    assert not (workspace / "notes" / "temp-note.md").exists()