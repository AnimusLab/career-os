"""
CareerOS Filesystem Service

Responsible for interacting with the filesystem.

Responsibilities
----------------
- Locate CareerOS workspace
- Initialize workspace
- Validate workspace structure
- Create directories
- Create files

No command should directly use pathlib.
"""

from __future__ import annotations

from pathlib import Path

from career.constants import PROJECT_MARKER


class FilesystemService:
    """
    Filesystem operations for CareerOS.
    """

    DEFAULT_DIRECTORIES: tuple[str, ...] = (
       "companies",
        "applications",
        "resumes",
        "finances",
        "journal",
        "docs",
        "trackers",
        "notes",
        "projects",
    )

    def __init__(self, start_path: Path | None = None) -> None:
        self.start_path = (start_path or Path.cwd()).resolve()

    # ------------------------------------------------------------------ #
    # Workspace Discovery
    # ------------------------------------------------------------------ #

    def find_project_root(self) -> Path:
        """
        Search upwards until the CareerOS workspace marker is found.

        Returns
        -------
        Path
            Workspace root.

        Raises
        ------
        FileNotFoundError
            If no workspace exists.
        """

        current = self.start_path

        while True:

            if (current / PROJECT_MARKER).exists():
                return current

            if current.parent == current:
                break

            current = current.parent

        raise FileNotFoundError(
            "CareerOS workspace not found.\n"
            "Run 'career init' first."
        )

    def workspace_exists(self) -> bool:
        """
        Return True if a CareerOS workspace exists.
        """

        try:
            self.find_project_root()
            return True

        except FileNotFoundError:
            return False

    # ------------------------------------------------------------------ #
    # Workspace Initialization
    # ------------------------------------------------------------------ #

    def initialize_workspace(self, root: Path) -> Path:
        """
        Create a brand-new CareerOS workspace.

        Parameters
        ----------
        root:
            Directory where the workspace should be created.

        Returns
        -------
        Path
            Workspace root.

        Raises
        ------
        FileExistsError
            If the workspace is already initialized.
        """

        root = root.resolve()

        marker = root / PROJECT_MARKER

        if marker.exists():
            raise FileExistsError(
                "CareerOS workspace already exists."
            )

        self.create_directory(root)

        self.create_marker(root)

        for directory in self.DEFAULT_DIRECTORIES:
            self.create_directory(root / directory)

        return root

    # ------------------------------------------------------------------ #
    # Validation
    # ------------------------------------------------------------------ #

    def validate_workspace(self, root: Path | None = None) -> bool:
        """
        Validate the minimum CareerOS workspace structure.
        """

        root = root or self.find_project_root()

        if not (root / PROJECT_MARKER).exists():
            return False

        for directory in self.DEFAULT_DIRECTORIES:

            if not (root / directory).exists():
                return False

        return True

    # ------------------------------------------------------------------ #
    # Directory Operations
    # ------------------------------------------------------------------ #

    @staticmethod
    def create_directory(path: Path) -> Path:
        """
        Create a directory if it does not already exist.
        """

        path.mkdir(
            parents=True,
            exist_ok=True,
        )

        return path

    @staticmethod
    def create_marker(root: Path) -> Path:
        """
        Create the CareerOS workspace marker.
        """

        marker = root / PROJECT_MARKER

        marker.touch(exist_ok=False)

        return marker

    # ------------------------------------------------------------------ #
    # File Operations
    # ------------------------------------------------------------------ #

    @staticmethod
    def create_file(
        path: Path,
        content: str = "",
        *,
        overwrite: bool = False,
    ) -> Path:
        """
        Create a file.

        Parameters
        ----------
        path:
            File path.

        content:
            Initial file contents.

        overwrite:
            Overwrite existing file.
        """

        if path.exists() and not overwrite:
            raise FileExistsError(path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        path.write_text(
            content,
            encoding="utf-8",
        )

        return path