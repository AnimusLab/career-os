"""
CareerOS Configuration

Loads and validates the user's career.yaml configuration.

This module is the single source of truth for runtime configuration.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from pydantic import BaseModel, Field


# ============================================================
# Configuration Models
# ============================================================

class ProfileConfig(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""
    github: str = ""
    linkedin: str = ""
    portfolio: str = ""


class CareerConfig(BaseModel):
    city: str = "Mumbai"
    country: str = "India"

    target_role: str = "Backend Software Engineer"
    preferred_roles: list[str] = Field(default_factory=list)

    minimum_salary_lpa: int = 10
    target_salary_lpa: int = 15
    dream_salary_lpa: int = 20

    willing_to_relocate: bool = False
    work_mode: str = "Hybrid"


class AnimusConfig(BaseModel):
    enabled: bool = True
    name: str = ""
    website: str = ""
    target_clients: int = 0
    target_profit_crore: float = 0


class ThemeConfig(BaseModel):
    color: str = "blue"
    emoji: bool = True


class DashboardConfig(BaseModel):
    show_quotes: bool = True
    show_weather: bool = False
    show_git_status: bool = True


class AppConfig(BaseModel):
    profile: ProfileConfig = Field(default_factory=ProfileConfig)

    career: CareerConfig = Field(default_factory=CareerConfig)

    animuslab: AnimusConfig = Field(default_factory=AnimusConfig)

    theme: ThemeConfig = Field(default_factory=ThemeConfig)

    dashboard: DashboardConfig = Field(default_factory=DashboardConfig)

    debug: bool = False


def load_config(config_path: Path) -> AppConfig:
    """
    Load CareerOS configuration.

    Parameters
    ----------
    config_path:
        Path to career.yaml

    Returns
    -------
    AppConfig
    """

    if not config_path.exists():
        return AppConfig()

    with config_path.open("r", encoding="utf-8") as file:
        data: dict[str, Any] = yaml.safe_load(file) or {}

    return AppConfig.model_validate(data)