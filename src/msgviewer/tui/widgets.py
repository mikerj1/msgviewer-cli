from __future__ import annotations

import re

from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.message import Message
from textual.widget import Widget
from textual.widgets import Input, Static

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
        self._search_matches: list[int] = []
        self._search_idx: int = 0

    def _current_text(self) -> str:
        return self._readable if self._mode == "readable" else self._raw

    def _plain_text(self) -> str:
        return re.sub(r"\[/?[^\[\]]+\]", "", self._current_text())

    @property
    def mode(self) -> str:
        return self._mode

    @property
    def has_search(self) -> bool:
        return bool(self._search_matches)

    def compose(self) -> ComposeResult:
        yield self._content

    def toggle_mode(self) -> None:
        self._mode = "raw" if self._mode == "readable" else "readable"
        self._content.update(self._current_text())
        self.scroll_home(animate=False)
        self.clear_search()

    def scroll_to_top(self) -> None:
        self.scroll_home(animate=False)

    def scroll_to_bottom(self) -> None:
        self.scroll_end(animate=False)

    def begin_search(self, pattern: str, direction: str = "forward") -> tuple[int, int]:
        """Find all lines matching pattern. Returns (1-indexed current, total)."""
        self._search_matches = []
        self._search_idx = 0
        if not pattern:
            return (0, 0)
        try:
            regex = re.compile(pattern, re.IGNORECASE)
        except re.error:
            return (0, 0)
        for i, line in enumerate(self._plain_text().splitlines()):
            if regex.search(line):
                self._search_matches.append(i)
        if not self._search_matches:
            return (0, 0)
        self._search_idx = len(self._search_matches) - 1 if direction == "backward" else 0
        self._scroll_to_match()
        return (self._search_idx + 1, len(self._search_matches))

    def search_next(self) -> tuple[int, int]:
        if not self._search_matches:
            return (0, 0)
        self._search_idx = (self._search_idx + 1) % len(self._search_matches)
        self._scroll_to_match()
        return (self._search_idx + 1, len(self._search_matches))

    def search_prev(self) -> tuple[int, int]:
        if not self._search_matches:
            return (0, 0)
        self._search_idx = (self._search_idx - 1) % len(self._search_matches)
        self._scroll_to_match()
        return (self._search_idx + 1, len(self._search_matches))

    def clear_search(self) -> None:
        self._search_matches = []
        self._search_idx = 0

    def _scroll_to_match(self) -> None:
        if not self._search_matches:
            return
        line = self._search_matches[self._search_idx]
        self.scroll_to(y=line, animate=False)


class SearchBar(Widget):
    """Inline vi-style search bar shown at the bottom of the viewport."""

    class Submitted(Message):
        def __init__(self, pattern: str, direction: str) -> None:
            super().__init__()
            self.pattern = pattern
            self.direction = direction

    DEFAULT_CSS = """
    SearchBar {
        height: 1;
        display: none;
        layout: horizontal;
        background: $surface;
    }
    SearchBar #search-prefix {
        width: auto;
        padding: 0;
        color: $text;
    }
    SearchBar #search-input {
        width: 1fr;
        height: 1;
        background: $surface;
        color: $text;
    }
    SearchBar #search-status {
        width: auto;
        padding: 0 1;
        color: $text-muted;
    }
    """

    def __init__(self) -> None:
        super().__init__(id="search-bar")
        self._direction = "forward"

    def compose(self) -> ComposeResult:
        yield Static("/", id="search-prefix")
        inp = Input(id="search-input")
        inp.add_class("-textual-compact")
        yield inp
        yield Static("", id="search-status")

    def activate(self, direction: str = "forward") -> None:
        self._direction = direction
        self.query_one("#search-prefix", Static).update(
            "/" if direction == "forward" else "?"
        )
        inp = self.query_one("#search-input", Input)
        inp.value = ""
        self.query_one("#search-status", Static).update("")
        self.display = True
        inp.focus()

    def deactivate(self) -> None:
        self.display = False

    def set_status(self, text: str) -> None:
        self.query_one("#search-status", Static).update(text)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        event.stop()
        self.post_message(SearchBar.Submitted(event.value, self._direction))
