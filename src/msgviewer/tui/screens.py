from __future__ import annotations

from pathlib import Path

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import DataTable, Static

from ..parser import ParsedMsg
from ..render_readable import _human_size


class AttachmentsScreen(ModalScreen[str | None]):
    """Modal listing attachments. Enter saves selected attachment to cwd."""

    BINDINGS = [
        Binding("escape", "dismiss_screen", "Close"),
        Binding("q", "dismiss_screen", "Close"),
    ]

    DEFAULT_CSS = """
    AttachmentsScreen {
        align: center middle;
    }
    AttachmentsScreen > Vertical {
        width: 90%;
        height: 80%;
        background: $panel;
        border: thick $primary;
        padding: 1 2;
    }
    AttachmentsScreen #att-title {
        height: auto;
        padding-bottom: 1;
    }
    AttachmentsScreen #att-status {
        height: auto;
        padding-top: 1;
        color: $text-muted;
    }
    """

    def __init__(self, msg: ParsedMsg) -> None:
        super().__init__()
        self._msg = msg

    def compose(self) -> ComposeResult:
        with Vertical():
            yield Static(
                f"[bold]Attachments ({len(self._msg.attachments)})[/bold]   "
                "[dim]Enter to save selected, Esc to close[/dim]",
                id="att-title",
            )
            table = DataTable(id="att-table", cursor_type="row")
            table.add_columns("#", "Name", "Size", "Type")
            for i, att in enumerate(self._msg.attachments, start=1):
                table.add_row(
                    str(i),
                    att.name,
                    _human_size(att.size),
                    att.mime_type or "application/octet-stream",
                )
            yield table
            yield Static("", id="att-status")

    def on_mount(self) -> None:
        table = self.query_one("#att-table", DataTable)
        if table.row_count:
            table.focus()

    def action_dismiss_screen(self) -> None:
        self.dismiss(None)

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        self._save(event.cursor_row)

    def _save(self, idx: int | None) -> None:
        if not self._msg.attachments:
            return
        if idx is None or idx < 0 or idx >= len(self._msg.attachments):
            return
        att = self._msg.attachments[idx]
        target = Path.cwd() / att.name
        counter = 1
        while target.exists():
            target = Path.cwd() / f"{att.name}.{counter}"
            counter += 1
        target.write_bytes(att.data)
        status = self.query_one("#att-status", Static)
        status.update(f"[green]Saved:[/green] {target}")


class HelpScreen(ModalScreen[None]):
    """Static keybindings reference."""

    BINDINGS = [
        Binding("escape", "dismiss_screen", "Close"),
        Binding("q", "dismiss_screen", "Close"),
        Binding("question_mark", "dismiss_screen", "Close"),
    ]

    DEFAULT_CSS = """
    HelpScreen {
        align: center middle;
    }
    HelpScreen > Vertical {
        width: 60;
        height: auto;
        background: $panel;
        border: thick $primary;
        padding: 1 2;
    }
    """

    HELP_TEXT = """[bold]msgviewer keybindings[/bold]

  [cyan]q[/cyan]            Quit
  [cyan]Esc[/cyan]          Quit / dismiss search
  [cyan]j, ↓[/cyan]         Scroll down
  [cyan]k, ↑[/cyan]         Scroll up
  [cyan]space, PgDn[/cyan]  Page down
  [cyan]b, PgUp[/cyan]      Page up
  [cyan]g[/cyan]            Top of body
  [cyan]G[/cyan]            Bottom of body
  [cyan]r[/cyan]            Toggle raw / readable
  [cyan]h[/cyan]            Toggle collapsed headers
  [cyan]a[/cyan]            Attachments list
  [cyan]/[/cyan]            Forward search
  [cyan]?[/cyan]            Reverse search
  [cyan]n[/cyan]            Next match
  [cyan]N[/cyan]            Previous match
  [cyan]F1[/cyan]           This help
"""

    def compose(self) -> ComposeResult:
        with Vertical():
            yield Static(self.HELP_TEXT, id="help-body")

    def action_dismiss_screen(self) -> None:
        self.dismiss(None)
