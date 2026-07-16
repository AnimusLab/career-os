"""
Tests for career.config
"""

from __future__ import annotations

from pathlib import Path

from career.config import AppConfig, load_config


def test_load_config_returns_defaults_when_missing(tmp_path: Path) -> None:
    config = load_config(tmp_path / "career.yaml")

    assert isinstance(config, AppConfig)
    assert config.career.city == "Mumbai"


def test_load_config_reads_full_career_yaml(tmp_path: Path) -> None:
    config_path = tmp_path / "career.yaml"

    config_path.write_text(
        """
profile:
  name: Test User
  email: test@example.com

career:
  city: Pune
  country: India
  target_role: Platform Engineer
  preferred_roles:
    - Platform Engineer
    - Backend Engineer
  minimum_salary_lpa: 12
  target_salary_lpa: 18
  dream_salary_lpa: 25
  willing_to_relocate: true
  work_mode: Remote

animuslab:
  enabled: true
  target_profit_crore: 3.5

dashboard:
  show_weather: true

debug: true
""",
        encoding="utf-8",
    )

    config = load_config(config_path)

    assert config.profile.name == "Test User"
    assert config.career.city == "Pune"
    assert config.career.preferred_roles == ["Platform Engineer", "Backend Engineer"]
    assert config.career.willing_to_relocate is True
    assert config.animuslab.target_profit_crore == 3.5
    assert config.dashboard.show_weather is True
    assert config.debug is True


def test_load_config_ignores_unknown_fields(tmp_path: Path) -> None:
    config_path = tmp_path / "career.yaml"

    config_path.write_text("some_future_field: 123\n", encoding="utf-8")

    # Should not raise, and should fall back to defaults.
    config = load_config(config_path)

    assert config.career.city == "Mumbai"