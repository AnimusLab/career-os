"""
CareerOS Parser

Responsible for parsing user input into structured commands.

The parser does NOT execute commands.
It only understands them.
"""

from __future__ import annotations

from dataclasses import dataclass


# ==============================================================================
# Parsed Command
# ==============================================================================

@dataclass(slots=True, frozen=True)
class ParsedCommand:
    """
    Represents a parsed user command.
    """

    action: str

    arguments: list[str]


# ==============================================================================
# Parser
# ==============================================================================

class CommandParser:
    """
    Parses raw user input into a ParsedCommand.
    """

    @staticmethod
    def parse(command: str) -> ParsedCommand:
        """
        Parse a command string.

        Example
        -------
        Input:
            "company add BrowserStack"

        Output:
            ParsedCommand(
                action="company",
                arguments=["add", "BrowserStack"]
            )
        """

        command = command.strip()

        if not command:
            return ParsedCommand(
                action="",
                arguments=[],
            )

        tokens = command.split()

        return ParsedCommand(
            action=tokens[0].lower(),
            arguments=tokens[1:],
        )