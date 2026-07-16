"""
CareerOS Frontmatter Utilities

Reads and writes simple YAML frontmatter blocks inside Markdown files.

Format
------
---
key: value
---

Body content follows.
"""

from __future__ import annotations

from typing import Any

import yaml

FRONTMATTER_DELIMITER: str = "---"


def render(metadata: dict[str, Any], body: str = "") -> str:
    """
    Render a Markdown document with a YAML frontmatter block.
    """

    header = yaml.safe_dump(
        metadata,
        sort_keys=False,
        default_flow_style=False,
    ).strip()

    return f"{FRONTMATTER_DELIMITER}\n{header}\n{FRONTMATTER_DELIMITER}\n\n{body}"


def parse(content: str) -> tuple[dict[str, Any], str]:
    """
    Parse a Markdown document's frontmatter block.

    Returns
    -------
    (metadata, body)
        metadata is an empty dict if no frontmatter block is present.
    """

    if not content.startswith(FRONTMATTER_DELIMITER):
        return {}, content

    parts = content.split(FRONTMATTER_DELIMITER, 2)

    if len(parts) < 3:
        return {}, content

    _, header, body = parts

    metadata = yaml.safe_load(header) or {}

    return metadata, body.lstrip("\n")