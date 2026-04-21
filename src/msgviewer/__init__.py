__version__ = "0.1.0"

from .parser import Attachment, ParsedMsg, parse

__all__ = ["Attachment", "ParsedMsg", "parse", "__version__", "main"]


def main() -> None:
    from .cli import main as cli_main

    raise SystemExit(cli_main())
