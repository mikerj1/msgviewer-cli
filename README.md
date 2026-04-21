# msgviewer

Interactive terminal viewer for Microsoft Outlook `.msg` files.

Running `msgviewer file.msg` opens a scrollable TUI with headers, body, and attachments — no external pager required. When output is piped elsewhere (`| grep`, redirection, scripts), it automatically falls back to readable plain text so the tool composes cleanly with the rest of your shell.

## Features

- Native TUI with scrolling, search, and modal attachment list — no `less` dependency.
- Two render modes, toggleable at runtime:
  - **Readable** — aligned headers, HTML-stripped body, attachment summary table.
  - **Raw** — RFC 5322 text, the same shape `less` would show for a `.eml`.
- Save attachments to the current directory from inside the viewer.
- Automatic TTY detection: pipes into `grep`/files act like a plain text tool.
- Handles sparse `.msg` files (missing sender/recipients/body) gracefully.

## Install

Requires Python ≥ 3.12 and [uv](https://docs.astral.sh/uv/).

```sh
# From the project directory
uv tool install .
```

This installs `msgviewer` into an isolated, uv-managed environment and places a shim in `~/.local/bin/msgviewer`. If that directory isn't on your `PATH`, run:

```sh
uv tool update-shell
```

Once installed, `msgviewer` works from anywhere — no `uv run`, no activation, independent of the source checkout.

### Upgrading / uninstalling

```sh
uv tool upgrade msgviewer      # after pulling new changes + rebuilding
uv tool uninstall msgviewer
```

## Usage

```sh
msgviewer FILE                       # Interactive TUI
msgviewer --stdout FILE              # Readable plain text to stdout
msgviewer --stdout --raw FILE        # RFC 5322 text (.eml-like)
msgviewer --stdout --headers-only FILE
msgviewer --stdout --attachments FILE
cat file.msg | msgviewer --stdout -  # Read from stdin
```

When stdout is not a terminal, the `--stdout` behavior is assumed automatically:

```sh
msgviewer file.msg | grep -i subject
msgviewer file.msg > file.txt
```

### TUI keybindings

| Key | Action |
|-----|--------|
| `q`, `Esc` | Quit |
| `j`, `↓` | Scroll down |
| `k`, `↑` | Scroll up |
| `space`, `PgDn` | Page down |
| `b`, `PgUp` | Page up |
| `g` / `G` | Top / bottom of body |
| `r` | Toggle raw ↔ readable |
| `h` | Collapse / expand headers |
| `a` | Attachments modal (`Enter` saves to cwd) |
| `?` | Help |

## Development

```sh
git clone <repo> msgviewer-cli
cd msgviewer-cli
uv sync                                     # creates .venv, installs deps
uv run msgviewer tests/fixtures/sample.msg  # run from source
uv run pytest -v --cov=msgviewer            # run tests
```

Tests cover the parser, both renderers, the CLI entry point (including stdin and non-TTY fallback), and the TUI via Textual's headless pilot harness.

## Non-goals

- TNEF / `winmail.dat` decoding.
- S/MIME or PGP body decryption.
- Windows native terminal polish — target is *nix.
