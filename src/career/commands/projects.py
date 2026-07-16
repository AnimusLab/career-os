"""
CareerOS Project Commands

Plain-English commands for managing projects. No flags required.

    career project create CareerOS
    career project list
    career project open CareerOS
    career project status CareerOS
    career project archive CareerOS
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import typer

from career.constants import DATE_FORMAT, MARKDOWN_EXTENSION
from career.context import create_context
from career.services.markdown import MarkdownService
from career.services.terminal import TerminalService
from career.utils import frontmatter
from career.utils.text import slugify

app = typer.Typer(
    help="Create, track, and manage projects.",
    no_args_is_help=True,
)

terminal = TerminalService()
markdown = MarkdownService()

ARCHIVE_DIRNAME = ".archive"

STATUS_ACTIVE = "active"
STATUS_ARCHIVED = "archived"


# ------------------------------------------------------------------ #
# Helpers
# ------------------------------------------------------------------ #

def _projects_dir() -> Path:
    context = create_context(Path.cwd())
    return context.projects_dir


def _archive_dir() -> Path:
    return _projects_dir() / ARCHIVE_DIRNAME


def _find(name: str, *, include_archived: bool = True) -> Path | None:
    """
    Locate a project file by name or slug, active projects first.
    """

    slug = slugify(name)

    candidates = [_projects_dir() / f"{slug}{MARKDOWN_EXTENSION}"]

    if include_archived:
        candidates.append(_archive_dir() / f"{slug}{MARKDOWN_EXTENSION}")

    for candidate in candidates:

        if candidate.exists():
            return candidate

    return None


# ------------------------------------------------------------------ #
# Commands
# ------------------------------------------------------------------ #

@app.command(name="create", help="Create a new project.")
def create(
    name: str = typer.Argument(..., help="Project name, e.g. CareerOS."),
) -> None:
    """
    Create a new project.
    """

    slug = slugify(name)

    path = _projects_dir() / f"{slug}{MARKDOWN_EXTENSION}"

    if path.exists():
        terminal.warning(f"A project named '{name}' already exists.")
        raise typer.Exit(0)

    content = frontmatter.render(
        {
            "name": name,
            "status": STATUS_ACTIVE,
            "created": datetime.now().strftime(DATE_FORMAT),
        },
        body=f"# {name}\n\n",
    )

    markdown.write(path, content)

    terminal.success(f"Created project '{name}'.")


@app.command(name="list", help="List all active projects.")
def list_projects() -> None:
    """
    List every active project.
    """

    projects = sorted(_projects_dir().glob(f"*{MARKDOWN_EXTENSION}"))

    if not projects:
        terminal.info("No projects yet. Try: career project create CareerOS")
        return

    terminal.header()

    for project in projects:

        metadata, _ = frontmatter.parse(markdown.read(project))

        name = metadata.get("name", project.stem)

        status_value = metadata.get("status", STATUS_ACTIVE)

        terminal.print(f"  [cyan]{name}[/cyan] [grey70]({status_value})[/grey70]")


@app.command(name="open", help="Open and display a project.")
def open_project(
    name: str = typer.Argument(..., help="Project name to open."),
) -> None:
    """
    Print the contents of a project.
    """

    path = _find(name)

    if path is None:
        terminal.error(f"No project found matching '{name}'.")
        raise typer.Exit(1)

    _, body = frontmatter.parse(markdown.read(path))

    terminal.panel(body.strip(), title=name)


@app.command(name="status", help="Show a project's current status.")
def status(
    name: str = typer.Argument(..., help="Project name."),
) -> None:
    """
    Display a project's metadata.
    """

    path = _find(name)

    if path is None:
        terminal.error(f"No project found matching '{name}'.")
        raise typer.Exit(1)

    metadata, _ = frontmatter.parse(markdown.read(path))

    terminal.header()
    terminal.print(f"  [cyan]Name:[/cyan] {metadata.get('name', name)}")
    terminal.print(f"  [cyan]Status:[/cyan] {metadata.get('status', STATUS_ACTIVE)}")
    terminal.print(f"  [cyan]Created:[/cyan] {metadata.get('created', 'unknown')}")


@app.command(name="archive", help="Archive a project.")
def archive(
    name: str = typer.Argument(..., help="Project name to archive."),
) -> None:
    """
    Move a project into the archive and mark it archived.
    """

    path = _find(name, include_archived=False)

    if path is None:
        terminal.error(f"No active project found matching '{name}'.")
        raise typer.Exit(1)

    metadata, body = frontmatter.parse(markdown.read(path))

    metadata["status"] = STATUS_ARCHIVED

    archive_dir = _archive_dir()

    archive_dir.mkdir(parents=True, exist_ok=True)

    destination = archive_dir / path.name

    markdown.write(destination, frontmatter.render(metadata, body))

    path.unlink()

    terminal.success(f"Archived project '{name}'.")