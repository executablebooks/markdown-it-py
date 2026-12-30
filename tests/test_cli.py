from contextlib import redirect_stdout
import errno
import io
import os
import pathlib
import subprocess
import sys
import tempfile
from unittest.mock import patch

import pytest

from markdown_it import MarkdownIt
from markdown_it.cli import parse


def test_parse():
    with tempfile.TemporaryDirectory() as tempdir:
        path = pathlib.Path(tempdir).joinpath("test.md")
        path.write_text("a b c")
        assert parse.main([str(path)]) == 0


def test_parse_fail():
    with pytest.raises(SystemExit) as exc_info:
        parse.main(["/tmp/nonexistant_path/for_cli_test.md"])
    assert exc_info.value.code == 1


def test_non_utf8():
    with tempfile.TemporaryDirectory() as tempdir:
        path = pathlib.Path(tempdir).joinpath("test.md")
        path.write_bytes(b"\x80abc")
        assert parse.main([str(path)]) == 0


def test_print_heading():
    with patch("builtins.print") as patched:
        parse.print_heading()
    patched.assert_called()


EOF_PLATFORMS = [
    ("win32", "Ctrl-Z then Enter"),
    ("linux", "Ctrl-D"),
    ("darwin", "Ctrl-D"),
    ("cygwin", "Ctrl-D"),
]


@pytest.mark.parametrize(("platform", "keys"), EOF_PLATFORMS)
def test_print_heading_eof_keys(platform, keys, monkeypatch, capsys):
    """The interactive heading names the EOF keys of the platform (#53).

    Ctrl-D does not end input on the Windows console; Ctrl-Z then Enter does.
    """
    monkeypatch.setattr(sys, "platform", platform)
    parse.print_heading()
    assert capsys.readouterr().out == (
        f"{parse.version_str} (interactive)\n"
        f"Type {keys} to complete input, or Ctrl-C to exit.\n"
    )


@pytest.mark.parametrize(("platform", "keys"), EOF_PLATFORMS)
def test_help_eof_keys(platform, keys, monkeypatch, capsys):
    """The ``-h`` epilog shows the same interactive heading as the platform."""
    monkeypatch.setattr(sys, "platform", platform)
    with pytest.raises(SystemExit) as exc_info:
        parse.main(["-h"])
    assert exc_info.value.code == 0
    out = capsys.readouterr().out
    assert f"  Type {keys} to complete input, or Ctrl-C to exit.\n" in out
    assert out.count("to complete input") == 1


def test_interactive():
    def mock_input(prompt):
        raise KeyboardInterrupt

    with patch("builtins.print") as patched, patch("builtins.input", mock_input):
        parse.interactive()
    patched.assert_called()


def test_main_no_args_is_interactive():
    with patch("markdown_it.cli.parse.interactive") as mock_interactive:
        assert parse.main([]) == 0
    mock_interactive.assert_called_once()


def test_parse_output():
    with tempfile.TemporaryDirectory() as tempdir:
        path = pathlib.Path(tempdir).joinpath("test.md")
        path.write_text("# a b c")
        string_io = io.StringIO()
        with redirect_stdout(string_io):
            assert parse.main([str(path)]) == 0
        assert string_io.getvalue() == "<h1>a b c</h1>\n"


def test_stdin():
    with patch("sys.stdin", io.StringIO("# a b c")):
        string_io = io.StringIO()
        with redirect_stdout(string_io):
            assert parse.main(["--stdin"]) == 0
        assert string_io.getvalue() == "<h1>a b c</h1>\n"


def _redirected(encoding: str, data: bytes = b"") -> io.TextIOWrapper:
    """A standard stream redirected to a file or pipe, e.g. cp1252 on Windows."""
    return io.TextIOWrapper(
        io.BytesIO(data), encoding=encoding, newline="\n", write_through=True
    )


def _written(stream: io.TextIOWrapper) -> bytes:
    """The bytes written to a stream made by `_redirected`."""
    buffer = stream.buffer
    assert isinstance(buffer, io.BytesIO)
    return buffer.getvalue()


def test_redirected_stdout_gets_utf8(tmp_path, monkeypatch):
    monkeypatch.delenv("PYTHONIOENCODING", raising=False)
    path = tmp_path / "test.md"
    path.write_text("# ʤ ✓", encoding="utf8")
    stdout = _redirected("cp1252")
    monkeypatch.setattr(sys, "stdout", stdout)
    assert parse.main([str(path)]) == 0
    assert _written(stdout).decode("utf8") == "<h1>ʤ ✓</h1>\n"


def test_redirected_stdin_is_read_as_utf8(monkeypatch):
    monkeypatch.delenv("PYTHONIOENCODING", raising=False)
    monkeypatch.setattr(sys, "stdin", _redirected("cp1252", "# Łódź".encode()))
    stdout = _redirected("cp1252")
    monkeypatch.setattr(sys, "stdout", stdout)
    assert parse.main(["--stdin"]) == 0
    assert _written(stdout).decode("utf8") == "<h1>Łódź</h1>\n"


def test_redirected_stdin_ignores_undecodable_bytes(monkeypatch):
    monkeypatch.delenv("PYTHONIOENCODING", raising=False)
    monkeypatch.setattr(sys, "stdin", _redirected("cp1252", b"\x80abc"))
    stdout = _redirected("cp1252")
    monkeypatch.setattr(sys, "stdout", stdout)
    assert parse.main(["--stdin"]) == 0
    assert _written(stdout) == b"<p>abc</p>\n"


def test_redirected_stdout_keeps_pythonioencoding(tmp_path, monkeypatch):
    monkeypatch.setenv("PYTHONIOENCODING", "utf-16")
    path = tmp_path / "test.md"
    path.write_text("# a", encoding="utf8")
    stdout = _redirected("utf-16")
    monkeypatch.setattr(sys, "stdout", stdout)
    assert parse.main([str(path)]) == 0
    assert _written(stdout).decode("utf-16") == "<h1>a</h1>\n"


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        pytest.param(
            "\ufeff# title\n\nkeep\ufeffthis",
            "<h1>title</h1>\n<p>keep\ufeffthis</p>\n",
            id="one-bom",
        ),
        # only a single leading mark is dropped
        pytest.param("\ufeff\ufeff# t", "<p>\ufeff# t</p>\n", id="two-boms"),
    ],
)
@pytest.mark.parametrize("route", ["file", "stdin"])
def test_leading_utf8_bom(route, source, expected, tmp_path, capsys):
    if route == "file":
        path = tmp_path / "note.md"
        path.write_bytes(source.encode("utf-8"))
        assert parse.main([str(path)]) == 0
    else:
        with patch("sys.stdin", io.StringIO(source)):
            assert parse.main(["--stdin"]) == 0
    assert capsys.readouterr().out == expected


def test_redirected_stdin_strips_a_leading_bom(monkeypatch):
    """The mark is stripped even when stdin was opened in another encoding."""
    monkeypatch.delenv("PYTHONIOENCODING", raising=False)
    monkeypatch.setattr(sys, "stdin", _redirected("cp1252", b"\xef\xbb\xbf# title"))
    stdout = _redirected("cp1252")
    monkeypatch.setattr(sys, "stdout", stdout)
    assert parse.main(["--stdin"]) == 0
    assert _written(stdout) == b"<h1>title</h1>\n"


def test_multiple_files():
    with tempfile.TemporaryDirectory() as tempdir:
        path1 = pathlib.Path(tempdir).joinpath("test1.md")
        path1.write_text("# file 1")
        path2 = pathlib.Path(tempdir).joinpath("test2.md")
        path2.write_text("* file 2")
        string_io = io.StringIO()
        with redirect_stdout(string_io):
            assert parse.main([str(path1), str(path2)]) == 0
        assert string_io.getvalue() == "<h1>file 1</h1>\n<ul>\n<li>file 2</li>\n</ul>\n"


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX pipe semantics")
@pytest.mark.parametrize("size", [1, 10_000])
@pytest.mark.parametrize("route", ["file", "stdin"])
def test_broken_pipe(route, size, tmp_path):
    """A closed stdout ends the CLI quietly, whether or not output was buffered."""
    path = tmp_path / "note.md"
    path.write_text("# title\n\n" * size)
    args = [str(path)] if route == "file" else ["--stdin"]
    read_end, write_end = os.pipe()
    os.close(read_end)
    with path.open("rb") as stdin, os.fdopen(write_end, "wb") as stdout:
        result = subprocess.run(
            [sys.executable, "-m", "markdown_it.cli.parse", *args],
            stdin=stdin,
            stdout=stdout,
            stderr=subprocess.PIPE,
        )
    assert (result.returncode, result.stderr) == (0, b"")


@pytest.mark.parametrize(("platform", "quiet"), [("win32", True), ("linux", False)])
def test_windows_broken_pipe(platform, quiet, tmp_path):
    """Windows can report a closed pipe as EINVAL, which elsewhere is a real error."""
    path = tmp_path / "note.md"
    path.write_text("# title")
    with (
        tempfile.TemporaryFile("w") as stdout,
        patch.object(sys, "platform", platform),
        patch.object(sys, "stdout", stdout),
        patch("builtins.print", side_effect=OSError(errno.EINVAL, "Invalid argument")),
        pytest.raises(SystemExit if quiet else OSError) as exc_info,
    ):
        parse.main([str(path)])
    if quiet:
        assert exc_info.match("^0$")


def test_interactive_render():
    # Simulate user typing '# hello', pressing Ctrl-D (renders), then Ctrl-C (exits)
    # This is needed to break the infinite loop in interactive mode on EOF.
    mock_input = patch(
        "builtins.input", side_effect=["# hello", EOFError, KeyboardInterrupt]
    )
    string_io = io.StringIO()
    with redirect_stdout(string_io), mock_input:
        parse.interactive()

    output = string_io.getvalue()
    assert "markdown-it-py" in output  # from print_heading
    # The rendered output is prefixed by a newline
    assert "\n<h1>hello</h1>\n" in output
    assert "Exiting" in output


def test_interactive_hard_line_break():
    """Interactive input lines are joined as typed, see issue #172."""
    # Simulate user typing 'foo\\' then 'bar', Ctrl-D (renders), then Ctrl-C (exits)
    mock_input = patch(
        "builtins.input", side_effect=["foo\\", "bar", EOFError, KeyboardInterrupt]
    )
    string_io = io.StringIO()
    with redirect_stdout(string_io), mock_input:
        parse.interactive()

    # a single paragraph with a hard break, not two paragraphs
    assert "\n<p>foo<br />\nbar</p>\n" in string_io.getvalue()


@pytest.mark.parametrize("route", ["files", "stdin", "interactive"])
@pytest.mark.parametrize("enable_tables", [False, True])
def test_tables(route, enable_tables, tmp_path, capsys, monkeypatch):
    """Table parsing is opt-in on every CLI route, preserving HTML settings."""
    monkeypatch.setattr(sys, "platform", "linux")  # fixes the interactive heading
    source = "a | b\n--- | ---\n1 | 2\n\n<em>raw</em> ~~plain~~\n"
    expected = (
        "<table>\n<thead>\n<tr>\n<th>a</th>\n<th>b</th>\n</tr>\n</thead>\n"
        "<tbody>\n<tr>\n<td>1</td>\n<td>2</td>\n</tr>\n</tbody>\n</table>\n"
        if enable_tables
        else "<p>a | b\n--- | ---\n1 | 2</p>\n"
    ) + "<p><em>raw</em> ~~plain~~</p>\n"
    args = ["--enable-tables"] if enable_tables else []
    if route == "files":
        paths = [tmp_path / "first.md", tmp_path / "second.md"]
        for path in paths:
            path.write_text(source, encoding="utf8")
        assert parse.main([*args, *map(str, paths)]) == 0
        expected *= 2
    elif route == "stdin":
        with patch("sys.stdin", io.StringIO(source)):
            assert parse.main([*args, "--stdin"]) == 0
    else:
        inputs = [*source.splitlines(), EOFError] * 2 + [KeyboardInterrupt]
        with patch("builtins.input", side_effect=inputs):
            assert parse.main(args) == 0
        expected = (
            f"{parse.version_str} (interactive)\n"
            "Type Ctrl-D to complete input, or Ctrl-C to exit.\n"
            + ("\n" + expected) * 2
            + "\nExiting.\n"
        )
    assert capsys.readouterr().out == expected


class FalseyMarkdownIt(MarkdownIt):
    """A configured parser whose truth value does not indicate its availability."""

    def __bool__(self):
        return False


@pytest.mark.parametrize("route", ["stdin", "file", "interactive"])
def test_helpers_preserve_falsey_parser(route, tmp_path, capsys, monkeypatch):
    """CLI helpers use a supplied parser even when it is falsey."""
    monkeypatch.setattr(sys, "platform", "linux")  # fixes the interactive heading
    md = FalseyMarkdownIt().enable("table")
    source = "a | b\n--- | ---\n1 | 2\n"
    expected = (
        "<table>\n<thead>\n<tr>\n<th>a</th>\n<th>b</th>\n</tr>\n</thead>\n"
        "<tbody>\n<tr>\n<td>1</td>\n<td>2</td>\n</tr>\n</tbody>\n</table>\n"
    )
    if route == "stdin":
        with patch("sys.stdin", io.StringIO(source)):
            parse.convert_stdin(md)
    elif route == "file":
        path = tmp_path / "table.md"
        path.write_text(source, encoding="utf8")
        parse.convert_file(str(path), md)
    else:
        inputs = [*source.splitlines(), EOFError, KeyboardInterrupt]
        with patch("builtins.input", side_effect=inputs):
            parse.interactive(md)
        expected = (
            f"{parse.version_str} (interactive)\n"
            "Type Ctrl-D to complete input, or Ctrl-C to exit.\n"
            f"\n{expected}\nExiting.\n"
        )
    assert capsys.readouterr().out == expected
