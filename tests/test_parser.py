from __future__ import annotations

from datetime import datetime
from pathlib import Path

from msgviewer.parser import Attachment, ParsedMsg, parse


EXPECTED_ATTACHMENTS = {
    "image001.png",
    "MPS US PL 202212.xlsx",
    "2023 Budget Template_MV MAM 12 03.xlsx",
}


def test_parses_fixture(parsed_msg: ParsedMsg) -> None:
    assert isinstance(parsed_msg, ParsedMsg)


def test_subject_is_cleaned(parsed_msg: ParsedMsg) -> None:
    assert parsed_msg.subject == "FW: R&D"
    assert "\x00" not in parsed_msg.subject


def test_date_is_datetime(parsed_msg: ParsedMsg) -> None:
    assert parsed_msg.date is not None
    assert isinstance(parsed_msg.date, datetime)
    assert parsed_msg.date.year == 2023


def test_message_id_present(parsed_msg: ParsedMsg) -> None:
    assert parsed_msg.message_id is not None
    assert parsed_msg.message_id.startswith("<")
    assert parsed_msg.message_id.endswith(">")
    assert "\x00" not in parsed_msg.message_id


def test_attachments_parsed(parsed_msg: ParsedMsg) -> None:
    assert len(parsed_msg.attachments) == 3
    names = {a.name for a in parsed_msg.attachments}
    assert names == EXPECTED_ATTACHMENTS
    for att in parsed_msg.attachments:
        assert isinstance(att, Attachment)
        assert att.size > 0
        assert isinstance(att.data, bytes)
        assert len(att.data) == att.size


def test_parse_accepts_bytes_stream(msg_fixture: Path) -> None:
    import io
    parsed = parse(io.BytesIO(msg_fixture.read_bytes()))
    assert parsed.subject == "FW: R&D"
    assert len(parsed.attachments) == 3


def test_parse_accepts_string_path(msg_fixture: Path) -> None:
    parsed = parse(str(msg_fixture))
    assert parsed.subject == "FW: R&D"


def test_empty_fields_are_none(parsed_msg: ParsedMsg) -> None:
    assert parsed_msg.body_plain is None
    assert parsed_msg.body_html is None
