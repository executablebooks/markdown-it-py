"""
CLI interface to markdown-it-py

Parse one or more markdown files, convert each to HTML, and print to stdout.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterable, Sequence
import errno
import io
import os
import sys
from typing import TextIO

from markdown_it import __version__
from markdown_it.main import MarkdownIt

version_str = f"markdown-it-py [version {__version__}]"


def _eof_keys() -> str:
    """The keys that end interactive input (send EOF) on this platform."""
    return "Ctrl-Z then Enter" if sys.platform == "win32" else "Ctrl-D"


def main(args: Sequence[str] | None = None) -> int:
    namespace = parse_args(args)
    md = MarkdownIt()
    if namespace.enable_tables:
        md.enable("table")
    if namespace.filenames:
        _use_utf8(sys.stdout)
        convert(namespace.filenames, md)
    elif namespace.stdin:
        # Read standard input like a file: UTF-8, ignoring undecodable bytes.
        _use_utf8(sys.stdin, errors="ignore")
        _use_utf8(sys.stdout)
        convert_stdin(md)
    else:
        interactive(md)
    return 0


def _use_utf8(stream: TextIO, errors: str | None = None) -> None:
    """Use UTF-8 for a redirected or piped standard stream.

    Files are read as UTF-8, but Python uses the locale encoding (e.g. cp1252 on
    Windows) for standard streams that are not a terminal, so
    ``markdown-it doc.md > doc.html`` raised UnicodeEncodeError for characters
    outside it, and ``--stdin`` misread UTF-8 input.
    An encoding set with PYTHONIOENCODING is kept, and a terminal is left as is.
    """
    if (
        os.environ.get("PYTHONIOENCODING")
        or not isinstance(stream, io.TextIOWrapper)
        or stream.isatty()
    ):
        return
    stream.reconfigure(encoding="utf-8", errors=errors or stream.errors)


def convert(filenames: Iterable[str], md: MarkdownIt | None = None) -> None:
    for filename in filenames:
        convert_file(filename, md)


def _print_rendered(rendered: str) -> None:
    """Print rendered Markdown, exiting quietly if stdout is closed."""
    try:
        print(rendered, end="", flush=True)
    except OSError as exc:
        # Windows can report a closed pipe as EINVAL, not as BrokenPipeError
        windows_pipe = sys.platform == "win32" and exc.errno == errno.EINVAL
        if not (isinstance(exc, BrokenPipeError) or windows_pipe):
            raise
        # Python flushes stdout again on exit: send that to devnull, or it fails too
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(0)


def convert_stdin(md: MarkdownIt | None = None) -> None:
    """
    Parse a Markdown file and dump the output to stdout.

    Use the supplied parser, creating a default only when it is None.
    """
    try:
        source = sys.stdin.read().removeprefix("\ufeff")
    except OSError:
        sys.stderr.write("Cannot parse Markdown from the standard input.\n")
        sys.exit(1)
    rendered = (MarkdownIt() if md is None else md).render(source)
    _print_rendered(rendered)


def convert_file(filename: str, md: MarkdownIt | None = None) -> None:
    """
    Parse a Markdown file and dump the output to stdout.

    Use the supplied parser, creating a default only when it is None.
    """
    try:
        with open(filename, encoding="utf-8-sig", errors="ignore") as fin:
            source = fin.read()
    except OSError:
        sys.stderr.write(f'Cannot open file "{filename}".\n')
        sys.exit(1)
    rendered = (MarkdownIt() if md is None else md).render(source)
    _print_rendered(rendered)


def interactive(md: MarkdownIt | None = None) -> None:
    """
    Parse user input, dump to stdout, rinse and repeat.
    Python REPL style.

    Use the supplied parser, creating a default only when it is None.
    """
    md = MarkdownIt() if md is None else md
    print_heading()
    contents = []
    more = False
    while True:
        try:
            prompt, more = ("... ", True) if more else (">>> ", True)
            contents.append(input(prompt) + "\n")
        except EOFError:
            print("\n" + md.render("".join(contents)), end="")
            more = False
            contents = []
        except KeyboardInterrupt:
            print("\nExiting.")
            break


def parse_args(args: Sequence[str] | None) -> argparse.Namespace:
    """Parse input CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Parse one or more markdown files, "
        "convert each to HTML, and print to stdout",
        # NOTE: Remember to update README.md w/ the output of `markdown-it -h`
        epilog=(
            f"""
Interactive:

  $ markdown-it
  markdown-it-py [version {__version__}] (interactive)
  Type {_eof_keys()} to complete input, or Ctrl-C to exit.
  >>> # Example
  ... > markdown *input*
  ...
  <h1>Example</h1>
  <blockquote>
  <p>markdown <em>input</em></p>
  </blockquote>

Batch:

  $ markdown-it README.md README.footer.md > index.html
"""
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-v", "--version", action="version", version=version_str)
    parser.add_argument(
        "--stdin", action="store_true", help="read Markdown from standard input"
    )
    parser.add_argument(
        "--enable-tables", action="store_true", help="enable table parsing"
    )
    parser.add_argument(
        "filenames", nargs="*", help="specify an optional list of files to convert"
    )
    return parser.parse_args(args)


def print_heading() -> None:
    print(f"{version_str} (interactive)")
    print(f"Type {_eof_keys()} to complete input, or Ctrl-C to exit.")


if __name__ == "__main__":
    exit_code = main(sys.argv[1:])
    sys.exit(exit_code)
