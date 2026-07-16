"""
Tests for career.services.filesystem.FilesystemService
"""

from __future__ import annotations

from pathlib import Path

import pytest

from career.services.filesystem import FilesystemService


def test_initialize_workspace_creates_marker_and_directories(tmp_path: Path) -> None:
    filesystem = FilesystemService()

    root = filesystem.initialize_workspace(tmp_path)

    assert root == tmp_path.resolve()
    assert (tmp_path / ".careeros").exists()

    for directory in FilesystemService.DEFAULT_DIRECTORIES:
        assert (tmp_path / directory).is_dir()


def test_initialize_workspace_twice_raises(tmp_path: Path) -> None:
    filesystem = FilesystemService()

    filesystem.initialize_workspace(tmp_path)

    with pytest.raises(FileExistsError):
        filesystem.initialize_workspace(tmp_path)


def test_find_project_root_searches_upwards(tmp_path: Path) -> None:
    filesystem = FilesystemService()

    filesystem.initialize_workspace(tmp_path)

    nested = tmp_path / "companies" / "deeper"
    nested.mkdir(parents=True)

    found_root = FilesystemService(start_path=nested).find_project_root()

    assert found_root == tmp_path.resolve()


def test_find_project_root_raises_when_missing(tmp_path: Path) -> None:
    filesystem = FilesystemService(start_path=tmp_path)

    with pytest.raises(FileNotFoundError):
        filesystem.find_project_root()


def test_workspace_exists(tmp_path: Path) -> None:
    filesystem = FilesystemService(start_path=tmp_path)

    assert filesystem.workspace_exists() is False

    filesystem.initialize_workspace(tmp_path)

    assert FilesystemService(start_path=tmp_path).workspace_exists() is True


def test_validate_workspace_detects_missing_directory(tmp_path: Path) -> None:
    filesystem = FilesystemService()

    filesystem.initialize_workspace(tmp_path)

    assert filesystem.validate_workspace(tmp_path) is True

    # Remove one of the required directories.
    (tmp_path / "notes").rmdir()

    assert filesystem.validate_workspace(tmp_path) is False


def test_create_file_raises_if_exists_without_overwrite(tmp_path: Path) -> None:
    path = tmp_path / "file.md"

    FilesystemService.create_file(path, "hello")

    with pytest.raises(FileExistsError):
        FilesystemService.create_file(path, "hello again")

    FilesystemService.create_file(path, "overwritten", overwrite=True)

    assert path.read_text() == "overwritten"