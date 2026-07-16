"""
CareerOS Note Commands

Plain-English commands for managing notes. No flags required.

    career note create "React Hooks"
    career note list
    career note open "React Hooks"
    career note search python
    career note delete "React Hooks"
    career note archive "React Hooks"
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
    help="Create, find, and manage notes.",
    no_args_is_help=True,
)

terminal = TerminalService()
markdown = MarkdownService()

ARCHIVE_DIRNAME = ".archive"


# ------------------------------------------------------------------ #
# Helpers
# ------------------------------------------------------------------ #

def _notes_dir() -> Path:
    context = create_context(Path.cwd())
    return context.notes_dir


def _archive_dir() -> Path:
    return _notes_dir() / ARCHIVE_DIRNAME


def _find(title: str, *, include_archived: bool = True) -> Path | None:
    """
    Locate a note file by title or slug, active notes first.
    """

    slug = slugify(title)

    candidates = [_notes_dir() / f"{slug}{MARKDOWN_EXTENSION}"]

    if include_archived:
        candidates.append(_archive_dir() / f"{slug}{MARKDOWN_EXTENSION}")

    for candidate in candidates:

        if candidate.exists():
            return candidate

    return None


# ------------------------------------------------------------------ #
# Commands
# ------------------------------------------------------------------ #

@app.command(name="create", help="Create a new note.")
def create(
    title: str = typer.Argument(..., help='Note title, e.g. "React Hooks".'),
    tags: list[str] = typer.Argument(
        None,
        help="Optional tags, e.g. react frontend.",
    ),
) -> None:
    """
    Create a new note.
    """

    slug = slugify(title)

    path = _notes_dir() / f"{slug}{MARKDOWN_EXTENSION}"

    if path.exists():
        terminal.warning(f"A note titled '{title}' already exists.")
        raise typer.Exit(0)

    content = frontmatter.render(
        {
            "title": title,
            "tags": tags or [],
            "created": datetime.now().strftime(DATE_FORMAT),
        },
        body=f"# {title}\n\n",
    )

    markdown.write(path, content)

    terminal.success(f"Created note '{title}'.")


@app.command(name="list", help="List all notes.")
def list_notes() -> None:
    """
    List every active note.
    """

    notes = sorted(_notes_dir().glob(f"*{MARKDOWN_EXTENSION}"))

    if not notes:
        terminal.info('No notes yet. Try: career note create "My First Note"')
        return

    terminal.header()

    for note in notes:

        metadata, _ = frontmatter.parse(markdown.read(note))

        title = metadata.get("title", note.stem)

        tags = metadata.get("tags") or []

        tag_display = f" [grey70]({', '.join(tags)})[/grey70]" if tags else ""

        terminal.print(f"  [cyan]{title}[/cyan]{tag_display}")


@app.command(name="open", help="Open and display a note.")
def open_note(
    title: str = typer.Argument(..., help="Note title to open."),
) -> None:
    """
    Print the contents of a note.
    """

    path = _find(title)

    if path is None:
        terminal.error(f"No note found matching '{title}'.")
        raise typer.Exit(1)

    _, body = frontmatter.parse(markdown.read(path))

    terminal.panel(body.strip(), title=title)


@app.command(name="search", help="Search notes by keyword.")
def search(
    query: str = typer.Argument(..., help="Keyword to search for."),
) -> None:
    """
    Search every note's content for a keyword.
    """

    matches: list[str] = []

    for note in sorted(_notes_dir().glob(f"*{MARKDOWN_EXTENSION}")):

        content = markdown.read(note)

        if query.lower() in content.lower():

            metadata, _ = frontmatter.parse(content)

            matches.append(metadata.get("title", note.stem))

    if not matches:
        terminal.info(f"No notes match '{query}'.")
        return

    terminal.header()

    for title in matches:
        terminal.print(f"  [cyan]{title}[/cyan]")


@app.command(name="delete", help="Permanently delete a note.")
def delete(
    title: str = typer.Argument(..., help="Note title to delete."),
) -> None:
    """
    Permanently delete a note.
    """

    path = _find(title)

    if path is None:
        terminal.error(f"No note found matching '{title}'.")
        raise typer.Exit(1)

    confirmed = typer.confirm(f"Permanently delete '{title}'?", default=False)

    if not confirmed:
        terminal.info("Cancelled.")
        raise typer.Exit(0)

    path.unlink()

    terminal.success(f"Deleted note '{title}'.")


@app.command(name="archive", help="Archive a note.")
def archive(
    title: str = typer.Argument(..., help="Note title to archive."),
) -> None:
    """
    Move a note into the archive.
    """

    path = _find(title, include_archived=False)

    if path is None:
        terminal.error(f"No active note found matching '{title}'.")
        raise typer.Exit(1)

    archive_dir = _archive_dir()

    archive_dir.mkdir(parents=True, exist_ok=True)

    destination = archive_dir / path.name

    path.rename(destination)

    terminal.success(f"Archived note '{title}'.")