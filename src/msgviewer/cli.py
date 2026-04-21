from __future__ import annotations

import argparse
import io
import shutil
import sys
from pathlib import Path

from . import __version__
from .parser import ParsedMsg, parse
from .render_raw import render as render_raw
from .render_readable import (
    render as render_readable,
    render_attachments,
    render_headers_only,
)


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="msgviewer",
        description="Interactive viewer for Microsoft Outlook .msg files.",
    )
    p.add_argument(
        "file",
        help="Path to .msg file, or '-' to read from stdin.",
    )
    p.add_argument(
        "--stdout",
        action="store_true",
        help="Print rendered output to stdout and exit (no TUI).",
    )
    fmt = p.add_mutually_exclusive_group()
    fmt.add_argument(
        "--raw",
        action="store_true",
        help="With --stdout: emit RFC 5322 text.",
    )
    fmt.add_argument(
        "--readable",
        action="store_true",
        help="With --stdout: emit readable formatted text (default for --stdout).",
    )
    fmt.add_argument(
        "--headers-only",
        action="store_true",
        help="With --stdout: print only the headers block.",
    )
    fmt.add_argument(
        "--attachments",
        action="store_true",
        help="With --stdout: list attachments and exit.",
    )
    p.add_argument("--version", action="version", version=f"msgviewer {__version__}")
    return p


def _load(source: str) -> ParsedMsg:
    if source == "-":
        data = sys.stdin.buffer.read()
        return parse(io.BytesIO(data))
    path = Path(source)
    if not path.exists():
        raise FileNotFoundError(f"no such file: {source}")
    return parse(path)


def _terminal_width(default: int = 100) -> int:
    try:
        return shutil.get_terminal_size((default, 20)).columns
    except Exception:
        return default


def _render_stdout(msg: ParsedMsg, args: argparse.Namespace) -> str:
    width = _terminal_width()
    if args.raw:
        return render_raw(msg)
    if args.headers_only:
        return render_headers_only(msg, width=width, style="plain")
    if args.attachments:
        return render_attachments(msg, width=width, style="plain")
    return render_readable(msg, width=width, style="plain")


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        msg = _load(args.file)
    except FileNotFoundError as e:
        print(f"msgviewer: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"msgviewer: failed to parse .msg: {e}", file=sys.stderr)
        return 1

    wants_stdout = (
        args.stdout
        or args.raw
        or args.readable
        or args.headers_only
        or args.attachments
        or not sys.stdout.isatty()
    )

    if wants_stdout:
        output = _render_stdout(msg, args)
        sys.stdout.write(output)
        if not output.endswith("\n"):
            sys.stdout.write("\n")
        return 0

    from .tui import MsgViewerApp

    filename = None if args.file == "-" else Path(args.file).name
    app = MsgViewerApp(msg, filename=filename)
    app.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
