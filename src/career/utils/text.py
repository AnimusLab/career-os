"""
CareerOS Text Utilities

Small, dependency-free string helpers shared across commands.
"""

from __future__ import annotations

import re


def slugify(value: str) -> str:
    """
    Convert a title into a filesystem-safe slug.

    Examples
    --------
    "React Hooks" -> "react-hooks"
    "  Multiple   Spaces  " -> "multiple-spaces"
    """

    value = value.strip().lower()

    value = re.sub(r"[^a-z0-9\s_-]", "", value)

    value = re.sub(r"[\s_-]+", "-", value)

    return value.strip("-")