from __future__ import annotations

from email.message import EmailMessage
from email.policy import default as default_policy
from email.utils import format_datetime

from .parser import ParsedMsg


def render(msg: ParsedMsg) -> str:
    """Serialize a ParsedMsg as RFC 5322 text (what a .eml looks like)."""
    em = EmailMessage(policy=default_policy)

    if msg.sender:
        em["From"] = msg.sender
    if msg.to:
        em["To"] = msg.to
    if msg.cc:
        em["Cc"] = msg.cc
    if msg.bcc:
        em["Bcc"] = msg.bcc
    if msg.subject:
        em["Subject"] = msg.subject
    if msg.date:
        em["Date"] = format_datetime(msg.date)
    if msg.message_id:
        em["Message-ID"] = msg.message_id

    for key, value in msg.extra_headers.items():
        if key.lower() in {
            "from", "to", "cc", "bcc", "subject", "date",
            "message-id", "mime-version", "content-type",
            "content-transfer-encoding",
        }:
            continue
        try:
            em[key] = value
        except Exception:
            continue

    body_plain = msg.body_plain or ""
    if msg.body_html and not msg.body_plain:
        em.set_content(body_plain or " ")
        em.add_alternative(msg.body_html, subtype="html")
    elif msg.body_html:
        em.set_content(body_plain)
        em.add_alternative(msg.body_html, subtype="html")
    else:
        em.set_content(body_plain or " ")

    for att in msg.attachments:
        maintype, _, subtype = (att.mime_type or "application/octet-stream").partition("/")
        if not subtype:
            subtype = "octet-stream"
        try:
            em.add_attachment(
                att.data,
                maintype=maintype,
                subtype=subtype,
                filename=att.name,
            )
        except Exception:
            em.add_attachment(
                att.data,
                maintype="application",
                subtype="octet-stream",
                filename=att.name,
            )

    return em.as_string()
