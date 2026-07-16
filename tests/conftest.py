"""
Shared pytest fixtures for the CareerOS test suite.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from career.main import app
from career.services.filesystem import FilesystemService


@pytest.fixture()
def runner() -> CliRunner:
    """
    A Typer CLI test runner.
    """

    return CliRunner()


@pytest.fixture()
def workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """
    An initialized CareerOS workspace with the current working directory
    pointed at it.
    """

    FilesystemService().initialize_workspace(tmp_path)

    monkeypatch.chdir(tmp_path)

    return tmp_path