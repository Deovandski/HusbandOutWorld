"""The Markdown copies of the translated pages (tools/mdtwin.py)."""
import pytest

from mdtwin import page_markdown


def md(body, title='T', base='https://x.test'):
    return page_markdown(f'<html><head><title>{title}</title></head><body><nav>menu</nav><article class="content">{body}</article></body></html>', base)[1].rstrip('\n')


def test_the_title_is_the_pages_heading():
    page = '<html><title>Tab</title><article><h1>The  <em>big</em> one</h1><p>x</p></article></html>'
    assert page_markdown(page) == ('The *big* one', '# The *big* one\n\nx\n')
    assert page_markdown('<html><title> Tab </title><p>x</p></html>') == ('Tab', '')


@pytest.mark.parametrize('html, text', [
    ('<p>a <strong>b</strong> <i>c</i> <code>d</code></p>', 'a **b** *c* `d`'),
    ('<p><a href="/lore/">in</a> <a href="https://y.test/">out</a> <a href="#x">here</a></p>', '[in](https://x.test/lore/) [out](https://y.test/) here'),
    ('<p>one<br>two</p>', 'one  \ntwo'),
    ('<p><img src="/a.webp" alt="A"></p>', '![A](https://x.test/a.webp)'),
    ('<a href="/a.jpg"><img src="/a.webp" alt="A"></a>', '![A](https://x.test/a.webp)'),
    ('<a class="card" href="/lore/"><span>Lore</span></a>', '[Lore](https://x.test/lore/)'),
    ('<ul><li>a<ul><li>b</li></ul></li><li>c</li></ul>', '- a\n  - b\n- c'),
    ('<ol><li>a</li><li>b</li></ol>', '1. a\n2. b'),
    ('<blockquote><p>a</p><p>b</p></blockquote>', '> a\n>\n> b'),
    ('<blockquote>alone</blockquote>', '> alone'),
    ('<table><tr><th>a</th><th>b</th></tr><tr><td>1|2</td></tr></table>', '| a | b |\n| --- | --- |\n| 1\\|2 |  |'),
    ('<hr>', '---'),
    ('<figure><img src="/a.webp" alt="A"><figcaption>Cap</figcaption></figure>', '![A](https://x.test/a.webp)\n\n*Cap*'),
    ('<div>loose<h2>H</h2></div>', 'loose\n\n## H'),
])
def test_html_becomes_markdown(html, text):
    assert md(html) == text


def test_what_is_only_for_the_eyes_stays_out():
    assert md('<p>keep<button>press</button></p><script>x()</script><div class="toc"><p>t</p></div><p hidden>h</p><p class="bts-label">B</p><ul></ul>') == 'keep'


def test_behind_the_scenes_is_fenced():
    got = md('<div class="layer bts"><p>secret</p></div><div class="layer bts"></div><div class="layer public"><p>open</p></div>')
    assert got.split('\n\n') == ["<!-- BEHIND THE SCENES: the author's full notes, contains spoilers -->", 'secret', '<!-- /BEHIND THE SCENES -->', 'open']
