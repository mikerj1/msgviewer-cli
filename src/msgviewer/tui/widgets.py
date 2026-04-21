from __future__ import annotations

from textual.containers import VerticalScroll
from textual.widgets import Static

from ..parser import ParsedMsg
from ..render_readable import _header_lines


class HeaderPanel(Static):
    """Static header block; supports collapsed (1-line) and expanded modes."""

    DEFAULT_CSS = """
    HeaderPanel {
        height: auto;
        padding: 0 1;
        background: $panel;
        border-bottom: heavy $primary;
    }
    """

    def __init__(self, msg: ParsedMsg) -> None:
        super().__init__(id="header-panel")
        self._msg = msg
        self._collapsed = False
        self._current_text = ""
        self._refresh()

    @property
    def current_text(self) -> str:
        return self._current_text

    def toggle(self) -> None:
        self._collapsed = not self._collapsed
        self._refresh()

    def _refresh(self) -> None:
        if self._collapsed:
            subject = self._msg.subject or "(no subject)"
            sender = self._msg.sender or "(unknown sender)"
            text = f"[bold cyan]Subject:[/bold cyan] {subject}   [dim]({sender})[/dim]"
        else:
            width = max(40, (self.size.width or 100) - 2)
            lines = _header_lines(self._msg, width=width, style="rich")
            text = "\n".join(lines) if lines else "[dim](no headers)[/dim]"
        self._current_text = text
        self.update(text)

    def on_resize(self) -> None:
        self._refresh()


class BodyView(VerticalScroll):
    """Scrollable body pane that swaps between readable and raw text."""

    DEFAULT_CSS = """
    BodyView {
        padding: 1 2;
    }
    BodyView > Static {
        width: 100%;
    }
    """

    def __init__(
        self,
        readable_text: str,
        raw_text: str,
        initial_mode: str = "readable",
    ) -> None:
        super().__init__(id="body-view")
        self._readable = readable_text
        self._raw = raw_text
        self._mode = initial_mode
        self._content = Static(self._current_text(), id="body-content")

    def _current_text(self) -> str:
        return self._readable if self._mode == "readable" else self._raw

    @property
    def mode(self) -> str:
        return self._mode

    def compose(self):
        yield self._content

    def toggle_mode(self) -> None:
        self._mode = "raw" if self._mode == "readable" else "readable"
        self._content.update(self._current_text())
        self.scroll_home(animate=False)

    def scroll_to_top(self) -> None:
        self.scroll_home(animate=False)

    def scroll_to_bottom(self) -> None:
        self.scroll_end(animate=False)
