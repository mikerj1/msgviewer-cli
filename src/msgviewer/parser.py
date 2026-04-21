from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import BinaryIO

import extract_msg


@dataclass
class Attachment:
    name: str
    size: int
    mime_type: str | None
    data: bytes


@dataclass
class ParsedMsg:
    sender: str | None = None
    to: str | None = None
    cc: str | None = None
    bcc: str | None = None
    subject: str | None = None
    date: datetime | None = None
    message_id: str | None = None
    body_plain: str | None = None
    body_html: str | None = None
    attachments: list[Attachment] = field(default_factory=list)
    extra_headers: dict[str, str] = field(default_factory=dict)


def _clean(value: object) -> str | None:
    if value is None:
        return None
    s = str(value).replace("\x00", "").strip()
    return s or None


def _parse_date(msg: "extract_msg.Message") -> datetime | None:
    for attr in ("date", "receivedTime", "clientSubmitTime", "messageDeliveryTime"):
        v = getattr(msg, attr, None)
        if isinstance(v, datetime):
            return v
    return None


def _extract_headers(msg: "extract_msg.Message") -> dict[str, str]:
    out: dict[str, str] = {}
    header = getattr(msg, "header", None)
    if header is None:
        return out
    try:
        items = header.items()
    except Exception:
        return out
    for key, value in items:
        cleaned = _clean(value)
        if cleaned:
            out[str(key)] = cleaned
    return out


def _load_attachments(msg: "extract_msg.Message") -> list[Attachment]:
    result: list[Attachment] = []
    for att in msg.attachments:
        name = _clean(getattr(att, "longFilename", None)) or _clean(
            getattr(att, "shortFilename", None)
        ) or "attachment"
        data = getattr(att, "data", b"") or b""
        if not isinstance(data, (bytes, bytearray)):
            continue
        mime = _clean(getattr(att, "mimetype", None))
        result.append(
            Attachment(
                name=name,
                size=len(data),
                mime_type=mime,
                data=bytes(data),
            )
        )
    return result


def parse(source: str | Path | bytes | BinaryIO) -> ParsedMsg:
    """Parse a .msg file from a path, raw bytes, or an open binary stream."""
    if isinstance(source, (str, Path)):
        msg = extract_msg.openMsg(str(source))
    else:
        msg = extract_msg.openMsg(source)

    try:
        headers = _extract_headers(msg)
        sender = _clean(msg.sender) or headers.get("From")
        to = _clean(msg.to) or headers.get("To")
        cc = _clean(msg.cc) or headers.get("Cc")
        bcc = _clean(msg.bcc) or headers.get("Bcc")
        subject = _clean(msg.subject) or headers.get("Subject")
        message_id = _clean(msg.messageId) or headers.get("Message-ID") or headers.get("Message-Id")
        body_plain = _clean(msg.body)
        body_html_raw = msg.htmlBody
        if isinstance(body_html_raw, bytes):
            try:
                body_html = body_html_raw.decode("utf-8", errors="replace")
            except Exception:
                body_html = None
        else:
            body_html = _clean(body_html_raw) if body_html_raw else None

        return ParsedMsg(
            sender=sender,
            to=to,
            cc=cc,
            bcc=bcc,
            subject=subject,
            date=_parse_date(msg),
            message_id=message_id,
            body_plain=body_plain,
            body_html=body_html,
            attachments=_load_attachments(msg),
            extra_headers=headers,
        )
    finally:
        try:
            msg.close()
        except Exception:
            pass
