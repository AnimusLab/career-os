"""
CareerOS Terminal Service

Provides a single interface for all terminal output.

Rules
-----
- Commands should only communicate through TerminalService.
- Never instantiate Rich Console outside this service.
"""

from __future__ import annotations

from typing import Any
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule

from career.constants import(
    APP_NAME,
    APP_VERSION,
)


class TerminalService:
    """
    Wrapper around Rich Console.
    """

    def __init__(self) -> None:
        self.console = Console()

    # ------------------------------------------------------------------

    def print(self, *args: Any, **kwargs: Any) -> None:
        """
        Print to the terminal.
        """

        self.console.print(*args, **kwargs)
    
    # ------------------------------------------------------------------

    def rule(
        self,
        title: str = "",
    ) -> None:
        """
        Print a horizontal rule.
        """
        self.console.print(
            Rule(title)
        )
    
    # ------------------------------------------------------------------

    def panel(
        self, 
        content: str,
        title: str | None = None,
    ) -> None:
        """
        Print content inside a panel.
        """
        self.console.print(
            Panel(
                content,
                title=title,
                expand=False,
            )
        )
    
    # ------------------------------------------------------------------

    def success(
        self,
        message: str,
    ) -> None:
        """
        Success message.
        """
        self.console.print(
            f"[green]✓[/green] {message}"
        )
    
    # ------------------------------------------------------------------

    def warning(
        self,
        message: str,
    ) -> None:
        """
        Warning message.
        """
        self.console.print(
            f"[yellow]⚠[/yellow] {message}"
        )

    # ------------------------------------------------------------------

    def error(self, message: str,) -> None:
        """
        Error message.
        """
        self.console.print(
            f"[red]✗[/red] {message}"
        )

    # ------------------------------------------------------------------

    def info(self, message: str,) -> None:
        """
        Information message.
        """
        self.console.print(
            f"[cyan]ℹ[/cyan] {message}"
        )
    
    # ------------------------------------------------------------------

    def header(self) -> None:
        """
        Print the application header.
        """
        self.rule(
            f"[bold cyan]{APP_NAME} v{APP_VERSION}"
        )