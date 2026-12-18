"""Console helpers, small custom hooks, and shared formatting utilities."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable

from rich.console import Console
from rich.table import Table
from rich.text import Text

console = Console()


def success(message: str) -> None:
    console.print(f"[green]✓[/green] {message}")


def error(message: str) -> None:
    console.print(f"[red]Error:[/red] {message}")


def warn(message: str) -> None:
    console.print(f"[yellow]Warning:[/yellow] {message}")


def print_table(title: str, columns: list[str], rows: list[tuple]) -> None:
    """Render rows as a rich table, or a friendly empty message."""
    if not rows:
        console.print(f"[dim]{title}: no records yet[/dim]")
        return
    table = Table(title=title, header_style="bold cyan")
    for column in columns:
        table.add_column(column)
    for row in rows:
        table.add_row(*(Text(str(cell)) for cell in row))
    console.print(table)


class HookRegistry:
    """Tiny publish/subscribe hook registry with an in-session history."""

    def __init__(self) -> None:
        self._handlers: dict[str, list[Callable]] = defaultdict(list)
        self.history: list[str] = []

    def on(self, event: str):
        """Register a handler with ``@hooks.on("event-name")``."""

        def decorator(handler: Callable) -> Callable:
            self._handlers[event].append(handler)
            return handler

        return decorator

    def emit(self, event: str, message: str, **payload) -> None:
        """Record an action and notify its handlers."""
        self.history.append(message)
        for handler in self._handlers.get(event, []):
            handler(message=message, **payload)


hooks = HookRegistry()


@hooks.on("task.completed")
def _celebrate_completion(message: str, **_) -> None:
    console.print("[bold magenta]Nice work — task complete![/bold magenta]")
