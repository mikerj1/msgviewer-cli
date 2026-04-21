from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def _run(*args: str, stdin: bytes | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "msgviewer", *args],
        capture_output=True,
        input=stdin,
        check=False,
    )


def test_stdout_default_readable(msg_fixture: Path) -> None:
    result = _run("--stdout", str(msg_fixture))
    assert result.returncode == 0
    out = result.stdout.decode()
    assert "Subject:" in out
    assert "FW: R&D" in out


def test_stdout_raw_has_mime_version(msg_fixture: Path) -> None:
    result = _run("--stdout", "--raw", str(msg_fixture))
    assert result.returncode == 0
    assert "MIME-Version: 1.0" in result.stdout.decode()


def test_headers_only_has_no_attachments_footer(msg_fixture: Path) -> None:
    result = _run("--stdout", "--headers-only", str(msg_fixture))
    assert result.returncode == 0
    out = result.stdout.decode()
    assert "Subject:" in out
    assert "Attachments" not in out


def test_attachments_flag_lists_names(msg_fixture: Path) -> None:
    result = _run("--stdout", "--attachments", str(msg_fixture))
    assert result.returncode == 0
    out = result.stdout.decode()
    assert "image001.png" in out
    assert "MPS US PL 202212.xlsx" in out


def test_missing_file_exits_1(tmp_path: Path) -> None:
    missing = tmp_path / "nope.msg"
    result = _run("--stdout", str(missing))
    assert result.returncode == 1
    assert b"msgviewer:" in result.stderr


def test_stdin_mode(msg_fixture: Path) -> None:
    data = msg_fixture.read_bytes()
    from_stdin = _run("--stdout", "-", stdin=data)
    from_file = _run("--stdout", str(msg_fixture))
    assert from_stdin.returncode == 0
    assert from_file.returncode == 0
    # Readable output is deterministic for a given input (no boundary strings).
    assert from_stdin.stdout == from_file.stdout


def test_non_tty_auto_fallback(msg_fixture: Path) -> None:
    # subprocess.run pipes stdout -> stdout.isatty() is False inside the child.
    # Without any flag, cli should still produce readable output instead of trying to launch TUI.
    result = _run(str(msg_fixture))
    assert result.returncode == 0
    assert b"Subject:" in result.stdout
    assert b"FW: R&D" in result.stdout


def test_main_in_process_readable(msg_fixture: Path, capsys) -> None:
    from msgviewer.cli import main

    rc = main(["--stdout", "--readable", str(msg_fixture)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Subject:" in out
    assert "FW: R&D" in out


def test_main_in_process_raw(msg_fixture: Path, capsys) -> None:
    from msgviewer.cli import main

    rc = main(["--stdout", "--raw", str(msg_fixture)])
    assert rc == 0
    assert "MIME-Version: 1.0" in capsys.readouterr().out


def test_main_in_process_headers_only(msg_fixture: Path, capsys) -> None:
    from msgviewer.cli import main

    rc = main(["--stdout", "--headers-only", str(msg_fixture)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Subject:" in out
    assert "Attachments" not in out


def test_main_in_process_attachments(msg_fixture: Path, capsys) -> None:
    from msgviewer.cli import main

    rc = main(["--stdout", "--attachments", str(msg_fixture)])
    assert rc == 0
    assert "image001.png" in capsys.readouterr().out


def test_main_in_process_stdin(msg_fixture: Path, capsys, monkeypatch) -> None:
    import io
    from msgviewer.cli import main

    class FakeStdin:
        def __init__(self, data: bytes) -> None:
            self.buffer = io.BytesIO(data)

    monkeypatch.setattr("sys.stdin", FakeStdin(msg_fixture.read_bytes()))
    rc = main(["--stdout", "-"])
    assert rc == 0
    assert "Subject:" in capsys.readouterr().out


def test_main_in_process_missing(tmp_path: Path, capsys) -> None:
    from msgviewer.cli import main

    rc = main(["--stdout", str(tmp_path / "nope.msg")])
    assert rc == 1
    assert "msgviewer:" in capsys.readouterr().err


def test_main_in_process_parse_error(tmp_path: Path, capsys) -> None:
    from msgviewer.cli import main

    bogus = tmp_path / "bogus.msg"
    bogus.write_bytes(b"not a real compound file")
    rc = main(["--stdout", str(bogus)])
    assert rc == 1
    assert "failed to parse" in capsys.readouterr().err
