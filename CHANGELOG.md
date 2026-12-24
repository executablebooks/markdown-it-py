# Change Log

## Unreleased

### 🐛 Fixed

* 🐛 Keep the paragraph open after a link reference definition, porting markdown-it 15.2.0 (markdown-it/markdown-it#1228): the next line now stays in the same block quote or list item, and an indented line, an ordered list that does not start at 1 or a lone inline tag is paragraph text there, not a new block. Block rules can read the new `StateBlock.afterReference` flag.

## 4.4.0 - 2026-12-16

This release fixes several parsing paths where crafted input took exponential or quadratic time (security),
fixes an `IndexError` on short quoted input,
moves more parsing rules to markdown-it 15.1.0 and CommonMark 0.31.2,
and adds `Token.require_map()` and the `highlight_verbatim` option.
Some output changes: please read the upgrade notes at the end.
This is the last minor release to support Python 3.10, which reached its end of life in October 2026;
the next minor release will require Python 3.11 or later.
Python 3.15 is now supported.

### 🔒 Security

* 👌 Fix exponential-time matching of HTML tags that hold non-ASCII whitespace (such as a no-break space) between attributes, inline or at the start of an HTML block, when `html` is enabled (as in the default `MarkdownIt()` and the `commonmark` preset): a 171-byte line took about 7 seconds, and two more attributes made it four times slower; it now takes linear time. Whitespace inside a tag is now ASCII space, tab and line endings only, as in markdown-it 15.1.0, in [#513](https://github.com/executablebooks/markdown-it-py/pull/513)
* 👌 Fix quadratic-time scanning of inline HTML comments when `html` is enabled: a line of many `<!--` before a single `-->` (40 KB took about 3 seconds) is now scanned in linear time, with the comment grammar of CommonMark 0.31.2, in [#478](https://github.com/executablebooks/markdown-it-py/pull/478), thanks to [@Shriraj1901](https://github.com/Shriraj1901)
* 👌 Fix quadratic time in the linkify rules, porting markdown-it 15.0.1: text with many scheme-like runs (`a://` repeated, 40 KB took about 7 seconds) and blocks with many `www.` or email links (220 KB took about 14 seconds) are no longer quadratic, in [#485](https://github.com/executablebooks/markdown-it-py/pull/485), thanks to [@affan-arch](https://github.com/affan-arch), with tests from [@sogav21](https://github.com/sogav21) ([#471](https://github.com/executablebooks/markdown-it-py/pull/471)) and [@shashank11yadav](https://github.com/shashank11yadav) ([#493](https://github.com/executablebooks/markdown-it-py/pull/493)). This also fixes a `RuntimeError` on a URL inside a link label, reported by [@ranjeeth12](https://github.com/ranjeeth12) in [#470](https://github.com/executablebooks/markdown-it-py/issues/470), and a URL not linkified after `ſ` or the Kelvin sign, reported by [@shashank11yadav](https://github.com/shashank11yadav) in [#492](https://github.com/executablebooks/markdown-it-py/issues/492). It lands with [#477](https://github.com/executablebooks/markdown-it-py/pull/477), thanks to [@cig13zs](https://github.com/cig13zs) with [@affan-arch](https://github.com/affan-arch), which restores a check lost in the port of the email branch of the core linkify rule
* 👌 Fix quadratic-time smart quotes on blocks with many quotes, when `typographer` and the `smartquotes` rule are enabled (as with MyST-Parser's `smartquotes` extension): a 240 KB paragraph of mismatched quotes took about 11 seconds; it now takes linear time, and, as in markdown-it 14.3.2 / 15.0.2, a block in which more than 1000 opening quotes are open at once keeps its quotes as written, in [#481](https://github.com/executablebooks/markdown-it-py/pull/481), thanks to [@affan-arch](https://github.com/affan-arch)
* 🐛 Fix an `IndexError` in `StateBlock.getLines` on a quoted empty last line with no newline after it (`> - <!--` followed by a line holding only `>`), which a ten-byte input could trigger; such input now renders as in markdown-it 15.1.0, in [#514](https://github.com/executablebooks/markdown-it-py/pull/514), and an unclosed fence in a container now keeps that blank last line in its token map, as markdown-it does, in [#516](https://github.com/executablebooks/markdown-it-py/pull/516)
* ⬆️ The `linkify` extra now requires `linkify-it-py>=2.2.1,<3`: with linkify-it-py 2.1.0 and earlier, matching links in text such as repeated email addresses took about four times longer each time the input doubled, and the floor picks up linkify-it-py's fixes in 2.1.1 (August 2026) and 2.2.1 (December 2026). If you install linkify-it-py yourself, upgrade it too. In [#515](https://github.com/executablebooks/markdown-it-py/pull/515)

### ✨ New

* ✨ Add `Token.require_map()`, which returns the token's source map or raises `ValueError` when it has none, for type checkers that need a `list[int]`, in [#483](https://github.com/executablebooks/markdown-it-py/pull/483), thanks to [@wozhenbang2004](https://github.com/wozhenbang2004); requested by [@adamtheturtle](https://github.com/adamtheturtle) in [#430](https://github.com/executablebooks/markdown-it-py/issues/430)
* ✨ Add the `highlight_verbatim` option: when set, non-empty output from the `highlight` callback (such as Pygments' `<div class="highlight">` block) is used exactly as returned, without the extra `<pre><code>` wrapper; it is off by default, so existing output does not change, in [#488](https://github.com/executablebooks/markdown-it-py/pull/488), thanks to [@Aschenbath](https://github.com/Aschenbath), building on an earlier design by [@cjchanh](https://github.com/cjchanh) ([#419](https://github.com/executablebooks/markdown-it-py/pull/419)); requested by [@andersk](https://github.com/andersk) in [#256](https://github.com/executablebooks/markdown-it-py/issues/256)
* ⬆️ Add support for Python 3.15: the test suite runs on it in CI and the package lists it among the supported versions, in [#517](https://github.com/executablebooks/markdown-it-py/pull/517), thanks to [@Jackenmen](https://github.com/Jackenmen)

### 👌 Improved

* 👌 Skip the newline and NUL substitutions in the `normalize` rule when the input has none to replace, in [#465](https://github.com/executablebooks/markdown-it-py/pull/465), thanks to [@g4lb](https://github.com/g4lb)

### 🐛 Fixed

* 🐛 Keep non-ASCII whitespace (such as U+00A0 and U+3000) at the start and end of headings and paragraphs, where CommonMark strips only spaces and tabs, porting markdown-it 14.2.0, in [#469](https://github.com/executablebooks/markdown-it-py/pull/469), thanks to [@simpleqt](https://github.com/simpleqt)
* 🐛 Fix the CLI failing with `UnicodeEncodeError` or misreading input when its output or input is redirected and the locale encoding is not UTF-8 (such as cp1252 on Windows): redirected standard output and standard input now use UTF-8, in [#486](https://github.com/executablebooks/markdown-it-py/pull/486), thanks to [@Zephyr4772](https://github.com/Zephyr4772)
* 🐛 Fix an autolink destination ending in a line break (`<http://a.b` then `>` on the next line, through `renderInline`) being accepted as a link, in [#506](https://github.com/executablebooks/markdown-it-py/pull/506), thanks to [@affan-arch](https://github.com/affan-arch)
* 🐛 Fix the `hr` token's `markup` holding one marker character too many (`***` gave `****`), in [#504](https://github.com/executablebooks/markdown-it-py/pull/504), thanks to [@vinilpolepalli](https://github.com/vinilpolepalli)
* 🐛 Fix `utils.escapeRE` inserting `$&` instead of escaping regex characters, in [#499](https://github.com/executablebooks/markdown-it-py/pull/499), thanks to [@kevincommits](https://github.com/kevincommits)
* 🐛 Fix `SyntaxTreeNode.to_tokens()` dropping children added to a token that had `children=None`, in [#505](https://github.com/executablebooks/markdown-it-py/pull/505), thanks to [@JOEL-JOSEPH-KB](https://github.com/JOEL-JOSEPH-KB), and dropping a custom token whose type is `root`, in [#510](https://github.com/executablebooks/markdown-it-py/pull/510), thanks to [@lkjsxc](https://github.com/lkjsxc)
* 🐛 A backslash before a space is now a literal backslash that leaves the space in place, so a backslash followed by two trailing spaces is a hard line break, porting markdown-it 14.3.0, in [#482](https://github.com/executablebooks/markdown-it-py/pull/482), thanks to [@imsurya26](https://github.com/imsurya26), picking up [#417](https://github.com/executablebooks/markdown-it-py/pull/417) by [@eeshsaxena](https://github.com/eeshsaxena)
* 🐛 Require whitespace between a reference definition's destination and a title that spans several lines, as CommonMark and markdown-it 15.0.3 do, in [#480](https://github.com/executablebooks/markdown-it-py/pull/480), thanks to [@AryanRG](https://github.com/AryanRG), who reported it in [#479](https://github.com/executablebooks/markdown-it-py/issues/479)
* 🐛 Reject reference-definition labels longer than 999 characters, as CommonMark and markdown-it 15.0.3 do, in [#484](https://github.com/executablebooks/markdown-it-py/pull/484), thanks to [@manav4u](https://github.com/manav4u)
* 🐛 Task lists (`gfm-like2`, or the `tasklists` option): the text after a checkbox now stays in the item's paragraph, as on GitHub, so `- [x] # heading` is a checked item reading `# heading` rather than a heading; the same holds for `>`, `-`, `1.`, `---`, code fences, HTML blocks and reference definitions, in [#491](https://github.com/executablebooks/markdown-it-py/pull/491), thanks to [@Aschenbath](https://github.com/Aschenbath), with [@bardrop](https://github.com/bardrop)
* 🐛 Task-list checkboxes now follow the `xhtmlOut` option, in [#489](https://github.com/executablebooks/markdown-it-py/pull/489), thanks to [@FFspiky](https://github.com/FFspiky)
* 🐛 The CLI now ignores a leading UTF-8 byte order mark in files and standard input, so the first heading is recognised, in [#509](https://github.com/executablebooks/markdown-it-py/pull/509), thanks to [@cangen185-sudo](https://github.com/cangen185-sudo)
* 🐛 `MarkdownIt.reset_rules()` now restores the previously active rules when the `with` block raises, including on `KeyboardInterrupt`, so a parser reused after a caught error no longer keeps the temporary rule settings, in [#508](https://github.com/executablebooks/markdown-it-py/pull/508), thanks to [@JulioIglesia15](https://github.com/JulioIglesia15)
* 🐛 An explicit empty `rules` list for the `core`, `block` or `inline` component of a custom preset, or an empty `rules2` list for `inline`, now disables that rule chain, as in markdown-it, where it used to be ignored, in [#467](https://github.com/executablebooks/markdown-it-py/pull/467), thanks to [@anticipate218](https://github.com/anticipate218)
* 🐛 `MarkdownIt.add_render_rule()` now accepts callable objects and `functools.partial` objects on every supported Python version: a callable object raised `AttributeError` on every version, and a partial did on Python 3.10 to 3.12 and PyPy, while on 3.13 a partial was left unbound with a `FutureWarning` and failed when rendering; plain functions and methods behave as before, in [#511](https://github.com/executablebooks/markdown-it-py/pull/511), thanks to [@lkjsxc](https://github.com/lkjsxc)

### 📚 Documentation

* 📚 Document every built-in parsing rule in a new "Parsing rules" section of the usage guide; each block and inline rule has an example with its rendered HTML and a link to the CommonMark or GFM specification, in [#507](https://github.com/executablebooks/markdown-it-py/pull/507), thanks to [@dineshjingar2001](https://github.com/dineshjingar2001); requested by [@Hvass-Labs](https://github.com/Hvass-Labs) in [#278](https://github.com/executablebooks/markdown-it-py/issues/278)

### 🔧 Maintenance

* 🔧 More unit tests for the `MarkdownIt` error guards, `common.utils` and the punycode helpers in [#498](https://github.com/executablebooks/markdown-it-py/pull/498) and [#501](https://github.com/executablebooks/markdown-it-py/pull/501), thanks to [@sohams5002](https://github.com/sohams5002); the contributing guide's code-style setup in [#518](https://github.com/executablebooks/markdown-it-py/pull/518), thanks to [@Akay-74](https://github.com/Akay-74) ([#497](https://github.com/executablebooks/markdown-it-py/pull/497)); and dependency and pre-commit hook updates

### Upgrade notes

* **Non-ASCII whitespace is kept in headings and paragraphs** ([#469](https://github.com/executablebooks/markdown-it-py/pull/469)), as in markdown-it 14.2.0 and later.
  `# Title` followed by U+3000 gave `<h1>Title</h1>` and now gives `<h1>Title　</h1>`;
  a line holding only U+3000 gave `<p></p>` and now gives `<p>　</p>`.
* **Whitespace inside an HTML tag must be a space, tab or line ending** ([#513](https://github.com/executablebooks/markdown-it-py/pull/513)), as in markdown-it 15.1.0.
  In `x <a href="u">y</a>` with a no-break space (not a space) after `<a`, the opening tag was passed through as raw HTML; it is now escaped text.
  The same tag alone on a line was an HTML block and is now a paragraph of escaped text.
  A form feed or vertical tab inside a tag is no longer accepted either.
* **HTML comments follow CommonMark 0.31.2** ([#478](https://github.com/executablebooks/markdown-it-py/pull/478)), as markdown-it 15.1.0 and commonmark.js do.
  `x <!-- note ---> y` gave the comment as escaped text and is now raw HTML;
  in `x <!-- a ---> *b* --> y` the comment now ends at the first `-->`, so `*b*` is emphasis and the later `-->` is text.
* **Smart quotes stop at 1000 open quotes** ([#481](https://github.com/executablebooks/markdown-it-py/pull/481)), as in markdown-it 14.3.2 / 15.0.2.
  When more than 1000 opening quotes are open at once in a block, none of that block's quotes are replaced:
  1000 copies of `"x ` followed by `and "b"` gave `“b”` and now gives `"b"` (rendered `&quot;b&quot;`).
  Blocks with fewer open quotes are unchanged.
* **Linkify** ([#485](https://github.com/executablebooks/markdown-it-py/pull/485), [#477](https://github.com/executablebooks/markdown-it-py/pull/477)), as in markdown-it 15.1.0.
  A custom schema longer than 10 characters (added with `md.linkify.add()`) is now linked by the core linkify rule only, so emphasis can split it:
  with `verylongscheme:` added, `x verylongscheme://foo.com/_a_b_` gave one link and now gives a link to `verylongscheme://foo.com/` followed by `<em>a_b</em>`.
  Schemas of 10 characters or fewer, and all built-in ones, are unchanged.
  A URL right after `ſ` or the Kelvin sign is now linked (`ſhttp://a.com`).
  The text of a linked bare email address shows a punycode host decoded (`foo@xn--e1afmkfd.com` is shown as `foo@пример.com`, as a `mailto:` link already was),
  and `MAILTO:` written in capitals now keeps the encoded host, as markdown-it does.
  The new `linkify-it-py` floor ([#515](https://github.com/executablebooks/markdown-it-py/pull/515)) brings its own changes: `a;b@example.com` is now linked, where it was left as text (2.1.1), and a link with a scheme (such as `http://`) and more than 10,000 characters after it is cut at that length (2.2.1).
* **A backslash before a space is a literal backslash** ([#482](https://github.com/executablebooks/markdown-it-py/pull/482)), as in markdown-it 14.3.0.
  A line ending in a backslash and two spaces now ends in a hard break (`a\<br />`), where it gave a soft break,
  and a line ending in a backslash and one space loses that space.
  With linkify on, an email address, a `mailto:` link or a link without a scheme (`www.example.com`, `example.com`) right after a backslash and a space is now linked;
  a URL with a scheme already was.
* **Reference definitions** ([#480](https://github.com/executablebooks/markdown-it-py/pull/480), [#484](https://github.com/executablebooks/markdown-it-py/pull/484)), as in markdown-it 15.0.3 and CommonMark.
  A title that starts right after the destination, with no whitespace, and runs onto a later line is no longer accepted:
  `[guide]: <guide.md>"First line` followed by `second line"` no longer defines `[guide]`, and the lines stay a paragraph.
  A label longer than 999 characters (code points, counted before normalisation) no longer defines a reference:
  the definition renders as paragraph text and its label no longer resolves.
* **Task-list content stays in its paragraph** ([#491](https://github.com/executablebooks/markdown-it-py/pull/491)).
  Block syntax after a checkbox is now text: a reference definition written after a checkbox no longer defines a reference, so links to it no longer resolve.
  A checkbox line underlined as a setext heading, or followed by a table delimiter row, is now a heading or table with no checkbox (`[x]` stays as text),
  and a line after an empty `- [x] ` now continues that item; both match markdown-it with the markdown-it-task-lists plugin.
  An empty task item in a loose list now renders an empty `<p></p>` after its checkbox.
  In MyST-Parser, these items keep their checkbox and no longer warn "Tasklist item has no leading paragraph for checkbox",
  and MyST block syntax right after a checkbox (directives, `$$` math, targets, `{#id}` attributes, comments) is now text, so an `{#id}` there no longer sets an id.
* **Task-list checkboxes follow `xhtmlOut`** ([#489](https://github.com/executablebooks/markdown-it-py/pull/489)).
  With `gfm-like2` (and with `commonmark` or `gfm-like` when task lists are on, for example through mdit-py-plugins' `gfm_plugin`)
  a checkbox now ends in ` />`, like the `<br />` and `<hr />` in the same output; set `xhtmlOut` to `False` for `<input …>`.
* **An empty rule list in a custom preset disables that chain** ([#467](https://github.com/executablebooks/markdown-it-py/pull/467)), as in markdown-it.
  For configs that pass `[]`: an empty `inline` list leaves inline markup as literal text, an empty `core` list renders nothing,
  and an empty `block` list raises an error for any non-blank input.
  Lists under other keys (`rules2` for `core` or `block`, the `renderer`, unknown component names) are now ignored, as in markdown-it 15.1.0;
  before, a non-empty one raised an error (`KeyError` for a misspelt component name such as `"inlin"`).
* **CLI** ([#486](https://github.com/executablebooks/markdown-it-py/pull/486)).
  When standard output or standard input is redirected, the CLI now uses UTF-8 unless `PYTHONIOENCODING` is set,
  and drops bytes of standard input that are not valid UTF-8 (`a\xffb` is read as `ab`) instead of failing with `UnicodeDecodeError`.
  A terminal keeps its own encoding.
  The CLI also ignores a leading UTF-8 byte order mark in files and standard input ([#509](https://github.com/executablebooks/markdown-it-py/pull/509)); a U+FEFF elsewhere is kept, and the library parser still keeps a leading one, as markdown-it does.
* **Internals plugins may touch.**
  `markdown_it.rules_inline.linkify.SCHEME_RE` and `markdown_it.rules_core.normalize.NULL_RE` are gone,
  and `normalize.NEWLINES_RE` now matches only `\r\n` and `\r`.
  The heading, lheading and paragraph rules trim with the new `markdown_it.common.utils.asciiTrim` instead of `mdTrim` (which is unchanged).
  `HTML_TAG_RE` and `HTML_OPEN_CLOSE_TAG_RE` (`markdown_it.common.html_re`) now accept only space, tab and line endings inside a tag, `HTML_TAG_RE` uses the CommonMark 0.31.2 comment grammar, and `AUTOLINK_RE` and `EMAIL_RE` end in `\Z`.
  The `hr` token's `markup` is now the marker repeated once per character.

**Full Changelog**: <https://github.com/executablebooks/markdown-it-py/compare/v4.3.0...v4.4.0>

## 4.3.0 - 2026-11-10

This release fixes two quadratic-time parsing paths that let crafted input stall rendering for minutes (security),
aligns several parsing rules with CommonMark 0.31.2 and markdown-it 15.0.x,
turns parser rules that never advance into a `RuntimeError` instead of an infinite loop,
makes rendering linear on PyPy and free-threaded CPython, and adds support for Python 3.14.
Python 3.10 is still supported.
If you write plugins or render rules, or edit `SyntaxTreeNode` trees, please read the upgrade notes at the end.

### 🔒 Security

* 👌 Fix quadratic-time inline parsing of long runs of characters that start an inline rule without completing one (such as `&`, `<`, `~` or incomplete entities), which let a few hundred kilobytes of input stall rendering for seconds to minutes, in [#423](https://github.com/executablebooks/markdown-it-py/pull/423), thanks to [@hdimer](https://github.com/hdimer) ([#411](https://github.com/executablebooks/markdown-it-py/pull/411))
* 👌 Reject unterminated inline HTML (`<!--`, `<?`, `<![CDATA[`, `<!X`) in constant time when `html` is enabled (as in the default `commonmark` preset), instead of rescanning to the end of the input for every opener, in [#428](https://github.com/executablebooks/markdown-it-py/pull/428)

### ✨ New

* ✨ Add `--enable-tables` to the CLI for file, standard input and interactive parsing in [#425](https://github.com/executablebooks/markdown-it-py/pull/425), thanks to [@user01010111](https://github.com/user01010111) ([#422](https://github.com/executablebooks/markdown-it-py/pull/422)); requested by [@hartwork](https://github.com/hartwork) in [#352](https://github.com/executablebooks/markdown-it-py/issues/352)
* ⬆️ Add support for Python 3.14 in [#462](https://github.com/executablebooks/markdown-it-py/pull/462)

### 👌 Improved

* 👌 Raise `RuntimeError` instead of looping forever when a block or inline rule reports a match without advancing (or moves backwards), or when no block rule matches a line, as markdown-it does, in [#444](https://github.com/executablebooks/markdown-it-py/pull/444), thanks to [@rupayon123](https://github.com/rupayon123), [@hukkin](https://github.com/hukkin) ([#336](https://github.com/executablebooks/markdown-it-py/pull/336)) and [@inchang-ing](https://github.com/inchang-ing) ([#443](https://github.com/executablebooks/markdown-it-py/pull/443)); requested by [@acaprino](https://github.com/acaprino) in [#441](https://github.com/executablebooks/markdown-it-py/issues/441)
* 👌 Fix quadratic-time HTML rendering on PyPy, GraalPy and free-threaded CPython by joining the rendered fragments once, in [#458](https://github.com/executablebooks/markdown-it-py/pull/458), thanks to [@DicksonWu654](https://github.com/DicksonWu654)
* 👌 Make `StateBase.src` a plain attribute, for about 4–11% faster parsing on CPython, in [#450](https://github.com/executablebooks/markdown-it-py/pull/450), thanks to [@deadstrobe5](https://github.com/deadstrobe5)
* 👌 Build block line markers with one scan per line instead of one step per character in [#449](https://github.com/executablebooks/markdown-it-py/pull/449), thanks to [@John-Cusack](https://github.com/John-Cusack)
* 👌 Name the Windows end-of-input keys (Ctrl-Z then Enter) in the CLI's interactive prompt and `-h` text in [#463](https://github.com/executablebooks/markdown-it-py/pull/463)

### 🐛 Fixed

* 🐛 Fix HTML blocks of types 1–5 (comments, processing instructions, declarations, CDATA, `script`/`pre`/`style`/`textarea`) ending at a blank line inside a list item or blockquote, porting markdown-it 14.2.0, in [#406](https://github.com/executablebooks/markdown-it-py/pull/406), thanks to [@binggao1230](https://github.com/binggao1230); reported by [@Jayman2000](https://github.com/Jayman2000) in [#377](https://github.com/executablebooks/markdown-it-py/issues/377)
* 🐛 Fix HTML block starts per CommonMark 0.31.2: lowercase declarations such as `<!doctype html>` start a block and interrupt a paragraph, and tag names match case-insensitively in ASCII only, in [#440](https://github.com/executablebooks/markdown-it-py/pull/440), thanks to [@rupayon123](https://github.com/rupayon123); reported by [@p5ych0](https://github.com/p5ych0) in [#437](https://github.com/executablebooks/markdown-it-py/issues/437)
* 🐛 Fix code spans rendered as literal backticks after an unclosed link or image label, and count only U+0020 spaces (not tabs or no-break spaces) when deciding whether to strip a code span's padding, porting markdown-it 15.0.1, in [#439](https://github.com/executablebooks/markdown-it-py/pull/439), thanks to [@SparkUiX](https://github.com/SparkUiX); reported by [@felzab](https://github.com/felzab) in [#438](https://github.com/executablebooks/markdown-it-py/issues/438)
* 🐛 Trim and split with the CommonMark whitespace set instead of Python's, so U+001C–U+001F and U+0085 are no longer dropped from paragraphs, headings, table cells and fence info strings, and distinct reference labels no longer match each other, in [#433](https://github.com/executablebooks/markdown-it-py/pull/433), thanks to [@Nexory](https://github.com/Nexory) ([#418](https://github.com/executablebooks/markdown-it-py/pull/418))
* 🐛 Preserve IPv6 host brackets (e.g. `http://[::1]:8000/`) in normalized link and image URLs, porting markdown-it 15.0.1, in [#459](https://github.com/executablebooks/markdown-it-py/pull/459), thanks to [@Jinyong-Li](https://github.com/Jinyong-Li)
* 🐛 Fix task-list detection consuming a literal `[ ]`/`[x]` at the start of an indented code block in a list item in [#451](https://github.com/executablebooks/markdown-it-py/pull/451), thanks to [@AryanRG](https://github.com/AryanRG)
* 🐛 Fix an `IndexError` in the `html_block` and `heading` rules at the end of the input (a table in a blockquote that ends on `>`) in [#416](https://github.com/executablebooks/markdown-it-py/pull/416), thanks to [@saket3395](https://github.com/saket3395); reported by [@WilcoPancras](https://github.com/WilcoPancras) in [#415](https://github.com/executablebooks/markdown-it-py/issues/415)
* 🐛 Keep backslash escapes and entities in image alt text (`![a \* b](/u)` gives `alt="a * b"`), porting markdown-it 15.0.0, in [#446](https://github.com/executablebooks/markdown-it-py/pull/446), thanks to [@gyanu2507](https://github.com/gyanu2507); reported by [@kdeldycke](https://github.com/kdeldycke) in [#445](https://github.com/executablebooks/markdown-it-py/issues/445)
* 🐛 Keep code span text in image alt text, porting markdown-it 15.0.0, in [#460](https://github.com/executablebooks/markdown-it-py/pull/460), thanks to [@jayhemnani9910](https://github.com/jayhemnani9910)
* 🐛 Keep hard breaks and inline HTML in image alt text in [#409](https://github.com/executablebooks/markdown-it-py/pull/409), thanks to [@chuenchen309](https://github.com/chuenchen309)
* 🐛 Keep edits to the children of inline and image nodes in `SyntaxTreeNode.to_tokens()` in [#453](https://github.com/executablebooks/markdown-it-py/pull/453), thanks to [@KennyMcSimpson](https://github.com/KennyMcSimpson); edited tokens are copied, so the token stream the tree was built from is left unchanged ([#464](https://github.com/executablebooks/markdown-it-py/pull/464))
* 🐛 Fix rule chains staying stale after `Ruler.enable`, `disable` or `enableOnly` raised on an unknown rule name in [#457](https://github.com/executablebooks/markdown-it-py/pull/457), thanks to [@IlyaKhalafi](https://github.com/IlyaKhalafi); reported in [#456](https://github.com/executablebooks/markdown-it-py/issues/456)
* 🐛 Fix `MarkdownIt.enable()` and `disable()` applying a generator of rule names only to the core chain in [#447](https://github.com/executablebooks/markdown-it-py/pull/447), thanks to [@muneikh](https://github.com/muneikh)
* 🐛 Fix the CLI's interactive mode joining input lines with an extra newline, which split every line into its own paragraph and broke hard line breaks, in [#425](https://github.com/executablebooks/markdown-it-py/pull/425); reported by [@jamesquilty](https://github.com/jamesquilty) in [#172](https://github.com/executablebooks/markdown-it-py/issues/172)
* 🐛 CLI helpers create a default parser only when none is given in [#455](https://github.com/executablebooks/markdown-it-py/pull/455), thanks to [@Quinnod345](https://github.com/Quinnod345)

### 📚 Documentation

* 📚 Add a "Third-party renderers" section (mdformat, mdit_plain, MyST-Parser) and document `RendererProtocol` for writing your own renderer, in [#463](https://github.com/executablebooks/markdown-it-py/pull/463)
* 📚 Document that `MarkdownIt` passes itself to `renderer_cls`, unlike markdown-it's renderer constructor, in [#421](https://github.com/executablebooks/markdown-it-py/pull/421), thanks to [@user01010111](https://github.com/user01010111)
* 📚 Clarify that the name given to `add_render_rule` must match a token type in [#432](https://github.com/executablebooks/markdown-it-py/pull/432), thanks to [@hikmetba-bit](https://github.com/hikmetba-bit)
* 📚 Fix typos and use HTTPS for the CommonMark spec links in [#402](https://github.com/executablebooks/markdown-it-py/pull/402), [#407](https://github.com/executablebooks/markdown-it-py/pull/407) and [#408](https://github.com/executablebooks/markdown-it-py/pull/408), thanks to [@nikolas](https://github.com/nikolas), [@maxtaran2010](https://github.com/maxtaran2010) and [@deeferentleeg](https://github.com/deeferentleeg)

### 🔧 Maintenance

* 🔧 Publish to PyPI with trusted publishing and attestations, uploading distributions built with `python -m build` and checked on every pull request, in [#397](https://github.com/executablebooks/markdown-it-py/pull/397) and [#461](https://github.com/executablebooks/markdown-it-py/pull/461)
* 🔧 Include `tests/` in the sdist (next to `tox.ini` and `CHANGELOG.md`), so packagers can run the test suite from it, in [#426](https://github.com/executablebooks/markdown-it-py/pull/426), thanks to [@BetterAndBetterII](https://github.com/BetterAndBetterII) ([#420](https://github.com/executablebooks/markdown-it-py/pull/420)), and [#461](https://github.com/executablebooks/markdown-it-py/pull/461); requested by [@mtelka](https://github.com/mtelka) in [#261](https://github.com/executablebooks/markdown-it-py/issues/261)
* 🔧 Move `coverage` and `pytest-cov` from the `testing` extra to a new `coverage` extra, and skip the linkify tests when linkify-it-py is not installed, in [#463](https://github.com/executablebooks/markdown-it-py/pull/463); requested by [@befeleme](https://github.com/befeleme) in [#195](https://github.com/executablebooks/markdown-it-py/issues/195)
* 🔧 Read the CommonMark spec fixtures as UTF-8, so the tests pass on Windows with a non-UTF-8 locale, in [#454](https://github.com/executablebooks/markdown-it-py/pull/454), thanks to [@Aschenbath](https://github.com/Aschenbath)
* 🔧 Drop the optional dependency on the unmaintained `commonmark` package from the `compare` extra in [#427](https://github.com/executablebooks/markdown-it-py/pull/427), thanks to [@nikolas](https://github.com/nikolas) ([#401](https://github.com/executablebooks/markdown-it-py/pull/401))
* 🔧 Build the documentation on Python 3.13 and Sphinx 9 in [#462](https://github.com/executablebooks/markdown-it-py/pull/462)

### Upgrade notes

* **Rules that do not advance now raise.**
  A block or inline rule that returns `True` without moving `state.line` or `state.pos` forward now raises `RuntimeError` (`block rule didn't increment state.line`, `inline rule didn't increment state.pos`), where it used to hang.
  So does a line that no block rule accepts, which is only possible with the `paragraph` rule disabled (`none of the block rules matched`).
* **Image `children` hold joined `text` tokens.**
  As in markdown-it 15, `text_join` now also joins the `text_special` tokens among an image token's `children`, so code that reads alt text from them gets escaped characters and entities as plain `text` tokens (a nested image's own `children` are still not joined, as upstream).
* **Render rules must return `str`.**
  The rendered fragments are now joined with `str.join`, so a rule that returns a `str` subclass (such as `markupsafe.Markup`) gives a plain `str` from `render()`, and any non-`str` result (even one that defines `__radd__`, which 4.2.0 let through) raises `TypeError` when the fragments are joined.
* **`SyntaxTreeNode.to_tokens()` follows the tree.**
  The tree's `children` are the source of truth: a change made directly to a token's `children` list no longer appears in the output, and `to_tokens()` does not modify the token stream the tree was built from.
* **Rule names given as a generator** to `MarkdownIt.enable()` or `disable()` are validated like a list, so an unknown name now raises `ValueError`.
* **Internals plugins may touch.**
  `StateInline.pending` is now a property backed by a buffer: `state.pending += text` still works, and the new `state.append_pending(text)` appends in constant time.
  `HTML_TAG_RE` (`markdown_it.common.html_re`) and `DIGITAL_RE` and `NAMED_RE` (`markdown_it.rules_inline.entity`) no longer start with `^`, because they are applied with `.match(src, pos)`; code that calls `.search()` on them now matches anywhere in the string.
  The private `StateBase._src` and `_srcCharCode` attributes are gone (`srcCharCode` itself is still there, and still deprecated).
* **Packaging.**
  The `testing` extra no longer installs `coverage` and `pytest-cov`: install `.[testing,coverage]` to run the tests with `--cov`.
  The sdist now contains `tests/`, and no longer contains repository files such as `.github/`, `.pre-commit-config.yaml` and `scripts/`.

**Full Changelog**: <https://github.com/executablebooks/markdown-it-py/compare/v4.2.0...v4.3.0>

## 4.2.0 - 2026-05-07

* ✨ Add `make_fence_rule()` factory for configurable fence markers in [#394](https://github.com/executablebooks/markdown-it-py/pull/394)

**Full Changelog**: <https://github.com/executablebooks/markdown-it-py/compare/v4.1.0...v4.2.0>

## 4.1.0 - 2026-05-06

* ✨ Add `gfm-like2` preset with task lists, alerts, and single-tilde strikethrough core plugins in [#388](https://github.com/executablebooks/markdown-it-py/pull/388)
* ✨ Allow plugins to register inline terminator characters in [#391](https://github.com/executablebooks/markdown-it-py/pull/391)
* 👌 Fix quadratic complexity in `fragments_join` / `text_join` in [#389](https://github.com/executablebooks/markdown-it-py/pull/389), thanks to [@petricevich](https://github.com/petricevich)
* 👌 Add `--stdin` option to CLI for reading Markdown from standard input in [#379](https://github.com/executablebooks/markdown-it-py/pull/379), thanks to [@mcepl](https://github.com/mcepl)
* 🔧 Add typing to Scanner in [#382](https://github.com/executablebooks/markdown-it-py/pull/382), thanks to [@Alunderin](https://github.com/Alunderin)

**Full Changelog**: <https://github.com/executablebooks/markdown-it-py/compare/v4.0.0...v4.1.0>

## 4.0.0 - 2025-08-11

This primarily drops support for Python 3.9, adds support for Python 3.13,
and updates the parser to comply with Commonmark 0.31.2 and Markdown-It v14.1.0.

* ⬆️ Drop support for Python 3.9 in [#360](https://github.com/executablebooks/markdown-it-py/pull/360)
* ⬆️ Comply with Commonmark 0.31.2 in [#362](https://github.com/executablebooks/markdown-it-py/pull/362)
* 👌 Improve performance of "text" inline rule in [#347](https://github.com/executablebooks/markdown-it-py/pull/347)
* 👌 Use `str.removesuffix` in [#348](https://github.com/executablebooks/markdown-it-py/pull/348)
* 👌 limit the number of autocompleted cells in a table in [#364](https://github.com/executablebooks/markdown-it-py/pull/364)
* 👌 fix quadratic complexity in reference parser in [#367](https://github.com/executablebooks/markdown-it-py/pull/367)
* 🐛 Fix emphasis inside raw links bugs in [#320](https://github.com/executablebooks/markdown-it-py/pull/320)

**Full Changelog**: <https://github.com/executablebooks/markdown-it-py/compare/v3.0.0...v4.0.0>

## 3.0.0 - 2023-06-03

⚠️ This release contains some minor breaking changes in the internal API and improvements to the parsing strictness.

**Full Changelog**: <https://github.com/executablebooks/markdown-it-py/compare/v2.2.0...v3.0.0>

### ⬆️ UPGRADE: Drop support for Python 3.7

Also add testing for Python 3.11

### ⬆️ UPGRADE: Update from upstream markdown-it `12.2.0` to `13.0.0`

A key change is the addition of a new `Token` type, `text_special`, which is used to represent HTML entities and backslash escaped characters.
This ensures that (core) typographic transformation rules are not incorrectly applied to these texts.
The final core rule is now the new `text_join` rule, which joins adjacent `text`/`text_special` tokens,
and so no `text_special` tokens should be present in the final token stream.
Any custom typographic rules should be inserted before `text_join`.

A new `linkify` rule has also been added to the inline chain, which will linkify full URLs (e.g. `https://example.com`),
and fixes collision of emphasis and linkifier (so `http://example.org/foo._bar_-_baz` is now a single link, not emphasized).
Emails and fuzzy links are not affected by this.

* ♻️ Refactor backslash escape logic, add `text_special` [#276](https://github.com/executablebooks/markdown-it-py/pull/276)
* ♻️ Parse entities to `text_special` token [#280](https://github.com/executablebooks/markdown-it-py/pull/280)
* ♻️ Refactor: Add linkifier rule to inline chain for full links [#279](https://github.com/executablebooks/markdown-it-py/pull/279)
* ‼️ Remove `(p)` => `§` replacement in typographer [#281](https://github.com/executablebooks/markdown-it-py/pull/281)
* ‼️ Remove unused `silent` arg in `ParserBlock.tokenize` [#284](https://github.com/executablebooks/markdown-it-py/pull/284)
* 🐛 FIX: numeric character reference passing [#272](https://github.com/executablebooks/markdown-it-py/pull/272)
* 🐛 Fix: tab preventing paragraph continuation in lists [#274](https://github.com/executablebooks/markdown-it-py/pull/274)
* 👌 Improve nested emphasis parsing [#273](https://github.com/executablebooks/markdown-it-py/pull/273)
* 👌 fix possible ReDOS in newline rule [#275](https://github.com/executablebooks/markdown-it-py/pull/275)
* 👌 Improve performance of `skipSpaces`/`skipChars` [#271](https://github.com/executablebooks/markdown-it-py/pull/271)
* 👌 Show text of `text_special` in `tree.pretty` [#282](https://github.com/executablebooks/markdown-it-py/pull/282)

### ♻️ REFACTOR: Replace most character code use with strings

The use of `StateBase.srcCharCode` is deprecated (with backward-compatibility), and all core uses are replaced by `StateBase.src`.

Conversion of source string characters to an integer representing the Unicode character is prevalent in the upstream JavaScript implementation, to improve performance.
However, it is unnecessary in Python and leads to harder to read code and performance deprecations (during the conversion in the `StateBase` initialisation).

See [#270](https://github.com/executablebooks/markdown-it-py/pull/270), thanks to [@hukkinj1](https://github.com/hukkinj1).

### ♻️ Centralise indented code block tests

For CommonMark, the presence of indented code blocks prevent any other block element from having an indent of greater than 4 spaces.
Certain Markdown flavors and derivatives, such as mdx and djot, disable these code blocks though, since it is more common to use code fences and/or arbitrary indenting is desirable.
Previously, disabling code blocks did not remove the indent limitation, since most block elements had the 3 space limitation hard-coded.
This change centralised the logic of applying this limitation (in `StateBlock.is_code_block`), and only applies it when indented code blocks are enabled.

This allows for e.g.

```md
<div>
  <div>

    I can indent as much as I want here.

  <div>
<div>
```

See [#260](https://github.com/executablebooks/markdown-it-py/pull/260)

### 🔧 Maintenance changes

Strict type annotation checking has been applied to the whole code base,
[ruff](https://github.com/charliermarsh/ruff) is now used for linting,
and fuzzing tests have been added to the CI, to integrate with Google [OSS-Fuzz](https://github.com/google/oss-fuzz/tree/master/projects/markdown-it-py) testing, thanks to [@DavidKorczynski](https://github.com/DavidKorczynski).

* 🔧 MAINTAIN: Make type checking strict [#](https://github.com/executablebooks/markdown-it-py/pull/267)
* 🔧 Add typing of rule functions [#283](https://github.com/executablebooks/markdown-it-py/pull/283)
* 🔧 Move linting from flake8 to ruff [#268](https://github.com/executablebooks/markdown-it-py/pull/268)
* 🧪 CI: Add fuzzing workflow for PRs [#262](https://github.com/executablebooks/markdown-it-py/pull/262)
* 🔧 Add tox env for fuzz testcase run [#263](https://github.com/executablebooks/markdown-it-py/pull/263)
* 🧪 Add OSS-Fuzz set up by @DavidKorczynski in [#255](https://github.com/executablebooks/markdown-it-py/pull/255)
* 🧪 Fix fuzzing test failures [#254](https://github.com/executablebooks/markdown-it-py/pull/254)

## 2.2.0 - 2023-02-22

### What's Changed

* ⬆️ UPGRADE: Allow linkify-it-py v2 by @hukkin in [#218](https://github.com/executablebooks/markdown-it-py/pull/218)
* 🐛 FIX: CVE-2023-26303 by @chrisjsewell in [#246](https://github.com/executablebooks/markdown-it-py/pull/246)
* 🐛 FIX: CLI crash on non-utf8 character by @chrisjsewell in [#247](https://github.com/executablebooks/markdown-it-py/pull/247)
* 📚 DOCS: Update the example by @redstoneleo in [#229](https://github.com/executablebooks/markdown-it-py/pull/229)
* 📚 DOCS: Add section about markdown renderer by @holamgadol in [#227](https://github.com/executablebooks/markdown-it-py/pull/227)
* 🔧 Create SECURITY.md by @chrisjsewell in [#248](https://github.com/executablebooks/markdown-it-py/pull/248)
* 🔧 MAINTAIN: Update mypy's additional dependencies by @hukkin in [#217](https://github.com/executablebooks/markdown-it-py/pull/217)
* Fix typo by @jwilk in [#230](https://github.com/executablebooks/markdown-it-py/pull/230)
* 🔧 Bump GH actions by @chrisjsewell in [#244](https://github.com/executablebooks/markdown-it-py/pull/244)
* 🔧 Update benchmark pkg versions by @chrisjsewell in [#245](https://github.com/executablebooks/markdown-it-py/pull/245)

### New Contributors

Thanks to 🎉

* @jwilk made their first contribution in [#230](https://github.com/executablebooks/markdown-it-py/pull/230)
* @holamgadol made their first contribution in [#227](https://github.com/executablebooks/markdown-it-py/pull/227)
* @redstoneleo made their first contribution in [#229](https://github.com/executablebooks/markdown-it-py/pull/229)

**Full Changelog**: <https://github.com/executablebooks/markdown-it-py/compare/v2.1.0...v2.2.0>

## 2.1.0 - 2022-04-15

This release is primarily to replace the `attrs` package dependency,
with the built-in Python `dataclasses` package.

This should not be a breaking change, for most use cases.

- ⬆️ UPGRADE: Drop support for EOL Python 3.6 (#194)
- ♻️ REFACTOR: Move `Rule`/`Delimiter` classes from `attrs` to `dataclass` (#211)
- ♻️ REFACTOR: Move `Token` class from `attrs` to `dataclass` (#211)
- ‼️ Remove deprecated `NestedTokens` and `nest_tokens`
- ✨ NEW: Save ordered list numbering (#192)
- 🐛 FIX: Combination of blockquotes, list and newlines causes `IndexError` (#207)

## 2.0.1 - 2022-01-24

- 🐛 FIX: Crash when file ends with empty blockquote line.
- ✨ NEW: Add `inline_definitions` option.
  This option allows for `definition` token to be inserted into the token stream, at the point where the definition is located in the source text.
  It is useful for cases where one wishes to capture a "loseless" syntax tree of the parsed Markdown (in conjunction with the `store_labels` option).

## 2.0.0 - 2021-12-03

- ⬆️ Update: Sync with markdown-it v12.1.0 and CommonMark v0.30
- ♻️ REFACTOR: Port `mdurl` and `punycode` for URL normalisation (thanks to @hukkin!).
  This port fixes the outstanding CommonMark compliance tests.
- ♻️ REFACTOR: Remove `AttrDict`.
  This is no longer used is core or mdit-py-plugins, instead standard dictionaries are used.
- 👌 IMPROVE: Use `__all__` to signal re-exports

## 1.1.0 - 2021-05-08

 ⬆️ UPGRADE: `attrs` -> v21 (#165)

This release has no breaking changes
(see: <https://github.com/python-attrs/attrs/blob/main/CHANGELOG.rst>)

## 1.0.0 - 2021-05-02

[Full commit log](https://github.com/executablebooks/markdown-it-py/compare/v0.6.2...v1.0.0)

The first stable release of markdown-it-py 🎉

See the changes in the beta releases below,
thanks to all the [contributors](https://github.com/executablebooks/markdown-it-py/graphs/contributors?from=2020-03-22&to=2021-05-02&type=c) in the last year!

## 1.0.0b3 - 2021-05-01

- 👌 IMPROVE: Add `RendererProtocol` type, for typing renderers (thanks to [@hukkinj1](https://github.com/hukkinj1))
- 🔧 MAINTAIN: `None` is no longer allowed as a valid `src` input for `StateBase` subclasses

## 1.0.0b2 - 2021-04-25

‼️ BREAKING: Move `mdit-py-plugins` out of the core install requirements and into a `plugins` extra.

Synchronised code with the upstream Markdown-It `v12.0.6`:

- 🐛 FIX: Raise HTML blocks priority to resolve conflict with headings
- 🐛 FIX: Newline not rendered in image alt attribute

## 1.0.0b1 - 2021-03-31

[Full commit log](https://github.com/executablebooks/markdown-it-py/compare/v0.6.2...9ecda04)

This is the first beta release of the stable v1.x series.

There are four notable (and breaking) changes:

1. The code has been synchronised with the upstream Markdown-It `v12.0.4`.
   In particular, this update alters the parsing of tables to be consistent with the GFM specification: <https://github.github.com/gfm/#tables-extension->
   A number of parsing performance and validation improvements are also included.
2. `Token.attrs` are now stored as dictionaries, rather than a list of lists.
   This is a departure from upstream Markdown-It, allowed by Pythons guarantee of ordered dictionaries (see [#142](https://github.com/markdown-it/markdown-it/issues/142)), and is the more natural representation.
   Note `attrGet`, `attrSet`, `attrPush` and `attrJoin` methods remain identical to those upstream,
   and `Token.as_dict(as_upstream=True)` will convert the token back to a directly comparable dict.
3. The use of `AttrDict` has been replaced:
   For `env` any Python mutable mapping is now allowed, and so attribute access to keys is not (differing from the Javascript dictionary).
   For `MarkdownIt.options` it is now set as an `OptionsDict`, which is a dictionary sub-class, with attribute access only for core MarkdownIt configuration keys.
4. Introduction of the `SyntaxTreeNode`.
   This is a more comprehensive replacement for `nest_tokens` and `NestedTokens` (which are now deprecated).
   It allows for the `Token` stream to be converted to/from a nested tree structure, with opening/closing tokens collapsed into a single `SyntaxTreeNode` and the intermediate tokens set as children.
   See [Creating a syntax tree](https://markdown-it-py.readthedocs.io/en/latest/using.html#creating-a-syntax-tree) documentation for details.

### Additional Fixes 🐛

- Fix exception due to empty lines after blockquote+footnote
- Fix linkify link nesting levels
- Fix the use of `Ruler.at` for plugins
- Avoid fenced token mutations during rendering
- Fix CLI version info and correct return of exit codes

## 0.6.2 - 2021-02-07

This release brings Markdown-It-Py inline with Markdown-It v11.0.1 (2020-09-14), applying two fixes:

- Fix blockquote lazy newlines, [[#696](https://github.com/markdown-it/markdown-it/issues/696)].
- Fix missed mappings for table rows, [[#705](https://github.com/markdown-it/markdown-it/issues/705)].

Thanks to [@hukkinj1](https://github.com/hukkinj1)!

## 0.6.1 - 2021-01-01

This release provides some improvements to the code base:

- 🐛 FIX: Do not resolve backslash escapes inside auto-links
- 🐛 FIX: Add content to image tokens
- 👌 IMPROVE: Add more type annotations, thanks to [@hukkinj1](https://github.com/hukkinj1)

## 0.6.0 - 2020-12-15

🗑 DEPRECATE: Move plugins to `mdit_py_plugins`

Plugins (in `markdown_it.extensions`) have now been moved to [executablebooks/mdit-py-plugins](https://github.com/executablebooks/mdit-py-plugins).
This will allow for their maintenance to occur on a different cycle to the core code, facilitating the release of a v1.0.0 for this package

🔧 MAINTAIN: Add [mypy](https://mypy.readthedocs.io) type-checking, thanks to [@hukkinj1](https://github.com/hukkinj1).

## 0.5.8 - 2020-12-13

✨ NEW: Add linkify, thanks to [@tsutsu3](https://github.com/tsutsu3).

This extension uses [linkify-it-py](https://github.com/tsutsu3/linkify-it-py) to identify URL links within text:

- `github.com` -> `<a href="http://github.com">github.com</a>`

**Important:** To use this extension you must install linkify-it-py; `pip install markdown-it-py[linkify]`

It can then be activated by:

```python
from markdown_it import MarkdownIt

md = MarkdownIt().enable("linkify")
md.options["linkify"] = True
```

## 0.5.7 - 2020-12-13

✨ NEW: Add smartquotes, thanks to [@tsutsu3](https://github.com/tsutsu3).

This extension will convert basic quote marks to their opening and closing variants:

- 'single quotes' -> ‘single quotes’
- "double quotes" -> “double quotes”

It can be activated by:

```python
from markdown_it import MarkdownIt

md = MarkdownIt().enable("smartquotes")
md.options["typographer"] = True
```

✨ NEW: Add markdown-it-task-lists plugin, thanks to [@wna-se](https://github.com/wna-se).

This is a port of the JS [markdown-it-task-lists](https://github.com/revin/markdown-it-task-lists),
for building task/todo lists out of markdown lists with items starting with `[ ]` or `[x]`.
For example:

```markdown
- [ ] An item that needs doing
- [x] An item that is complete
```

This plugin can be activated by:

```python
from markdown_it import MarkdownIt
from markdown_it.extensions.tasklists import tasklists_plugin

md = MarkdownIt().use(tasklists_plugin)
```

🐛 Various bug fixes, thanks to [@hukkinj1](https://github.com/hukkinj1):

- Do not copy empty `env` arg in `MarkdownIt.render`
- `_Entities.__contains__` fix return data
- Parsing of unicode ordinals
- Handling of final character in `skipSpacesBack` and `skipCharsBack` methods
- Avoid exception when document ends in heading/blockquote marker

🧪 TESTS: Add CI for Python 3.9 and PyPy3

## 0.5.6 - 2020-10-21

- ✨ NEW: Add simple typographic replacements, thanks to [@tsutsu3](https://github.com/tsutsu3):
  This allows you to add the `typographer` option to the parser, to replace particular text constructs:

  - ``(c)``, ``(C)`` → ©
  - ``(tm)``, ``(TM)`` → ™
  - ``(r)``, ``(R)`` → ®
  - ``(p)``, ``(P)`` → §
  - ``+-`` → ±
  - ``...`` → …
  - ``?....`` → ?..
  - ``!....`` → !..
  - ``????????`` → ???
  - ``!!!!!`` → !!!
  - ``,,,`` → ,
  - ``--`` → &ndash
  - ``---`` → &mdash

  ```python
  md = MarkdownIt().enable("replacements")
  md.options["typographer"] = True
  ```

- 📚 DOCS: Improve documentation for CLI, thanks to [@westurner](https://github.com/westurner)
- 👌 IMPROVE: Use `re.sub()` instead of `re.subn()[0]`, thanks to [@hukkinj1](https://github.com/hukkinj1)
- 🐛 FIX: An exception raised by having multiple blank lines at the end of some files

## 0.5.5 - 2020-09-27

👌 IMPROVE: Add `store_labels` option.

This allows for storage of original reference label in link/image token's metadata,
which can be useful for renderers.

## 0.5.4 - 2020-09-08

✨ NEW: Add `anchors_plugin` for headers, which can produce:

```html
<h1 id="title-string">Title String <a class="header-anchor" href="#title-string">¶</a></h1>
```

## 0.5.3 - 2020-09-04

🐛 Fixed an undefined variable in the reference block.

## 0.5.2 - 2020-08-22

🐛 Fixed an `IndexError` in `container_plugin`, when there is no newline on the closing tag line.

## 0.5.1 - 2020-08-21

⬆️ UPGRADE: attrs -> v20

This is not breaking, since it only deprecates Python 3.4 (see [CHANGELOG.rst](https://github.com/python-attrs/attrs/blob/master/CHANGELOG.rst))

## 0.5.0 - 2020-08-18

### Added ✨

- `deflist` and `dollarmath` plugins (see [plugins list](https://markdown-it-py.readthedocs.io/en/latest/plugins.html)).

### Improved 👌

- Added benchmarking tests and CI (see <https://executablebooks.github.io/markdown-it-py/dev/bench/>)
- Improved performance of computing ordinals (=> 10-15% parsing speed increase).
  Thanks to [@sildar](https://github.com/sildar)!

### Fixed 🐛

- Stopped empty lines at the end of the document, after certain list blocks, raising an exception (#36).
- Allow myst-role to accept names containing digits (0-9).

## 0.4.9 - 2020-08-11

### Added ✨

- `containers` plugin (see [plugins list](https://markdown-it-py.readthedocs.io/en/latest/plugins.html))

### Documented 📚

- Plugins and improved contributing section
