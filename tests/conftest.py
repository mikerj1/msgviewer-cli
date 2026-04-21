from __future__ import annotations

from pathlib import Path

import pytest

from msgviewer.parser import ParsedMsg, parse


FIXTURE_NAME = "USKISP0441_00117472.msg"


@pytest.fixture(scope="session")
def fixtures_dir() -> Path:
    return Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session")
def msg_fixture(fixtures_dir: Path) -> Path:
    path = fixtures_dir / FIXTURE_NAME
    assert path.exists(), f"fixture missing: {path}"
    return path


@pytest.fixture
def parsed_msg(msg_fixture: Path) -> ParsedMsg:
    return parse(msg_fixture)
