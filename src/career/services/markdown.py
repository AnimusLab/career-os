"""
CareerOS Markdown Service

Responsible for reading and writing Markdown documents.

This service is the single abstraction layer between the
filesystem and markdown content.

No command should directly open or write markdown files.
"""

from __future__ import annotations

from pathlib import Path


class MarkdownService:
    """
    Read and write Markdown files.
    """

    @staticmethod
    def read(path: Path) -> str:
        """
        Read a markdown document.

        Parameters
        ----------
        path:
            Markdown file path.
        """

        return path.read_text(
            encoding="utf-8"
        )

    @staticmethod
    def write(
        path: Path,
        content: str,
    ) -> None:
        """
        Write markdown content.

        Creates parent directories if required.
        """

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        path.write_text(
            content,
            encoding="utf-8",
        )

    @staticmethod
    def exists(path: Path) -> bool:
        """
        Check whether a markdown file exists.
        """

        return path.exists()

    @staticmethod
    def append(
        path: Path,
        content: str,
    ) -> None:
        """
        Append markdown content.
        """

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with path.open(
            "a",
            encoding="utf-8",
        ) as file:

            file.write(content)