from __future__ import annotations

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header

from ..parser import ParsedMsg
from ..render_raw import render as render_raw
from ..render_readable import render as render_readable
from .screens import AttachmentsScreen, HelpScreen
from .widgets import BodyView, HeaderPanel


class MsgViewerApp(App[None]):
    """Interactive terminal viewer for a parsed Outlook .msg."""

    TITLE = "msgviewer"

    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("escape", "quit", "Quit", show=False),
        Binding("j", "scroll_down", "Down", show=False),
        Binding("k", "scroll_up", "Up", show=False),
        Binding("down", "scroll_down", "Down", show=False),
        Binding("up", "scroll_up", "Up", show=False),
        Binding("space", "page_down", "PgDn", show=False),
        Binding("pagedown", "page_down", "PgDn", show=False),
        Binding("b", "page_up", "PgUp", show=False),
        Binding("pageup", "page_up", "PgUp", show=False),
        Binding("g", "scroll_top", "Top", show=False),
        Binding("G", "scroll_bottom", "Bottom", show=False),
        Binding("r", "toggle_mode", "Raw/Readable"),
        Binding("h", "toggle_headers", "Headers"),
        Binding("a", "attachments", "Attachments"),
        Binding("question_mark", "help", "Help"),
    ]

    def __init__(self, parsed: ParsedMsg, filename: str | None = None) -> None:
        super().__init__()
        self._parsed = parsed
        self._filename = filename or ""
        self._readable_text = render_readable(parsed, width=120, style="rich")
        self._raw_text = render_raw(parsed)

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield HeaderPanel(self._parsed)
        yield BodyView(self._readable_text, self._raw_text, initial_mode="readable")
        yield Footer()

    def on_mount(self) -> None:
        if self._filename:
            self.sub_title = self._filename

    def _body(self) -> BodyView:
        return self.query_one(BodyView)

    def _headers(self) -> HeaderPanel:
        return self.query_one(HeaderPanel)

    def action_scroll_down(self) -> None:
        self._body().scroll_down(animate=False)

    def action_scroll_up(self) -> None:
        self._body().scroll_up(animate=False)

    def action_page_down(self) -> None:
        self._body().scroll_page_down(animate=False)

    def action_page_up(self) -> None:
        self._body().scroll_page_up(animate=False)

    def action_scroll_top(self) -> None:
        self._body().scroll_to_top()

    def action_scroll_bottom(self) -> None:
        self._body().scroll_to_bottom()

    def action_toggle_mode(self) -> None:
        self._body().toggle_mode()

    def action_toggle_headers(self) -> None:
        self._headers().toggle()

    def action_attachments(self) -> None:
        self.push_screen(AttachmentsScreen(self._parsed))

    def action_help(self) -> None:
        self.push_screen(HelpScreen())
