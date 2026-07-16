"""
CLI tests for career project create/list/open/status/archive.
"""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from career.main import app


def test_project_create_and_status(runner: CliRunner, workspace: Path) -> None:
    create_result = runner.invoke(app, ["project", "create", "CareerOS"])
    assert create_result.exit_code == 0

    status_result = runner.invoke(app, ["project", "status", "CareerOS"])
    assert status_result.exit_code == 0
    assert "active" in status_result.stdout


def test_project_list_empty(runner: CliRunner, workspace: Path) -> None:
    result = runner.invoke(app, ["project", "list"])

    assert result.exit_code == 0
    assert "No projects yet" in result.stdout


def test_project_archive_updates_status_and_hides_from_list(
    runner: CliRunner, workspace: Path
) -> None:
    runner.invoke(app, ["project", "create", "CareerOS"])

    archive_result = runner.invoke(app, ["project", "archive", "CareerOS"])
    assert archive_result.exit_code == 0

    list_result = runner.invoke(app, ["project", "list"])
    assert "No projects yet" in list_result.stdout

    status_result = runner.invoke(app, ["project", "status", "CareerOS"])
    assert status_result.exit_code == 0
    assert "archived" in status_result.stdout


def test_project_status_missing_project_errors(runner: CliRunner, workspace: Path) -> None:
    result = runner.invoke(app, ["project", "status", "Ghost Project"])

    assert result.exit_code == 1


def test_project_create_duplicate_warns(runner: CliRunner, workspace: Path) -> None:
    runner.invoke(app, ["project", "create", "CareerOS"])

    result = runner.invoke(app, ["project", "create", "CareerOS"])

    assert result.exit_code == 0
    assert "already exists" in result.stdout