Issue commonmark/cmark#383:
.
*****Hello*world****
.
<p>**<em><strong>Hello<em>world</em></strong></em></p>
.

Issue #246.  Double escaping in ALT
.
![&](#)
.
<p><img src="#" alt="&amp;" /></p>
.

Strip markdown in ALT tags
.
![*strip* [markdown __in__ alt](#)](#)
.
<p><img src="#" alt="strip markdown in alt" /></p>
.

Issue #55:
.
![test]

![test](foo bar)
.
<p>![test]</p>
<p>![test](foo bar)</p>
.


Reference labels: 'i̇θωkå'.toUpperCase() is 'İΘΩKÅ', but these should still be equivalent
.
[İϴΩKÅ]

[i̇θωkå]: /url
.
<p><a href="/url">İϴΩKÅ</a></p>
.


Reference labels: support ligatures (equivalent according to unicode case folding)
.
[ﬀﬁﬂ]

[fffifl]: /url
.
<p><a href="/url">ﬀﬁﬂ</a></p>
.

Reference can be interrupted by other rules
.
[foo]: /url 'title
 - - -
'

[foo]
.
<p>[foo]: /url 'title</p>
<hr />
<p>'</p>
<p>[foo]</p>
.

Escape character in link reference title doesn't escape newlines
.
[foo]: /url "
hello
\
\
\
world
"

[foo]
.
<p><a href="/url" title="
hello
\
\
\
world
">foo</a></p>
.

Issue #35. `<` should work as punctuation
.
an **(:**<br />
.
<p>an <strong>(:</strong><br /></p>
.


Should unescape only needed things in link destinations/titles:
.
[test](<\f\o\o\>\\>)

[test](foo "\\\"\b\a\r")
.
<p><a href="%5Cf%5Co%5Co%3E%5C">test</a></p>
<p><a href="foo" title="\&quot;\b\a\r">test</a></p>
.


Not a closing tag
.
</ 123>
.
<p>&lt;/ 123&gt;</p>
.



Escaping entities in links:
.
[](<&quot;> "&amp;&ouml;")

[](<\&quot;> "\&amp;\&ouml;")

[](<\\&quot;> "\\&quot;\\&ouml;")
.
<p><a href="%22" title="&amp;ö"></a></p>
<p><a href="&amp;quot;" title="&amp;amp;&amp;ouml;"></a></p>
<p><a href="%5C%22" title="\&quot;\ö"></a></p>
.


Checking combination of replaceEntities and unescapeMd:
.
~~~ &amp;&bad;\&amp;\\&amp;
just a funny little fence
~~~
.
<pre><code class="&amp;&amp;bad;&amp;amp;\&amp;">just a funny little fence
</code></pre>
.

Underscore between punctuation chars should be able to close emphasis.

.
_(hai)_.
.
<p><em>(hai)</em>.</p>
.

Regression test, should not match emphasis markers in different link tags:
.
[*b]() [c*]()
.
<p><a href="">*b</a> <a href="">c*</a></p>
.

Those are two separate blockquotes:
.
 - > foo
  > bar
.
<ul>
<li>
<blockquote>
<p>foo</p>
</blockquote>
</li>
</ul>
<blockquote>
<p>bar</p>
</blockquote>
.

Blockquote should terminate itself after paragraph continuation
.
- list
    > blockquote
blockquote continuation
    - next list item
.
<ul>
<li>list
<blockquote>
<p>blockquote
blockquote continuation</p>
</blockquote>
<ul>
<li>next list item</li>
</ul>
</li>
</ul>
.

Regression test (code block + regular paragraph)
.
>     foo
> bar
.
<blockquote>
<pre><code>foo
</code></pre>
<p>bar</p>
</blockquote>
.

Regression test (tabs in lists, #830)
.
1. asd
    2. asd

---

1. asd
	2. asd
.
<ol>
<li>asd
2. asd</li>
</ol>
<hr />
<ol>
<li>asd
2. asd</li>
</ol>
.

Blockquotes inside indented lists should terminate correctly
.
   - a
     > b
     ```
     c
     ```
   - d
.
<ul>
<li>a
<blockquote>
<p>b</p>
</blockquote>
<pre><code>c
</code></pre>
</li>
<li>d</li>
</ul>
.

Don't output empty class here:
.
```&#x20;
test
```
.
<pre><code>test
</code></pre>
.

Setext header text supports lazy continuations:
.
 - foo
bar
   ===
.
<ul>
<li>
<h1>foo
bar</h1>
</li>
</ul>
.

But setext header underline doesn't:
.
 - foo
   bar
  ===
.
<ul>
<li>foo
bar
===</li>
</ul>
.

Tabs should be stripped from the beginning of the line
.
 foo
 bar
	baz
.
<p>foo
bar
baz</p>
.

Tabs should not cause hardbreak, EOL tabs aren't stripped in commonmark 0.27
.
foo1	
foo2    
bar
.
<p>foo1	
foo2<br />
bar</p>
.

List item terminating quote should not be paragraph continuation
.
1. foo
   > quote
2. bar
.
<ol>
<li>foo
<blockquote>
<p>quote</p>
</blockquote>
</li>
<li>bar</li>
</ol>
.

Escaped space is not allowed in link destination, commonmark/CommonMark#493.
.
[link](a\ b)
.
<p>[link](a\ b)</p>
.

Link destination cannot contain '<'
.
[](<foo<bar>)

[](<foo\<bar>)
.
<p>[](&lt;foo<bar>)</p>
<p><a href="foo%3Cbar"></a></p>
.

Link title cannot contain '(' when opened with it
.
[](url (xxx())

[](url (xxx\())
.
<p>[](url (xxx())</p>
<p><a href="url" title="xxx("></a></p>
.

Allow EOL in processing instructions, commonmark/commonmark.js#196.
.
a <?
?>
.
<p>a <?
?></p>
.

Allow meta tag in an inline context, commonmark/commonmark-spec#527.
.
City:
<span itemprop="contentLocation" itemscope itemtype="https://schema.org/City">
  <meta itemprop="name" content="Springfield">
</span>
.
<p>City:
<span itemprop="contentLocation" itemscope itemtype="https://schema.org/City">
<meta itemprop="name" content="Springfield">
</span></p>
.

Coverage. Directive can terminate paragraph.
.
a
<?php
.
<p>a</p>
<?php
.


Coverage. Nested email autolink (silent mode)
.
*<foo@bar.com>*
.
<p><em><a href="mailto:foo@bar.com">foo@bar.com</a></em></p>
.


Coverage. Unpaired nested backtick (silent mode)
.
*`foo*
.
<p><em>`foo</em></p>
.


Coverage. Should continue scanning after closing "```" despite cache
.
```aaa``bbb``ccc```ddd``eee``
.
<p><code>aaa``bbb``ccc</code>ddd<code>eee</code></p>
.


Coverage. Entities.
.
*&*

*&#x20;*

*&amp;*
.
<p><em>&amp;</em></p>
<p><em> </em></p>
<p><em>&amp;</em></p>
.


Coverage. Escape.
.
*\a*
.
<p><em>\a</em></p>
.


Coverage. parseLinkDestination
.
[foo](<
bar>)

[foo](<bar)
.
<p>[foo](&lt;
bar&gt;)</p>
<p>[foo](&lt;bar)</p>
.


Coverage. parseLinkTitle
.
[foo](bar "ba)

[foo](bar "ba\
z")
.
<p>[foo](bar &quot;ba)</p>
<p><a href="bar" title="ba\
z">foo</a></p>
.


Coverage. Image
.
![test]( x )
.
<p><img src="x" alt="test" /></p>
.
.
![test][foo]

[bar]: 123
.
<p>![test][foo]</p>
.
.
![test][[[

[bar]: 123
.
<p>![test][[[</p>
.
.
![test](
.
<p>![test](</p>
.


Coverage. Link
.
[test](
.
<p>[test](</p>
.


Coverage. Reference
.
[
test\
]: 123
foo
bar
.
<p>foo
bar</p>
.
.
[
test
]
.
<p>[
test
]</p>
.
.
> [foo]: bar
[foo]
.
<blockquote>
<p><a href="bar">foo</a></p>
</blockquote>
.

Indented text after a reference definition continues the paragraph, not after a blank line (CommonMark 4.7)
.
[r]: /u
    indented

[s]: /v

    code
.
<p>indented</p>
<pre><code>code
</code></pre>
.

A lazy line after a quoted reference definition stays in the block quote
.
> [r]: /u
lazy

[r]
.
<blockquote>
<p>lazy</p>
</blockquote>
<p><a href="/u">r</a></p>
.

A lazy line after a reference definition stays in the list item
.
- [r]: /u
lazy
- next
.
<ul>
<li>lazy</li>
<li>next</li>
</ul>
.

An ordered list that does not start at 1 cannot interrupt a reference definition
.
[r]: /u
2. x
.
<p>2. x</p>
.

A complete inline tag cannot interrupt a reference definition (HTML block type 7)
.
[r]: /u
<span>
.
<p><span></p>
.

Indented lazy lines after a quoted reference definition are paragraph text
.
> [r]: /u
    # h

> [r]: /u
    ***

> [r]: /u
    ```

> [r]: /u
    <div>

> [r]: /u
    - x
.
<blockquote>
<p># h</p>
</blockquote>
<blockquote>
<p>***</p>
</blockquote>
<blockquote>
<p>```</p>
</blockquote>
<blockquote>
<p><div></p>
</blockquote>
<blockquote>
<p>- x</p>
</blockquote>
.

A reference definition and a setext heading may follow with indentation
.
[r]: /u
    [s]: /v
    text
===

[r] [s]
.
<h1>text</h1>
<p><a href="/u">r</a> <a href="/v">s</a></p>
.

Coverage. Tabs in blockquotes.
.
>		test

 >		test

  >		test

> ---
>		test

 > ---
 >		test

  > ---
  >		test

>			test

 >			test

  >			test

> ---
>			test

 > ---
 >			test

  > ---
  >			test
.
<blockquote>
<pre><code>  test
</code></pre>
</blockquote>
<blockquote>
<pre><code> test
</code></pre>
</blockquote>
<blockquote>
<pre><code>test
</code></pre>
</blockquote>
<blockquote>
<hr />
<pre><code>  test
</code></pre>
</blockquote>
<blockquote>
<hr />
<pre><code> test
</code></pre>
</blockquote>
<blockquote>
<hr />
<pre><code>test
</code></pre>
</blockquote>
<blockquote>
<pre><code>  	test
</code></pre>
</blockquote>
<blockquote>
<pre><code> 	test
</code></pre>
</blockquote>
<blockquote>
<pre><code>	test
</code></pre>
</blockquote>
<blockquote>
<hr />
<pre><code>  	test
</code></pre>
</blockquote>
<blockquote>
<hr />
<pre><code> 	test
</code></pre>
</blockquote>
<blockquote>
<hr />
<pre><code>	test
</code></pre>
</blockquote>
.

Coverage. Tabs in lists.
.
1. 	foo

	     bar
.
<ol>
<li>
<p>foo</p>
<pre><code> bar
</code></pre>
</li>
</ol>
.

Coverage. Various tags not interrupting blockquotes because of indentation:
.
> foo
    - - - -

> foo
    # not a heading
.
<blockquote>
<p>foo
- - - -</p>
</blockquote>
<blockquote>
<p>foo
# not a heading</p>
</blockquote>
.

Coverage, entities with code > 10FFFF. Made this way for compatibility with commonmark.js.
.
&#x110000;

&#x1100000;
.
<p>�</p>
<p>&amp;#x1100000;</p>
.

Issue #696. Blockquotes should remember their level.
.
>>> foo
bar
>>> baz
.
<blockquote>
<blockquote>
<blockquote>
<p>foo
bar
baz</p>
</blockquote>
</blockquote>
</blockquote>
.

Issue #696. Blockquotes should stop when outdented from a list.
.
1. >>> foo
   bar
baz
   >>> foo
  >>> bar
   >>> baz
.
<ol>
<li>
<blockquote>
<blockquote>
<blockquote>
<p>foo
bar
baz
foo</p>
</blockquote>
</blockquote>
</blockquote>
</li>
</ol>
<blockquote>
<blockquote>
<blockquote>
<p>bar
baz</p>
</blockquote>
</blockquote>
</blockquote>
.

Newline in image description
.
There is a newline in this image ![here
it is](https://github.com/executablebooks/)
.
<p>There is a newline in this image <img src="https://github.com/executablebooks/" alt="here
it is" /></p>
.

Issue #772. Header rule should not interfere with html tags.
.
<!--
==
-->

<pre>
==
</pre>
.
<!--
==
-->
<pre>
==
</pre>
.

Issue #205.  Space in link destination generates IndexError
.
[Contact](http:// mail.com)

[Contact](mailto: mail@mail.com)
.
<p>[Contact](http:// mail.com)</p>
<p>[Contact](mailto: mail@mail.com)</p>
.

Issue #204. Combination of blockquotes, list and newlines causes an IndexError
.
> QUOTE
+ UNORDERED LIST ITEM
  > INDENTED QUOTE



.
<blockquote>
<p>QUOTE</p>
</blockquote>
<ul>
<li>UNORDERED LIST ITEM
<blockquote>
<p>INDENTED QUOTE</p>
</blockquote>
</li>
</ul>
.

Hardbreak in image description
.
![foo\
bar](/url)
.
<p><img src="/url" alt="foo
bar" /></p>
.

Inline HTML in image description
.
![a<b>c](/url)
.
<p><img src="/url" alt="a&lt;b&gt;c" /></p>
.

Code in image description (markdown-it#1142)
.
![foo *bar* `baz` bla](image.png)
.
<p><img src="image.png" alt="foo bar baz bla" /></p>
.

Unclosed link labels must not suppress a later code span (#438).
.
[foo `bar` baz`
.
<p>[foo <code>bar</code> baz`</p>
.

Unclosed image labels must not suppress a later code span (#438).
.
![alt `code` x`
.
<p>![alt <code>code</code> x`</p>
.

A longer backtick run outside a link label must not close a shorter opener.
.
[`](``)
.
<p><a href="%60%60">`</a></p>
.

A code span opener inside a valid link label must not pair with a longer run outside the link.
.
[`a](/x)``b
.
<p><a href="/x">`a</a>``b</p>
.

Code spans still take precedence over links when the closer follows the label.
.
[foo `bar](/url)` baz
.
<p>[foo <code>bar](/url)</code> baz</p>
.

No stripping when a code span is all spaces (CommonMark 0.31.2 6.1).
.
`   `
.
<p><code>   </code></p>
.

A code span holding a tab between single spaces is not all spaces, so one space is stripped from each side.
.
` 	 `
.
<p><code>	</code></p>
.

A no-break space is not a space, so a code span holding one between single spaces is not all spaces and one space is stripped from each side.
.
`   `
.
<p><code> </code></p>
.

Issue #1144. Comment HTML block (type 2) must not end on a blank line inside a list
.
1. item

    <!--
    a

    b
    -->
    c
.
<ol>
<li>
<p>item</p>
 <!--
 a

 b
 -->
<p>c</p>
</li>
</ol>
.

Issue #1144. Comment HTML block spanning a blank line inside a blockquote
.
> <!--
> a
>
> b
> -->
> c
.
<blockquote>
<!--
a

b
-->
<p>c</p>
</blockquote>
.

HTML block type 4 (declaration) starts with `<!` plus any ASCII letter, not only uppercase (CommonMark 4.6, start condition 4). A lowercase declaration must interrupt a paragraph.
.
foo
<!bar baz>
.
<p>foo</p>
<!bar baz>
.

Backslash before a space (CommonMark 0.31.2 6.1) keeps the backslash literal and
does not consume the space, so two trailing spaces still form a hard line break (6.7)
.
a\  
b
.
<p>a\<br />
b</p>
.
