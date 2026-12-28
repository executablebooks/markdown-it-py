---
jupytext:
  formats: ipynb,md:myst
  text_representation:
    extension: .md
    format_name: myst
    format_version: '0.8'
    jupytext_version: 1.4.2
kernelspec:
  display_name: Python 3
  language: python
  name: python3
---

# Using `markdown_it`

> This document can be opened to execute with [Jupytext](https://jupytext.readthedocs.io)!

markdown-it-py may be used as an API *via* the [`markdown-it-py`](https://pypi.org/project/markdown-it-py/) package.

The raw text is first parsed to syntax 'tokens',
then these are converted to other formats using 'renderers'.

+++

## Quick-Start

The simplest way to understand how text will be parsed is using:

```{jupyter-execute}
from pprint import pprint
from markdown_it import MarkdownIt
```

```{jupyter-execute}
md = MarkdownIt()
md.render("some *text*")
```

```{jupyter-execute}
for token in md.parse("some *text*"):
    print(token)
    print()
```

## The Parser

+++

The `MarkdownIt` class is instantiated with parsing configuration options,
dictating the syntax rules and additional options for the parser and renderer.
You can define this configuration *via* directly supplying a dictionary or a preset name:

- `zero`: This configures the minimum components to parse text (i.e. just paragraphs and text)
- `commonmark` (default): This configures the parser to strictly comply with the [CommonMark specification](https://spec.commonmark.org/).
- `js-default`: This is the default in the JavaScript version.
  Compared to `commonmark`, it disables HTML parsing and enables the table and strikethrough components.
- `gfm-like`: This configures the parser to approximately comply with the [GitHub Flavored Markdown specification](https://github.github.com/gfm/).
  Compared to `commonmark`, it enables the table, strikethrough and linkify components.
  **Important**, to use this configuration you must have `linkify-it-py` installed.
- `gfm-like2`: Builds on `gfm-like` and additionally enables task lists (`- [x] done`),
  GitHub-style alerts (`> [!NOTE]`), and single-tilde strikethrough (`~text~`).
  **Important**, to use this configuration you must have `linkify-it-py` installed.

For [task list markers](https://github.github.com/gfm/#task-list-items-extension-),
`gfm-like2` uses the [GFM definition of whitespace](https://github.github.com/gfm/#whitespace-character)
inside an unchecked box and after the marker.
This includes a line break within the same paragraph.

```markdown
- [x]
  done
```

Here `gfm-like2` renders a checked task, just as it does for `- [x] done`.
GitHub and JavaScript's `markdown-it` with `markdown-it-task-lists` render
`[x]` as plain text in the two-line example.
For consistent rendering across these parsers, put the marker and the start of the text on the same line.

The `xhtmlOut` option controls self-closing tags, including task-list checkbox inputs.
It defaults to `True` in `commonmark`, `gfm-like`, and `gfm-like2`.
Set it to `False` to render HTML-style void tags such as `<input>` instead of `<input />`.

```{jupyter-execute}
from markdown_it.presets import zero
zero.make()
```

In a custom preset's `components`, an empty `rules` list for `core`, `block` or `inline` disables all rules in that component.
The same applies to the `inline` component's `rules2` list of post-processing rules; other keys are ignored.
Omitting either list leaves the corresponding rules unchanged.
An empty `core` or `block` list leaves nothing to parse a document with, as in markdown-it JS:
`render` then returns an empty string (`core`) or raises an error for any non-blank input (`block`).

```{jupyter-execute}
md = MarkdownIt("zero")
md.options
```

You can also override specific options:

```{jupyter-execute}
md = MarkdownIt("zero", {"maxNesting": 99})
md.options
```

```{jupyter-execute}
pprint(md.get_active_rules())
```

You can find all the parsing rules in the source code:
`parser_core.py`, `parser_block.py`,
`parser_inline.py`.

```{jupyter-execute}
pprint(md.get_all_rules())
```

Any of the parsing rules can be enabled/disabled, and these methods are "chainable":

```{jupyter-execute}
md.render("- __*emphasise this*__")
```

```{jupyter-execute}
md.enable(["list", "emphasis"]).render("- __*emphasise this*__")
```

You can temporarily modify rules with the `reset_rules` context manager.
It restores the previously active rules even if an exception leaves the block.

```{jupyter-execute}
with md.reset_rules():
    md.disable("emphasis")
    print(md.render("__*emphasise this*__"))
md.render("__*emphasise this*__")
```

Additionally `renderInline` runs the parser with all block syntax rules disabled.

```{jupyter-execute}
md.renderInline("__*emphasise this*__")
```

(md/parsing-rules)=
### Parsing rules

`get_all_rules()` groups the built-in rules into four chains: `core`, `block`, `inline`, and `inline2`.
The `core` chain runs first and drives the others: its `block` rule runs the `block` chain,
and its `inline` rule runs the `inline` chain, then `inline2`, on each inline token.
Within each table below, the rules are listed in execution order:
`core` and `inline2` rules run one after another, while `block` and `inline` rules are tried in that order at each position, and the first one that matches wins.
Rules are toggled as a whole by name: for example, `heading` covers all ATX heading levels (`#` through `######`) and `lheading` covers Setext headings (`===` and `---`), without per-level options on the built-in rule.
`enable()` and `disable()` apply to every chain that contains a given name (for instance, `emphasis`, `strikethrough`, and `linkify` each span two chains).

Some rules also depend on parser options even when the rule is enabled:
`html` (`html_block`, `html_inline`),
`breaks` (`newline`),
`linkify` together with `linkify-it-py` (`linkify`),
`typographer` (`replacements`, `smartquotes`),
`tasklists` (`list`),
`alerts` (`blockquote`),
and `strikethrough_single_tilde` (`strikethrough`).
Rendered HTML examples below use the default `commonmark` preset (`xhtmlOut=True`), or `gfm-like` for GFM rules (`table`, `strikethrough`, `linkify`).
The HTML is abbreviated: newlines between tags are left out, inline examples omit the surrounding `<p>`, and `...` stands for elided content.

#### Block rules (`block`)

| Rule | Description | Example | Rendered HTML | Specification |
| --- | --- | --- | --- | --- |
| `table` | GFM pipe tables (enabled in `js-default`, `gfm-like`, `gfm-like2`) | `a \| b`, `--- \| ---`, `1 \| 2` | `<table><thead>...</thead><tbody>...</tbody></table>` | [GFM Tables](https://github.github.com/gfm/#tables-extension-) |
| `code` | Indented code blocks (4 spaces or a tab) | `    code` | `<pre><code>code\n</code></pre>` | [CommonMark Indented code blocks](https://spec.commonmark.org/0.31.2/#indented-code-blocks) |
| `fence` | Fenced code blocks (`~~~` or `` ``` ``) with optional info string | `` ```python `` ... `` ``` `` | `<pre><code class="language-python">...</code></pre>` | [CommonMark Fenced code blocks](https://spec.commonmark.org/0.31.2/#fenced-code-blocks) |
| `blockquote` | Block quotes (`>`); also handles GitHub alerts (`> [!NOTE]`) when `alerts=True` | `> quote` | `<blockquote><p>quote</p></blockquote>` | [CommonMark Block quotes](https://spec.commonmark.org/0.31.2/#block-quotes) |
| `hr` | Thematic breaks (`---`, `***`, `___`) | `---` | `<hr />` | [CommonMark Thematic breaks](https://spec.commonmark.org/0.31.2/#thematic-breaks) |
| `list` | Ordered (`1.`) and unordered (`-`, `*`, `+`) lists; also handles task lists (`- [x]`) when `tasklists=True` | `- item` | `<ul><li>item</li></ul>` | [CommonMark Lists](https://spec.commonmark.org/0.31.2/#lists) |
| `reference` | Link reference definitions stored in `env["references"]` (no direct HTML output) | `[id]: https://example.com` | *(none; used by `link` / `image`)* | [CommonMark Link reference definitions](https://spec.commonmark.org/0.31.2/#link-reference-definitions) |
| `html_block` | Raw block-level HTML (also requires `html=True`) | `<div>hi</div>` | `<div>hi</div>` | [CommonMark HTML blocks](https://spec.commonmark.org/0.31.2/#html-blocks) |
| `heading` | ATX headings (`#` through `######`, levels 1–6) | `# Title` | `<h1>Title</h1>` | [CommonMark ATX headings](https://spec.commonmark.org/0.31.2/#atx-headings) |
| `lheading` | Setext headings underlined with `===` (level 1) or `---` (level 2) | `Title` underlined with `===` | `<h1>Title</h1>` | [CommonMark Setext headings](https://spec.commonmark.org/0.31.2/#setext-headings) |
| `paragraph` | Fallback rule for paragraphs (disabling it raises `RuntimeError` if no other block rule matches) | `hello` | `<p>hello</p>` | [CommonMark Paragraphs](https://spec.commonmark.org/0.31.2/#paragraphs) |

#### Inline rules (`inline`)

| Rule | Description | Example | Rendered HTML | Specification |
| --- | --- | --- | --- | --- |
| `text` | Plain text between inline markup characters | `hello` | `hello` | [CommonMark Textual content](https://spec.commonmark.org/0.31.2/#textual-content) |
| `linkify` | Inline autolinking for URLs with a scheme (requires `linkify=True` and `linkify-it-py`; see [](md/linkify)) | `https://example.com` | `<a href="https://example.com">https://example.com</a>` | [GFM Autolinks](https://github.github.com/gfm/#autolinks-extension-) |
| `newline` | Soft line breaks, and hard line breaks from two or more trailing spaces (a backslash hard break is handled by `escape`); soft breaks render as `<br />` when `breaks=True` | `a  \nb` | `a<br />\nb` | [CommonMark Hard](https://spec.commonmark.org/0.31.2/#hard-line-breaks) and [Soft line breaks](https://spec.commonmark.org/0.31.2/#soft-line-breaks) |
| `escape` | Backslash escapes for ASCII punctuation, and hard line breaks from a backslash at the end of a line | `\*text\*` | `*text*` | [CommonMark Backslash escapes](https://spec.commonmark.org/0.31.2/#backslash-escapes) |
| `backticks` | Inline code spans delimited by backticks | `` `code` `` | `<code>code</code>` | [CommonMark Code spans](https://spec.commonmark.org/0.31.2/#code-spans) |
| `strikethrough` | GFM strikethrough (`~~text~~`, or `~text~` when `strikethrough_single_tilde=True`; paired with `inline2` `strikethrough`) | `~~del~~` | `<s>del</s>` | [GFM Strikethrough](https://github.github.com/gfm/#strikethrough-extension-) |
| `emphasis` | Emphasis (`*`, `_`) and strong emphasis (`**`, `__`); paired with `inline2` `emphasis` | `*em* **strong**` | `<em>em</em> <strong>strong</strong>` | [CommonMark Emphasis and strong emphasis](https://spec.commonmark.org/0.31.2/#emphasis-and-strong-emphasis) |
| `link` | Inline, reference, and shortcut links | `[a](https://example.com)` | `<a href="https://example.com">a</a>` | [CommonMark Links](https://spec.commonmark.org/0.31.2/#links) |
| `image` | Inline and reference images | `![alt](img.png)` | `<img src="img.png" alt="alt" />` | [CommonMark Images](https://spec.commonmark.org/0.31.2/#images) |
| `autolink` | Angle-bracket URI and email autolinks | `<https://example.com>` | `<a href="https://example.com">https://example.com</a>` | [CommonMark Autolinks](https://spec.commonmark.org/0.31.2/#autolinks) |
| `html_inline` | Raw inline HTML tags, comments, processing instructions, declarations, and CDATA (also requires `html=True`) | `<span>hi</span>` | `<span>hi</span>` | [CommonMark Raw HTML](https://spec.commonmark.org/0.31.2/#raw-html) |
| `entity` | Named HTML5 entities and numeric character references | `&copy; &#35;` | `© #` | [CommonMark Entity and numeric character references](https://spec.commonmark.org/0.31.2/#entity-and-numeric-character-references) |

#### Inline post-processing rules (`inline2`)

These rules run after `inline` tokenization to resolve paired delimiters and clean up unmatched markers.

| Rule | Description |
| --- | --- |
| `balance_pairs` | Pairs opening and closing delimiter runs collected during inline tokenization |
| `strikethrough` | Turns matched `~` delimiter pairs into `s_open` / `s_close` (`<s>`) tokens |
| `emphasis` | Turns matched `*` / `_` delimiter pairs into `em_open` / `em_close` (`<em>`) and `strong_open` / `strong_close` (`<strong>`) tokens |
| `fragments_join` | Merges adjacent `text` tokens left over from unmatched delimiters |

#### Core rules (`core`)

These top-level rules orchestrate parsing and post-process the token stream (see [](md/data-flow)).

| Rule | Description |
| --- | --- |
| `normalize` | Normalizes line endings (`\r\n` / `\r` to `\n`) and replaces NULL characters with U+FFFD ([CommonMark Characters and lines](https://spec.commonmark.org/0.31.2/#characters-and-lines), [Insecure characters](https://spec.commonmark.org/0.31.2/#insecure-characters)) |
| `block` | Runs the `block` chain to produce top-level block tokens |
| `inline` | Runs the `inline` and `inline2` chains on each `inline` block token |
| `linkify` | Scans `text` tokens for bare URLs and emails (e.g. `example.com`) when `linkify=True` and `linkify-it-py` is installed (see [](md/linkify)) |
| `replacements` | Applies typographic text replacements when `typographer=True` (see [](md/typographic-components)) |
| `smartquotes` | Converts straight quotes to curly quotes when `typographer=True` (see [](md/typographic-components)) |
| `text_join` | Joins adjacent `text` and `text_special` tokens into single `text` tokens after inline parsing |

### Syntax highlighting

The `highlight` option accepts a callback `(code, language, attrs) -> str` for
fenced code blocks. Its HTML is normally wrapped in `<pre><code>`, unless it
starts with `<pre`. Returning an empty string uses the default escaped code.

When a highlighter supplies a complete HTML block, such as Pygments' default
`<div class="highlight">` wrapper, set `highlight_verbatim=True`:

```python
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound


def highlight_code(code: str, language: str, attrs: str) -> str:
    try:
        lexer = get_lexer_by_name(language)
    except ClassNotFound:
        return ""
    return highlight(code, lexer, HtmlFormatter())


md = MarkdownIt("commonmark", {"highlight": highlight_code, "highlight_verbatim": True})
```

This Python-only option defaults to `False`. When enabled, a non-empty callback
result is returned exactly as supplied, including its line endings; no wrapper,
language class or newline is added (a result that starts with `<pre` also gets
no newline). Token attributes set by plugins, such as an `{#id .class}` block
from the mdit-py-plugins attributes plugin, are not applied either: the callback
receives only the code, the language name and the rest of the info string.
The callback is responsible for escaping code in its HTML.
An empty result, or no callback, still uses the usual escaped `<pre><code>` output.

(md/typographic-components)=
### Typographic components

The `smartquotes` and `replacements` components are intended to improve typography:

`smartquotes` will convert basic quote marks to their opening and closing variants:

- 'single quotes' -> ‘single quotes’
- "double quotes" -> “double quotes”

`replacements` will replace particular text constructs:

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

Both of these components require typography to be turned on, as well as the components enabled:

```{jupyter-execute}
md = MarkdownIt("commonmark", {"typographer": True})
md.enable(["replacements", "smartquotes"])
md.render("'single quotes' (c)")
```

(md/linkify)=
### Linkify

The `linkify` component requires that [linkify-it-py](https://github.com/tsutsu3/linkify-it-py) be installed (e.g. *via* `pip install markdown-it-py[linkify]`).
This allows URI autolinks to be identified, without the need for enclosing in `<>` brackets:

```{jupyter-execute}
md = MarkdownIt("commonmark", {"linkify": True})
md.enable(["linkify"])
md.render("github.com")
```

### Plugins load

Plugins load collections of additional syntax rules and render methods into the parser.
A number of useful plugins are available in [`mdit_py_plugins`](https://github.com/executablebooks/mdit-py-plugins) (see [the plugin list](./plugins.md)),
or you can create your own (following the [markdown-it design principles](./architecture.md)).

```{jupyter-execute}
from markdown_it import MarkdownIt
import mdit_py_plugins
from mdit_py_plugins.front_matter import front_matter_plugin
from mdit_py_plugins.footnote import footnote_plugin

md = (
    MarkdownIt()
    .use(front_matter_plugin)
    .use(footnote_plugin)
    .enable('table')
)
text = ("""\
---
a: 1
---

a | b
- | -
1 | 2

A footnote [^1]

[^1]: some details
""")
print(md.render(text))
```

## The Token Stream

+++

Before rendering, the text is parsed to a flat token stream of block level syntax elements, with nesting defined by opening (1) and closing (-1) attributes:

```{jupyter-execute}
md = MarkdownIt("commonmark")
tokens = md.parse("""
Here's some *text*

1. a list

> a *quote*""")
[(t.type, t.nesting) for t in tokens]
```

Naturally all openings should eventually be closed,
such that:

```{jupyter-execute}
sum([t.nesting for t in tokens]) == 0
```

All tokens are the same class, which can also be created outside the parser:

```{jupyter-execute}
tokens[0]
```

```{jupyter-execute}
from markdown_it.token import Token
token = Token("paragraph_open", "p", 1, block=True, map=[1, 2])
token == tokens[0]
```

For tokens that are expected to have a source map, use `require_map()` to get it as a `list[int]`:

```{jupyter-execute}
token.require_map()
```

This returns the existing `map` list without copying it.
If `map` is `None`, it raises `ValueError` with the token type in the message.
The `map` attribute remains optional for tokens without source positions.

The `'inline'` type token contain the inline tokens as children:

```{jupyter-execute}
tokens[1]
```

You can serialize a token (and its children) to a JSONable dictionary using:

```{jupyter-execute}
print(tokens[1].as_dict())
```

This dictionary can also be deserialized:

```{jupyter-execute}
Token.from_dict(tokens[1].as_dict())
```

### Creating a syntax tree

```{versionchanged} 0.7.0
`nest_tokens` and `NestedTokens` are deprecated and replaced by `SyntaxTreeNode`.
```

In some use cases it may be useful to convert the token stream into a syntax tree,
with opening/closing tokens collapsed into a single token that contains children.

```{jupyter-execute}
from markdown_it.tree import SyntaxTreeNode

md = MarkdownIt("commonmark")
tokens = md.parse("""
# Header

Here's some text and an image ![title](image.png)

1. a **list**

> a *quote*
""")

node = SyntaxTreeNode(tokens)
print(node.pretty(indent=2, show_text=True))
```

You can then use methods to traverse the tree

```{jupyter-execute}
node.children
```

```{jupyter-execute}
print(node[0])
node[0].next_sibling
```

Use `node.to_tokens()` to recover the linear token stream after modifying the
tree's `children`, including those of inline and image nodes. The tree's
`children` are the source of truth: changes made directly to a token's
`children` list do not appear in the output. Unchanged tokens are reused, and a
token whose children were edited is returned as a copy, so `to_tokens()` does
not modify the token stream the tree was built from. Nodes do share their
`Token` objects with that stream, though, so setting a field such as
`node.token.content` changes both.

## Renderers

+++

After the token stream is generated, it's passed to a [renderer](https://github.com/executablebooks/markdown-it-py/tree/master/markdown_it/renderer.py).
It then plays all the tokens, passing each to a rule with the same name as token type.

Renderer rules are located in `md.renderer.rules` and are simple functions
with the same signature:

```python
def function(renderer, tokens, idx, options, env):
    return htmlResult
```

+++

You can inject render methods into the instantiated render class.

```{jupyter-execute}
md = MarkdownIt("commonmark")

def render_em_open(self, tokens, idx, options, env):
    return '<em class="myclass">'

md.add_render_rule("em_open", render_em_open)
md.render("*a*")
```

This is a slight change to the JS version, where the renderer argument is at the end.
Also `add_render_rule` method is specific to Python, rather than adding directly to the `md.renderer.rules`, this ensures the method is bound to the renderer.
Callable objects such as `functools.partial` are also supported, provided their remaining arguments follow the same renderer-first signature.

+++

You can also subclass a render and add the method there:

```{jupyter-execute}
from markdown_it.renderer import RendererHTML

class MyRenderer(RendererHTML):
    def em_open(self, tokens, idx, options, env):
        return '<em class="myclass">'

md = MarkdownIt("commonmark", renderer_cls=MyRenderer)
md.render("*a*")
```

`MarkdownIt` creates the renderer by calling `renderer_cls(self)`, passing the parser instance as a positional argument.
This differs from JavaScript, where the renderer is constructed with no arguments.
If you override `__init__` in a custom renderer, it must accept this parser argument; when subclassing `RendererHTML`, call `super().__init__(parser)` to initialise the render rules.
`RendererHTML` itself accepts an optional `parser=None` argument and does not use or store it, so `RendererHTML()` is also valid when rendering tokens directly.
The example above inherits this constructor unchanged.

Plugins can support multiple render types, using the `__output__` attribute (this is currently a Python only feature).

```{jupyter-execute}
from markdown_it.renderer import RendererHTML

class MyRenderer1(RendererHTML):
    __output__ = "html1"

class MyRenderer2(RendererHTML):
    __output__ = "html2"

def plugin(md):
    def render_em_open1(self, tokens, idx, options, env):
        return '<em class="myclass1">'
    def render_em_open2(self, tokens, idx, options, env):
        return '<em class="myclass2">'
    md.add_render_rule("em_open", render_em_open1, fmt="html1")
    md.add_render_rule("em_open", render_em_open2, fmt="html2")

md = MarkdownIt("commonmark", renderer_cls=MyRenderer1).use(plugin)
print(md.render("*a*"))

md = MarkdownIt("commonmark", renderer_cls=MyRenderer2).use(plugin)
print(md.render("*a*"))
```

Here's a more concrete example; let's replace images with vimeo links to player's iframe:

```{jupyter-execute}
import re
from markdown_it import MarkdownIt

vimeoRE = re.compile(r'^https?:\/\/(www\.)?vimeo.com\/(\d+)($|\/)')

def render_vimeo(self, tokens, idx, options, env):
    token = tokens[idx]

    if vimeoRE.match(token.attrs["src"]):

        ident = vimeoRE.match(token.attrs["src"])[2]

        return ('<div class="embed-responsive embed-responsive-16by9">\n' +
               '  <iframe class="embed-responsive-item" src="//player.vimeo.com/video/' +
                ident + '"></iframe>\n' +
               '</div>\n')
    return self.image(tokens, idx, options, env)

md = MarkdownIt("commonmark")
md.add_render_rule("image", render_vimeo)
print(md.render("![](https://www.vimeo.com/123)"))
```

Here is another example, how to add `target="_blank"` to all links:

```{jupyter-execute}
from markdown_it import MarkdownIt

def render_blank_link(self, tokens, idx, options, env):
    tokens[idx].attrSet("target", "_blank")

    # pass token to default renderer.
    return self.renderToken(tokens, idx, options, env)

md = MarkdownIt("commonmark")
md.add_render_rule("link_open", render_blank_link)
print(md.render("[a]\n\n[a]: b"))
```

(md/markdown-renderer)=

### Markdown renderer

You can also render a token stream directly to markdown via the `MDRenderer` class from [`mdformat`](https://github.com/hukkin/mdformat):

```python
from markdown_it import MarkdownIt
from mdformat.renderer import MDRenderer

md = MarkdownIt("commonmark")

source_markdown = """
Here's some *text*

1. a list

> a *quote*"""

tokens = md.parse(source_markdown)

renderer = MDRenderer()
options = {}
env = {}

output_markdown = renderer.render(tokens, options, env)
```

For other third-party renderers, and how to write your own, see [](md/third-party).
