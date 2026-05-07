from __future__ import annotations

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header

from ..parser import ParsedMsg
from ..render_raw import render as render_raw
from ..render_readable import render as render_readable
from .screens import AttachmentsScreen, HelpScreen
from .widgets import BodyView, HeaderPanel, SearchBar


class MsgViewerApp(App[None]):
    """Interactive terminal viewer for a parsed Outlook .msg."""

    TITLE = "msgviewer"

    BINDINGS = [
        Binding("q", "maybe_quit", "Quit"),
        Binding("escape", "maybe_quit", "Quit", show=False),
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
        Binding("slash", "search_forward", "Search"),
        Binding("question_mark", "search_backward", "?Search", show=False),
        Binding("n", "search_next", "Next match", show=False),
        Binding("N", "search_prev", "Prev match", show=False),
        Binding("f1", "help", "Help"),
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
        yield SearchBar()
        yield Footer()

    def on_mount(self) -> None:
        if self._filename:
            self.sub_title = self._filename

    def _body(self) -> BodyView:
        return self.query_one(BodyView)

    def _headers(self) -> HeaderPanel:
        return self.query_one(HeaderPanel)

    def _search_bar(self) -> SearchBar:
        return self.query_one(SearchBar)

    def action_maybe_quit(self) -> None:
        sb = self._search_bar()
        if sb.display:
            sb.deactivate()
            self._body().clear_search()
        else:
            self.exit()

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

    def action_search_forward(self) -> None:
        self._search_bar().activate("forward")

    def action_search_backward(self) -> None:
        self._search_bar().activate("backward")

    def on_search_bar_submitted(self, event: SearchBar.Submitted) -> None:
        body = self._body()
        idx, total = body.begin_search(event.pattern, event.direction)
        sb = self._search_bar()
        if total == 0:
            sb.set_status("[red]no matches[/red]")
        else:
            sb.set_status(f"[dim]{idx}/{total}[/dim]")

    def action_search_next(self) -> None:
        body = self._body()
        if not body.has_search:
            return
        idx, total = body.search_next()
        self._search_bar().set_status(f"[dim]{idx}/{total}[/dim]")

    def action_search_prev(self) -> None:
        body = self._body()
        if not body.has_search:
            return
        idx, total = body.search_prev()
        self._search_bar().set_status(f"[dim]{idx}/{total}[/dim]")
