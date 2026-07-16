"""
Tests for career.context
"""

from __future__ import annotations

from pathlib import Path

from career.context import create_context


def test_create_context_without_config_uses_defaults(tmp_path: Path) -> None:
    context = create_context(tmp_path)

    assert context.city == "Mumbai"
    assert context.target_role == "Backend Software Engineer"
    assert context.target_salary == 15
    assert context.debug is False


def test_create_context_directories_are_relative_to_root(tmp_path: Path) -> None:
    context = create_context(tmp_path)

    assert context.companies_dir == tmp_path / "companies"
    assert context.notes_dir == tmp_path / "notes"
    assert context.projects_dir == tmp_path / "projects"
    assert context.trackers_dir == tmp_path / "trackers"


def test_create_context_reads_career_yaml(tmp_path: Path) -> None:
    (tmp_path / "career.yaml").write_text(
        "career:\n  city: Bengaluru\n  target_role: AI Engineer\n  target_salary_lpa: 22\n",
        encoding="utf-8",
    )

    context = create_context(tmp_path)

    assert context.city == "Bengaluru"
    assert context.target_role == "AI Engineer"
    assert context.target_salary == 22