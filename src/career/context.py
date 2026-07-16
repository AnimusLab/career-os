"""
CareerOS Runtime Context

The Context is the heart of CareerOS.

It represents the current CareerOS workspace and provides access to important
filesystem locations and configuration.

No business logic belongs here.
"""

from __future__ import annotations

from pathlib import Path
from dataclasses import dataclass

from career.config import AppConfig, load_config


@dataclass(slots=True)
class CareerContext:
    """
    Runtime context for CareerOS.

    Every command receives a CareerContext instance.
    """

    project_root: Path

    companies_dir: Path
    applications_dir: Path
    resumes_dir: Path
    finances_dir: Path
    journal_dir: Path
    docs_dir: Path
    trackers_dir: Path
    notes_dir: Path
    projects_dir: Path

    config: AppConfig

    @property
    def city(self) -> str:
        return self.config.career.city

    @property
    def target_role(self) -> str:
        return self.config.career.target_role

    @property
    def target_salary(self) -> int:
        return self.config.career.target_salary_lpa

    @property
    def debug(self) -> bool:
        return self.config.debug


def create_context(project_root: Path) -> CareerContext:
    """
    Create a CareerContext from a repository root.

    Loads career.yaml from the workspace root, if present.
    """

    config = load_config(project_root / "career.yaml")

    return CareerContext(
        project_root=project_root,
        companies_dir=project_root / "companies",
        applications_dir=project_root / "applications",
        resumes_dir=project_root / "resumes",
        finances_dir=project_root / "finances",
        journal_dir=project_root / "journal",
        docs_dir=project_root / "docs",
        trackers_dir=project_root / "trackers",
        notes_dir=project_root / "notes",
        projects_dir=project_root / "projects",
        config=config,
    )