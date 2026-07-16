"""
CLI tests for career init, career version, and career help.
"""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from career.main import app
from career.services.filesystem import FilesystemService


def test_init_creates_workspace(runner: CliRunner, tmp_path: Path) -> None:
    result = runner.invoke(app, ["init", str(tmp_path)])

    assert result.exit_code == 0
    assert (tmp_path / ".careeros").exists()

    for directory in FilesystemService.DEFAULT_DIRECTORIES:
        assert (tmp_path / directory).is_dir()


def test_init_twice_warns_without_crashing(runner: CliRunner, tmp_path: Path) -> None:
    runner.invoke(app, ["init", str(tmp_path)])

    result = runner.invoke(app, ["init", str(tmp_path)])

    assert result.exit_code == 0
    assert "already exists" in result.stdout


def test_version_command(runner: CliRunner) -> None:
    result = runner.invoke(app, ["version"])

    assert result.exit_code == 0
    assert "CareerOS" in result.stdout


def test_help_command_lists_registered_commands(runner: CliRunner) -> None:
    result = runner.invoke(app, ["help"])

    assert result.exit_code == 0

    for name in ("dashboard", "init", "version", "help", "note", "project"):
        assert name in result.stdout