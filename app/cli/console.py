from typing import Iterable, List

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt


class ConsoleUI:
    def __init__(self) -> None:
        self.console = Console()

    # ---------- generic helpers ----------

    def title(self, text: str) -> None:
        self.console.rule(f"[bold cyan]{text}[/bold cyan]")

    def palette(self, label: str, body: str) -> None:
        panel = Panel.fit(body, title=label, border_style="blue")
        self.console.print(panel)

    def ask(self, prompt: str) -> str:
        return Prompt.ask(prompt)

    def ask_password(self, prompt: str) -> str:
        # simple masking
        return Prompt.ask(prompt, password=True)

    def ok(self, message: str) -> None:
        self.console.print(f"[green]✔ {message}[/green]")

    def warn(self, message: str) -> None:
        self.console.print(f"[yellow]⚠ {message}[/yellow]")

    def error(self, message: str) -> None:
        self.console.print(f"[red]✖ {message}[/red]")

    def pause(self) -> None:
        Prompt.ask("Press Enter to continue", default="")

    # ---------- tabular helpers ----------

    def table(self, title: str, headers: List[str], rows: Iterable[Iterable[str]]):
        table = Table(title=title, show_lines=True)
        for h in headers:
            table.add_column(h)
        for row in rows:
            table.add_row(*[str(x) for x in row])
        self.console.print(table)
