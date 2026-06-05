"""Output helpers: TTY detection, JSON stdout, structured stderr errors."""

import json
import os
import sys
from typing import Any

from rich.console import Console


def is_tty() -> bool:
    """Return True if stdout is a terminal and NO_COLOR is not set."""
    if os.environ.get("NO_COLOR"):
        return False
    return sys.stdout.isatty()


# Always write diagnostics/progress to stderr so stdout stays clean for data
stderr_console = Console(stderr=True)


def print_json(data: Any) -> None:
    """Write structured data as JSON to stdout."""
    print(json.dumps(data, ensure_ascii=False, indent=2))


def print_ndjson_line(data: Any) -> None:
    """Write a single JSON object as one NDJSON line to stdout."""
    print(json.dumps(data, ensure_ascii=False))


def print_error(what: str, reason: str, suggestion: str, help_cmd: str) -> None:
    """Write a structured error as JSON to stderr."""
    payload = {
        "error": what,
        "reason": reason,
        "suggestion": suggestion,
        "help": help_cmd,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
