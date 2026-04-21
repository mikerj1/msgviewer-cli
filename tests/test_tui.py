from __future__ import annotations

import pytest

from msgviewer.parser import ParsedMsg
from msgviewer.tui import MsgViewerApp
from msgviewer.tui.screens import AttachmentsScreen, HelpScreen
from msgviewer.tui.widgets import BodyView, HeaderPanel


@pytest.mark.asyncio
async def test_app_starts_and_quits(parsed_msg: ParsedMsg) -> None:
    app = MsgViewerApp(parsed_msg, filename="fixture.msg")
    async with app.run_test() as pilot:
        await pilot.pause()
        assert app.sub_title == "fixture.msg"
        header = app.query_one(HeaderPanel)
        assert "FW: R&D" in str(header.current_text)
        await pilot.press("q")


@pytest.mark.asyncio
async def test_toggle_raw_readable(parsed_msg: ParsedMsg) -> None:
    app = MsgViewerApp(parsed_msg)
    async with app.run_test() as pilot:
        await pilot.pause()
        body = app.query_one(BodyView)
        assert body.mode == "readable"
        await pilot.press("r")
        await pilot.pause()
        assert body.mode == "raw"
        await pilot.press("r")
        await pilot.pause()
        assert body.mode == "readable"


@pytest.mark.asyncio
async def test_attachments_modal(parsed_msg: ParsedMsg) -> None:
    app = MsgViewerApp(parsed_msg)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("a")
        await pilot.pause()
        assert isinstance(app.screen, AttachmentsScreen)
        await pilot.press("escape")
        await pilot.pause()
        assert not isinstance(app.screen, AttachmentsScreen)


@pytest.mark.asyncio
async def test_help_screen(parsed_msg: ParsedMsg) -> None:
    app = MsgViewerApp(parsed_msg)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("question_mark")
        await pilot.pause()
        assert isinstance(app.screen, HelpScreen)
        await pilot.press("escape")
        await pilot.pause()
        assert not isinstance(app.screen, HelpScreen)


@pytest.mark.asyncio
async def test_headers_toggle(parsed_msg: ParsedMsg) -> None:
    app = MsgViewerApp(parsed_msg)
    async with app.run_test() as pilot:
        await pilot.pause()
        header = app.query_one(HeaderPanel)
        before = str(header.current_text)
        await pilot.press("h")
        await pilot.pause()
        after = str(header.current_text)
        assert before != after


@pytest.mark.asyncio
async def test_save_attachment(parsed_msg: ParsedMsg, tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    app = MsgViewerApp(parsed_msg)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("a")
        await pilot.pause()
        await pilot.press("enter")
        await pilot.pause()
    saved = list(tmp_path.iterdir())
    assert len(saved) == 1
    assert saved[0].name == parsed_msg.attachments[0].name
    assert saved[0].read_bytes() == parsed_msg.attachments[0].data
