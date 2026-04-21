from __future__ import annotations

import re
import textwrap
from typing import Literal

import html2text

from .parser import Attachment, ParsedMsg

Style = Literal["plain", "rich"]

_HEADER_LABELS = ("From", "To", "Cc", "Bcc", "Subject", "Date")


def _human_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n} B"


def _html_to_text(html: str) -> str:
    h = html2text.HTML2Text()
    h.body_width = 0
    h.ignore_images = True
    h.ignore_emphasis = False
    return h.handle(html)


def _collapse_blank_lines(text: str) -> str:
    return re.sub(r"\n{3,}", "\n\n", text)


def _header_lines(msg: ParsedMsg, width: int, style: Style) -> list[str]:
    date_str = msg.date.strftime("%Y-%m-%d %H:%M %Z").strip() if msg.date else None
    fields = [
        ("From", msg.sender),
        ("To", msg.to),
        ("Cc", msg.cc),
        ("Bcc", msg.bcc),
        ("Subject", msg.subject),
        ("Date", date_str),
    ]
    fields = [(k, v) for k, v in fields if v]
    label_w = max((len(k) for k, _ in fields), default=0) + 1

    lines: list[str] = []
    for label, value in fields:
        padded = f"{label + ':':<{label_w + 1}}"
        content_width = max(20, width - label_w - 2)
        wrapped = textwrap.wrap(value, width=content_width) or [""]
        first, *rest = wrapped
        if style == "rich":
            lines.append(f"[bold cyan]{padded}[/bold cyan]{first}")
        else:
            lines.append(f"{padded}{first}")
        indent = " " * (label_w + 1)
        for extra in rest:
            lines.append(f"{indent}{extra}")
    return lines


def _attachments_block(attachments: list[Attachment], width: int, style: Style) -> list[str]:
    if not attachments:
        return []
    name_w = max((len(a.name) for a in attachments), default=4)
    name_w = min(name_w, max(20, width - 30))
    size_w = 10
    lines: list[str] = []
    title = f" Attachments ({len(attachments)}) "
    bar = "─" * max(0, (width - len(title)) // 2)
    if style == "rich":
        lines.append(f"[bold]{bar}{title}{bar}[/bold]")
    else:
        lines.append(f"{bar}{title}{bar}")
    for a in attachments:
        name = a.name if len(a.name) <= name_w else a.name[: name_w - 1] + "…"
        size = _human_size(a.size)
        mime = a.mime_type or "application/octet-stream"
        row = f"  {name:<{name_w}}  {size:>{size_w}}  {mime}"
        lines.append(row)
    return lines


def render(msg: ParsedMsg, width: int = 100, style: Style = "plain") -> str:
    """Render a human-friendly view of the message."""
    width = max(40, width)
    header = _header_lines(msg, width, style)

    if msg.body_plain:
        body = msg.body_plain
    elif msg.body_html:
        body = _html_to_text(msg.body_html)
    else:
        body = "(no body)"
    body = _collapse_blank_lines(body.strip())

    separator = "─" * width
    parts: list[str] = []
    parts.extend(header)
    parts.append(separator)
    parts.append(body)
    attachments = _attachments_block(msg.attachments, width, style)
    if attachments:
        parts.append("")
        parts.extend(attachments)
    return "\n".join(parts) + "\n"


def render_headers_only(msg: ParsedMsg, width: int = 100, style: Style = "plain") -> str:
    return "\n".join(_header_lines(msg, width, style)) + "\n"


def render_attachments(msg: ParsedMsg, width: int = 100, style: Style = "plain") -> str:
    if not msg.attachments:
        return "No attachments.\n"
    return "\n".join(_attachments_block(msg.attachments, width, style)) + "\n"
