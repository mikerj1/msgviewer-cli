from __future__ import annotations

from dataclasses import replace

from rich.text import Text

from msgviewer.parser import Attachment, ParsedMsg
from msgviewer.render_readable import (
    render,
    render_attachments,
    render_headers_only,
)


def test_contains_subject_label(parsed_msg: ParsedMsg) -> None:
    out = render(parsed_msg)
    assert "Subject:" in out
    assert parsed_msg.subject in out


def test_attachments_footer(parsed_msg: ParsedMsg) -> None:
    out = render(parsed_msg)
    assert "Attachments (3)" in out
    for att in parsed_msg.attachments:
        assert att.name in out


def test_html_body_stripped_of_tags(parsed_msg: ParsedMsg) -> None:
    html = "<html><body><div>Hello <b>world</b></div><script>x()</script></body></html>"
    stub = replace(parsed_msg, body_plain=None, body_html=html)
    out = render(stub)
    for tag in ("<html", "<div", "<script", "<body"):
        assert tag not in out
    assert "Hello" in out
    assert "world" in out


def test_rich_style_is_valid_markup(parsed_msg: ParsedMsg) -> None:
    out = render(parsed_msg, style="rich")
    Text.from_markup(out)
    assert "[bold cyan]" in out


def test_headers_only_renderer(parsed_msg: ParsedMsg) -> None:
    out = render_headers_only(parsed_msg)
    assert "Subject:" in out
    assert "Attachments" not in out


def test_attachments_renderer(parsed_msg: ParsedMsg) -> None:
    out = render_attachments(parsed_msg)
    assert "Attachments (3)" in out
    for att in parsed_msg.attachments:
        assert att.name in out


def test_attachments_renderer_empty() -> None:
    empty = ParsedMsg(subject="empty", attachments=[])
    out = render_attachments(empty)
    assert "No attachments" in out


def test_body_placeholder_when_no_body(parsed_msg: ParsedMsg) -> None:
    out = render(parsed_msg)
    assert "(no body)" in out


def test_human_readable_sizes(parsed_msg: ParsedMsg) -> None:
    out = render_attachments(parsed_msg)
    assert "KB" in out
