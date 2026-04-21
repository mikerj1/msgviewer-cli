from __future__ import annotations

from email import message_from_string
from email.policy import default as default_policy

from msgviewer.parser import ParsedMsg
from msgviewer.render_raw import render


def test_output_is_parseable_as_email(parsed_msg: ParsedMsg) -> None:
    text = render(parsed_msg)
    em = message_from_string(text, policy=default_policy)
    assert em is not None


def test_round_tripped_subject(parsed_msg: ParsedMsg) -> None:
    text = render(parsed_msg)
    em = message_from_string(text, policy=default_policy)
    assert em["Subject"] == parsed_msg.subject


def test_contains_mime_version(parsed_msg: ParsedMsg) -> None:
    text = render(parsed_msg)
    assert "MIME-Version: 1.0" in text


def test_headers_body_separated_by_blank_line(parsed_msg: ParsedMsg) -> None:
    text = render(parsed_msg)
    assert "\n\n" in text
    header_block, _, rest = text.partition("\n\n")
    assert "Subject:" in header_block
    assert rest  # body / MIME parts follow


def test_attachments_present_as_mime_parts(parsed_msg: ParsedMsg) -> None:
    text = render(parsed_msg)
    for att in parsed_msg.attachments:
        assert f'filename="{att.name}"' in text
    em = message_from_string(text, policy=default_policy)
    attached_filenames = {
        part.get_filename()
        for part in em.iter_attachments()
        if part.get_filename()
    }
    assert attached_filenames == {a.name for a in parsed_msg.attachments}


def test_message_id_preserved(parsed_msg: ParsedMsg) -> None:
    text = render(parsed_msg)
    assert parsed_msg.message_id in text
