"""
CareerOS Constants

This module contains immutable application-wide constants.

Rules:
    - No functions.
    - No classes.
    - No filesystem logic.
    - No environment variables.
    - No Path objects.
"""

from typing import Final

# ==============================================================================
# Application Metadata
# ==============================================================================

APP_NAME: Final[str] = "CareerOS"

APP_DESCRIPTION: Final[str] = (
    "A deterministic operating system for engineering careers."
)

APP_VERSION: Final[str] = "0.1.0"

APP_AUTHOR: Final[str] = "Tanishq Dasari"

# ==============================================================================
# UI
# ==============================================================================

PROMPT: Final[str] = "career > "

DIVIDER: Final[str] = "─" * 80

WELCOME_MESSAGE: Final[str] = """
CareerOS

Deterministic Career Operating System

Type 'help' to view available commands.
"""

# ==============================================================================
# Default Goals
# ==============================================================================

DEFAULT_CITY: Final[str] = "Mumbai"

DEFAULT_COUNTRY: Final[str] = "India"

DEFAULT_TARGET_ROLE: Final[str] = "Backend Software Engineer"

# ==============================================================================
# Salary Goals (LPA)
# ==============================================================================

MINIMUM_TARGET_LPA: Final[int] = 10

IDEAL_TARGET_LPA: Final[int] = 15

DREAM_TARGET_LPA: Final[int] = 20

# ==============================================================================
# Resume Types
# ==============================================================================

RESUME_BACKEND: Final[str] = "backend"

RESUME_AI: Final[str] = "ai"

RESUME_PLATFORM: Final[str] = "platform"

RESUME_RESEARCH: Final[str] = "research"

RESUME_TYPES: Final[tuple[str, ...]] = (
    RESUME_BACKEND,
    RESUME_AI,
    RESUME_PLATFORM,
    RESUME_RESEARCH,
)

# ==============================================================================
# Application Status
# ==============================================================================

STATUS_DRAFT: Final[str] = "draft"

STATUS_APPLIED: Final[str] = "applied"

STATUS_ASSESSMENT: Final[str] = "assessment"

STATUS_INTERVIEW: Final[str] = "interview"

STATUS_OFFER: Final[str] = "offer"

STATUS_ACCEPTED: Final[str] = "accepted"

STATUS_REJECTED: Final[str] = "rejected"

APPLICATION_STATUSES: Final[tuple[str, ...]] = (
    STATUS_DRAFT,
    STATUS_APPLIED,
    STATUS_ASSESSMENT,
    STATUS_INTERVIEW,
    STATUS_OFFER,
    STATUS_ACCEPTED,
    STATUS_REJECTED,
)

# ==============================================================================
# Themes (Rich)
# ==============================================================================

COLOR_PRIMARY: Final[str] = "bright_blue"

COLOR_SUCCESS: Final[str] = "green"

COLOR_WARNING: Final[str] = "yellow"

COLOR_ERROR: Final[str] = "red"

COLOR_INFO: Final[str] = "cyan"

COLOR_MUTED: Final[str] = "grey70"

# ==============================================================================
# Markdown
# ==============================================================================

MARKDOWN_EXTENSION: Final[str] = ".md"

# ==============================================================================
# Repository Marker
# ==============================================================================

PROJECT_MARKER: Final[str] = ".careeros"

# ==============================================================================
# Date Formats
# ==============================================================================

DATE_FORMAT: Final[str] = "%Y-%m-%d"

DATETIME_FORMAT: Final[str] = "%Y-%m-%d %H:%M:%S"