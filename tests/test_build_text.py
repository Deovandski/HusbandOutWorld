"""What tools/build.py does to the author's text on its way to a page."""
import base64
import io
import json
import os

import pytest
from PIL import Image

import build as B


@pytest.fixture
def media(tmp_path):
    return B.Media(str(tmp_path / 'out'), str(tmp_path / 'cache'))


def picture(path, size=(900, 300), mode='RGB'):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.new(mode, size).save(path)
    return str(path)


# ------------------------------------------------------------------ headings and names

def test_addresses_and_headings():
    assert B.slugify('Café & Sún (Old)') == 'cafe-sun-old' and B.slugify('???') == 'section'
    assert B.clean_heading('**--Food--** ![x](y.png)\\') == '--Food--' and B.is_category('**--Food—**') and not B.is_category('Food')
    assert B.category_name('**--Food—**') == 'Food'


def test_sorted_a_to_z_without_case_accents_or_marks():
    assert sorted(["Harry's Journey", 'Égua', 'harry', 'Zico', 'apple'], key=B.alpha_key) == ['apple', 'Égua', 'harry', "Harry's Journey", 'Zico']


def test_how_alike_two_names_are():
    assert B.name_score('Sigil Ring', 'sigil-rings') == .98 and B.name_score('Peeta (young)', 'peeta') == 1 and B.name_score('', 'x') == 0
    assert B.name_score('Forway city emblem', 'Forway') == .9 and B.name_score('Sanbi', 'Gandew') < .5


def test_roman_numbers():
    assert [B.roman(n) for n in ('I', 'iv', 'IX', 'xiv', 'XC')] == [1, 4, 9, 14, 90]


# ------------------------------------------------------------------ the display fixes

def test_a_legacy_file_is_read_with_its_fixes(tmp_path, monkeypatch, capsys):
    (tmp_path / 'a.md').write_text('The wold is big. (See World Lore Q&A › World Map, W1.)')
    monkeypatch.setattr(B, 'ROOT', str(tmp_path))
    monkeypatch.setattr(B, 'FIXES', {'a.md': [{'find': 'wold', 'replace': 'world'}, {'find': 'gone', 'replace': ''}]})
    assert B.read_legacy(str(tmp_path / 'a.md')).strip() == 'The world is big.'
    assert "fix not found in a.md: 'gone'" in capsys.readouterr().err


def test_typos_are_whole_words(monkeypatch):
    monkeypatch.setattr(B, 'TYPOS', {'global': {'teh': 'the'}, 'a.md': {'x x': 'x'}})
    assert B.fix_typos('teh teher x x', 'a.md') == 'the teher x' and B.fix_typos('x x', 'b.md') == 'x x'


# ------------------------------------------------------------------ the short texts

def test_a_blurb_ends_on_a_sentence_or_on_a_word():
    first = 'A first sentence that is long enough to stand by itself, right here.'
    assert B.first_sentences(f'**{first}** And a [second](x) one.', 80) == first
    assert B.first_sentences('word ' * 50, 22) == 'word word word word…' and B.first_sentences('# Short\n\n![no](a.png)') == 'Short'


def test_a_blurb_starts_with_real_sentences():
    md = '# Title\n![a](b.png)\n* **Isekai History**\n* ### None\n- TBD\n* ![a](b.png)\n---\nReal text.\n- Size: 2 cm\n- Done!'
    assert B.prose_only(md) == 'Real text.\n- Size: 2 cm\n- Done!' and B.bullets_as_sentences(B.prose_only(md)) == 'Real text.\nSize: 2 cm.\nDone!'


def test_every_line_of_a_novel_is_a_paragraph():
    assert B.one_paragraph_per_line(['One.  ', 'Two.\\', 'Three', 'goes on.', '']) == 'One.\n\nTwo.\n\nThree\ngoes on.'


def test_sizes_in_words():
    assert [B.size_label(n) for n in (5, 1600, 2_340_000)] == ['1 KB', '2 KB', '2.3 MB']


# ------------------------------------------------------------------ addresses

def test_links_follow_the_base_path(monkeypatch):
    page = '<a href="/lore/"><img src="/m.webp"></a><a href="//x.org">x</a><a href="Legacy/a.md">r</a><meta http-equiv="refresh" content="0; url=/new/">'
    assert B.with_base(page) == page.replace('"Legacy/a.md', f'"{B.GH_BLOB}Legacy/a.md')
    monkeypatch.setattr(B, 'BASE', '/Repo')
    out = B.with_base(page)
    assert 'href="/Repo/lore/"' in out and 'src="/Repo/m.webp"' in out and 'href="//x.org"' in out and 'url=/Repo/new/' in out
    assert B.md_absolute('[a](/lore/) [b](//x) [c](#d)') == f'[a]({B.CFG["base_url"]}/lore/) [b](//x) [c](#d)'


# ------------------------------------------------------------------ Markdown to a page

def test_pictures_links_and_headings(media, tmp_path):
    picture(tmp_path / 'docs' / 'Map.PNG')
    r = B.Renderer(media)
    out = r.render('![A map](map.png) ![gone](no.png) ![](https://x.org/a.png) [x](https://x.org) [y](/lore/)', base=str(tmp_path / 'docs'))
    assert out.count('class="img-link"') == 1 and 'alt="A map"' in out and 'gone' not in out, 'the docs sometimes differ in letter case'
    assert '<a href="https://x.org" rel="noopener">' in out and '<a href="/lore/">' in out and 'src="https://x.org/a.png"' in out
    ids = {'prefix': 'entry', 'used': set()}
    assert r.render('## One\n\n## One\n\n## **Two!**', ids=ids).count('id="entry--one') == 2 and ids['used'] == {'entry--one', 'entry--one-2', 'entry--two'}


def test_a_picture_kept_inside_the_document(media, monkeypatch):
    raw = io.BytesIO()
    Image.new('RGB', (40, 20), (255, 0, 0)).save(raw, 'PNG')
    uri = 'data:image/png;base64,' + base64.b64encode(raw.getvalue()).decode()
    text, refs = B.split_refs(f'See ![it][image1] and ![not][image2].\n[image1]: <{uri}>')
    assert refs == {'image1': uri} and 'base64' not in text
    out = B.Renderer(media).render(text, refs=refs, origin='a.md')
    assert out.count('<img') == 1 and media.data_uri('data:text/plain,x', '') is None
    plain = media.data_uri(uri, 'a.md')
    key = plain['url'][7:-5]
    monkeypatch.setitem(B.BLUR, key, {'blur': 4})
    assert media.data_uri(uri, 'a.md')['url'] == f'/media/{key}-b4.webp', 'a new name, so a clear copy is never shown instead'


def test_a_video_becomes_a_player(media, tmp_path):
    (tmp_path / 'clip.mp4').write_bytes(b'film')
    out = B.Renderer(media).render('![Feeding <it>](clip.mp4)\n\n![no](gone.mp4) ![no](https://x.org/a.mp4)', base=str(tmp_path))
    assert out.count('<video') == 1 and '<p><figure' not in out and 'aria-label="Feeding &lt;it&gt;"' in out and ' controls ' in out
    assert [f for f in os.listdir(tmp_path / 'out/media') if f.endswith('.mp4')]


def test_pictures_are_made_for_the_web(media, tmp_path, capsys):
    wide, clear, bad = picture(tmp_path / 'a.png', (2000, 1000)), picture(tmp_path / 'b.png', (100, 50), 'P'), tmp_path / 'c.png'
    bad.write_bytes(b'no picture')
    infos = [media.file(p) for p in (wide, clear, str(bad))]
    assert media.file(str(tmp_path / 'none.png')) is None and media.file(wide) is infos[0]
    for key, (_, path) in media.jobs.items():
        for suffix, size in (('', 1600), ('-t', 520)):
            B.convert_image((path, os.path.join(media.cache, f'{key}{suffix}.webp'), size))
    media.process()
    sizes = [Image.open(tmp_path / 'out' / i[k].lstrip('/')).size for i in infos[:2] for k in ('url', 'thumb')]
    assert sizes == [(1600, 800), (520, 260), (100, 50), (100, 50)] and infos[0]['w'] == 2000, 'a small one is never made larger'
    assert 'image failed' in capsys.readouterr().err


def test_searching_for_a_heading_inside_an_entry():
    public = '<h2 id="e--rings">Rings</h2><p>Gold.</p>'
    notes = '<h2 id="e--rings">Rings</h2><p>Secret.</p><h3 id="e--end">The <b>End</b></h3><p>Bad.</p><h3 id="e--e">Entry</h3>'
    found = B.sub_heading_search(public, notes, '/lore/x/', 'World Lore', 'Entry', False)
    assert [(f['t'], f['u'], f['x'], f['xb'], f['b']) for f in found] == [
        ('Rings', '/lore/x/#e--rings', 'Gold.', 'Gold.', False), ('The End', '/lore/x/#e--end', '', 'Bad.', True)]


# ------------------------------------------------------------------ the documents

def test_a_lore_document_becomes_categories_and_entries(tmp_path):
    (tmp_path / 'a.md').write_text('Intro.\n# **--Food--**\nAbout food.\n# **Bread** ![b](b.png)\nSoft.\n\n# ![only](c.png)\n## Crust\nHard.\n# Cake\n')
    blocks, refs = B.parse_lore(str(tmp_path / 'a.md'))
    assert [(b['kind'], b['title']) for b in blocks] == [('intro', ''), ('category', 'Food'), ('entry', 'Bread'), ('entry', 'Cake')] and refs == {}
    assert blocks[2]['body'].startswith('![b](b.png)\nSoft.') and '![only](c.png)' in blocks[2]['body'] and '## Crust' in blocks[2]['body']


def test_the_public_lines_of_an_entry():
    body = '* **Website Description**\n    * It is big.\n\n    * It is red.\n* Secret\n* **Web Description**\n    * TBD'
    assert B.extract_website_description(body) == ('It is big.\n\nIt is red.\n\nTBD', '* Secret')
    assert B.extract_website_description('* **Website Description**\n    * None\nx') == ('', 'x')


def test_an_abridged_document(tmp_path, monkeypatch):
    monkeypatch.setattr(B, 'ABRIDGED', str(tmp_path))
    (tmp_path / 'a.md').write_text('---\nnote: x\n---\nskipped\n# _intro\n# Sea Dog\nShort.\n# Beasts › Sea Dog\nOther.\n')
    assert B.load_abridged('a.md') == {'_intro': '', 'seadog': 'Short.', 'beasts/seadog': 'Other.'} and B.load_abridged('b.md') == {}


def test_a_page_of_the_old_blog(tmp_path, monkeypatch):
    monkeypatch.setattr(B, 'PUB', str(tmp_path))
    (tmp_path / 'p.md').write_text('---\ntitle: "My Page"\noriginal_url: https://x.org/p\n---\n# My Page\nHello.\n## **One**\nText ![a](b.png)\n## Two\n')
    meta, intro, sections = B.parse_public('p.md')
    assert meta == {'title': 'My Page', 'original_url': 'https://x.org/p'} and intro['md'] == 'Hello.'
    assert [(s['heading'], s['md'], s['page']) for s in sections] == [('One', 'Text ![a](b.png)', 'My Page'), ('Two', '', 'My Page')]
    assert B.strip_images(sections[0]['md']) == 'Text' and B.first_image(sections[0]['md']) == 'b.png' and B.first_image('x') is None


def test_hand_drawn_letters_become_tiles():
    table = '<table><tr><th>A</th><th>Space</th><th>?</th><th></th></tr><tr><td><img src="a" alt="x"></td><td><img src="s" alt="x"></td><td><img src="q" alt="x"></td><td></td></tr></table>'
    out = B.glyph_grids(table, 'Letters')
    assert out.count('glyph-latin') == 3 and 'alt="Hand-drawn Vraki A"' in out and 'alt="Hand-drawn Vraki sign for ?"' in out and 'aria-label="Letters"' in out
    assert B.glyph_grids('<table><tr><td>1</td></tr></table>', 'x') == '<table><tr><td>1</td></tr></table>'


def test_a_name_that_minari_does_not_find(content):
    with pytest.raises(SystemExit, match='is not an entry of the'):
        B.minari_game(content('minari.json'), {})


# ------------------------------------------------------------------ the copies for AI readers

def page(url, public='', notes='', section='World Lore', **more):
    p = B.Page(url, 'T ' + url, section, **more)
    p.md_public, p.md_bts = public, notes
    return p


def test_a_long_twin_is_split_by_category(monkeypatch):
    p = page('/lore/fauna/', 'Public words.', 'Start.\n\n## Sea Dogs\nwet\n\n## Birds\n[up](/lore/)')
    assert list(B.page_md_files(p)) == ['index.md']
    monkeypatch.setattr(B, 'MD_MAX', 100)
    files = B.page_md_files(p)
    assert list(files) == ['index.md', 'bts-sea-dogs.md', 'bts-birds.md'] and 'Public words.' in files['index.md'] and 'wet' not in files['index.md']
    assert 'spoilers: yes' in files['bts-birds.md'] and f']({B.CFG["base_url"]}/lore/)' in files['bts-birds.md'] and 'part_of:' in files['bts-birds.md']
    assert list(B.page_md_files(page('/x/', 'y' * 200))) == ['index.md']


def test_the_bundles_are_split_and_keep_the_layers_apart(tmp_path, monkeypatch):
    monkeypatch.setattr(B, 'BUNDLE_MAX', 700)
    topic = B.CFG['lore_groups'][0]['topics'][0]
    pages = [page(f'/lore/{topic}/', 'pub ' * 100, 'SECRET'), page(f'/lore/{topic}/b/', 'pub ' * 100), page('/glossary/', 'g ![x](data:image/png;base64,AAA)'), page('/only/', '', 'SECRET')]
    made = B.split_bundles(str(tmp_path), pages, 'HEAD\n')
    names = [u for _, u, _, _ in made]
    group = B.slugify(B.CFG['lore_groups'][0]['title'])
    assert f'/llms/lore-{group}-part-1.txt' in names and '/llms/glossary.txt' in names and '/llms/site.txt' not in names and '/llms/site-bts.txt' in names
    for _, url, size, bts in made:
        text = (tmp_path / url.lstrip('/')).read_text()
        assert len(text) == size and text.startswith('HEAD') and 'base64' not in text and (bts or 'SECRET' not in text)


@pytest.mark.parametrize('url, name', [('/novel/vol-1/prologue/', 'novel-vol-1'), ('/writers-room/', 'writers-room'), ('/white-papers/', 'white-papers'), ('/', 'site')])
def test_what_is_not_lore_has_a_file_of_its_own(url, name):
    assert B.bundle_group(page(url))[0] == name


def test_what_search_engines_are_told(tmp_path):
    hidden = page('/debug/', 'x')
    hidden.noindex = True
    split = page('/lore/é/', 'x')
    split.md_parts = ['bts-a.md']
    B.write_sitemap(str(tmp_path), [hidden, page('/404.html', 'x'), split], [('ar', '/')], [('l', '/llms/a.txt', 1, False)], {'ar': [(split, 'T')]})
    found = (tmp_path / 'sitemap.xml').read_text()
    assert 'debug' not in found and '404' not in found and '/lore/%C3%A9/bts-a.md<' in found and '/ar/lore/%C3%A9/index.md<' in found and '/llms/a.txt<' in found


def test_the_facts_about_a_build(tmp_path, monkeypatch):
    class Builder:
        pages, glossary = [page('/novel/vol-1/prologue/', section='Light Novel'), page('/novel/vol-1/chapter-1/', section='Light Novel')], [1, 2]
    event = tmp_path / 'event.json'
    event.write_text(json.dumps({'repository': {'private': False}, 'head_commit': {'message': 'Merge pull request #7 from x', 'timestamp': 'then'}}))
    out = tmp_path / 'site'
    out.mkdir()
    (out / 'sw.js').write_text("const VERSION = 'v9';")
    monkeypatch.setattr(B.i18n, 'language_stats', lambda cfg: {'english': {'pages': 2}, 'languages': [1]})
    for k, v in {'GITHUB_ACTIONS': 'true', 'GITHUB_EVENT_PATH': str(event), 'GITHUB_SHA': 'abcdef123', 'GITHUB_REPOSITORY': 'a/b', 'GITHUB_RUN_NUMBER': '5', 'GITHUB_RUN_ID': '6', 'GITHUB_REF_NAME': 'main'}.items():
        monkeypatch.setenv(k, v)
    def facts():
        B.write_stats(str(out), Builder)
        return json.loads((out / 'stats.json').read_text())
    s = facts()
    assert s['code']['pr'] == 7 and s['code']['runUrl'].endswith('/a/b/actions/runs/6') and s['code']['commitDate'] == 'then' and s['code']['run'] == 5
    assert s['site']['serviceWorker'] == 'v9' and s['site']['extras']['chapters'] == 2 and s['site']['extras']['volumes'] == 1 and s['site']['languages'] == 2
    event.write_text('{}')
    assert 'commit' not in facts()['code'] and facts()['code']['public'] is False, 'a private repository says nothing about its code'
