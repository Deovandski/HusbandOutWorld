"""The photos of the Blog (tools/blog.py), the webcomic (tools/webcomic.py), and the one-time import of the old blog."""
import json
import os
import sys

from PIL import Image, ImageDraw

import blog
import import_blogger
import webcomic


def photo(path, size=(60, 40), when=None, mode='RGB'):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ex = Image.Exif()
    if when:
        ex[306] = when
    Image.new(mode, size, 120).save(path, exif=ex) if when else Image.new(mode, size).save(path)
    return str(path)


# ------------------------------------------------------------------ the Blog

def test_days_in_words():
    assert blog.pretty('2024-06-28') == 'June 28, 2024' and blog.pretty('2024-13-40') == '' and blog.pretty('') == ''


def test_the_day_a_photo_was_taken(tmp_path):
    assert blog.taken(photo(tmp_path / 'a.jpg', when='2023:02:03 10:00:00')) == '2023-02-03'
    assert blog.taken(photo(tmp_path / 'IMG_20240628_1.jpg', when='0000:00:00 00:00:00')) == '2024-06-28'
    assert blog.taken(photo(tmp_path / 'x-20241399.png')) == '' and blog.taken(str(tmp_path / 'none.jpg')) == ''


def test_photos_in_order_with_the_names_they_get(tmp_path, capsys):
    from types import SimpleNamespace as M
    (tmp_path / 'blog-photos.json').write_text(json.dumps({'photos': [
        {'file': 'b.jpg', 'date': '2024-01-02', 'description': 'B'}, {'file': 'gone.jpg', 'date': '2020-01-01'}]}))
    files = ['My Pic!.png', 'c-2024-01-02.png', 'b.jpg', 'a-2023-05-06.png']
    photos = blog.load_manifest(M(CONTENT=str(tmp_path), PUB=str(tmp_path)), files)
    blog.web_names(photos)
    assert [(p['file'], p['name'], p['description']) for p in photos] == [
        ('a-2023-05-06.png', '2023-05-06', ''), ('c-2024-01-02.png', '2024-01-02', ''), ('b.jpg', '2024-01-02-2', 'B'), ('My Pic!.png', 'undated-my-pic', '')]
    assert "lists 'gone.jpg'" in capsys.readouterr().err


def test_a_photo_for_the_web(tmp_path):
    blog.make(photo(tmp_path / 'a.png', (4000, 1000), mode='RGBA'), str(tmp_path / 'f.webp'), str(tmp_path / 't.webp'))
    full, thumb = Image.open(tmp_path / 'f.webp'), Image.open(tmp_path / 't.webp')
    assert max(full.size) == blog.FULL and thumb.size == (blog.THUMB,) * 2 and thumb.convert('RGB').getpixel((9, 9))[0] > 250, 'see-through turns white'


# ------------------------------------------------------------------ the webcomic

def test_episodes_in_story_order(tmp_path, capsys):
    for f in ('Vol 2/Chapter 1/2.png', 'Vol 1/Chapter 10/a.png', 'Vol 1/Chapter 2/Sub 2/10.png', 'Vol 1/Chapter 2/Sub 2/9.png', 'Vol 1/Prologue/1.png', 'Vol 1/Epilogue/1.png', 'Vol 1/Extras/1.png', 'Notes/1.png', 'Vol 1/Empty/readme.md'):
        os.makedirs(tmp_path / os.path.dirname(f), exist_ok=True)
        (tmp_path / f).write_bytes(b'')
    eps = webcomic.discover(str(tmp_path))
    assert [(e['vol'], e['kind'], e['chapter'], e['sub']) for e in eps] == [(1, 'prologue', 0, 0), (1, 'chapter', 2, 2), (1, 'chapter', 10, 1), (1, 'epilogue', 0, 0), (2, 'chapter', 1, 1)]
    assert [os.path.basename(f) for f in eps[1]['files']] == ['9.png', '10.png'], 'numbers count as numbers'
    assert 'not understood, skipped: Vol 1/Extras' in capsys.readouterr().err and webcomic.discover(str(tmp_path / 'none')) == []


def test_a_strip_is_cut_without_a_gap():
    for h in (100, webcomic.SLICE, webcomic.SLICE * 2 + 10, webcomic.SLICE * 3 + webcomic.MIN_TAIL):
        plan = webcomic.slice_plan(webcomic.WIDTH * 2, h * 2)
        assert plan[0][0] == 0 and plan[-1][1] == h * 2 and all(a[1] == b[0] for a, b in zip(plan, plan[1:])) and sum(p[2] for p in plan) == h
        assert len(plan) == 1 or plan[-1][2] >= webcomic.MIN_TAIL, 'no sliver at the end'


def test_slices_and_the_picture_of_an_episode(tmp_path, capsys):
    w = webcomic.WIDTH
    strip = Image.new('RGBA', (w, w * 2), 'white')
    d = ImageDraw.Draw(strip)
    for i in range(0, w, 12):
        d.rectangle((i, w, i + 5, w * 2), fill='black')
    strip.save(tmp_path / 's.png')
    plan = webcomic.slice_plan(*strip.size)
    dests = [str(tmp_path / f'{i}.webp') for i in range(len(plan))]
    webcomic.make_slices((str(tmp_path / 's.png'), dests))
    assert [Image.open(f).size for f in dests] == [(w, p[2]) for p in plan]
    thumb = webcomic.pick_thumb(dests)
    assert thumb.size == (360, 240) and len(set(thumb.convert('L').tobytes())) > 2, 'the part with the most in it, not the empty start'
    webcomic.make_slices((str(tmp_path / 'none.png'), dests))
    assert 'webcomic slice failed' in capsys.readouterr().err


def test_chapters_in_roman_numbers():
    assert [webcomic.roman_numeral(n) for n in (1, 4, 9, 14, 49, 100)] == ['I', 'IV', 'IX', 'XIV', 'XLIX', 'C']


# ------------------------------------------------------------------ the import of the old blog

FEED = '''<feed xmlns="http://www.w3.org/2005/Atom" xmlns:blogger="http://schemas.google.com/blogger/2018">{}</feed>'''
ENTRY = '''<entry><blogger:type>{}</blogger:type><blogger:status>{}</blogger:status><title>{}</title><published>p</published><updated>u</updated>
<blogger:filename>/p/{}.html</blogger:filename><content type="html">{}</content></entry>'''


def test_the_old_blog_becomes_markdown(tmp_path, monkeypatch):
    u = 'https://blogger.googleusercontent.com/img/'
    body = f'&lt;h2&gt;One&lt;/h2&gt;&lt;a href="{u}x"&gt;&lt;img src="{u}1=w640"&gt;&lt;/a&gt;&lt;img src="{u}2=s1"&gt;&lt;img src="{u}3"&gt;&lt;img src="{u}4=w1"&gt;'
    feed = tmp_path / 'take/Blogs/#HusbandOutWorld Series/feed.atom'
    os.makedirs(feed.parent)
    feed.write_text(FEED.format(ENTRY.format('PAGE', 'LIVE', 'Zed', 'zed', body) + ENTRY.format('PAGE', 'DRAFT', 'No', 'no', '') + ENTRY.format('POST', 'LIVE', 'No', 'no2', '')
                                + ENTRY.format('PAGE', 'LIVE', 'apple', 'apple', 'Hi')))
    pics, originals = tmp_path / 'pics', tmp_path / 'originals'
    os.makedirs(pics), os.makedirs(originals)
    im = Image.effect_noise((200, 100), 90).resize((200, 100))
    im.save(pics / '001.png'), im.resize((400, 200)).save(originals / 'big one.png')
    Image.linear_gradient('L').save(pics / '002', 'PNG')
    (tmp_path / 'urls.txt').write_text(f'{u}1\n{u}2\n')
    (tmp_path / 'map.json').write_text(json.dumps({u + '3': '../art/c d.png', u + '4': ''}))
    out = tmp_path / 'out'
    monkeypatch.setattr(sys, 'argv', ['x', str(tmp_path / 'take'), str(out), '--images', str(pics), '--urls', str(tmp_path / 'urls.txt'), '--map', str(tmp_path / 'map.json'), '--dedupe', str(originals)])
    assert import_blogger.main() == [('apple', 'apple'), ('Zed', 'zed')]
    md = (out / 'zed.md').read_text()
    assert md.startswith('---\ntitle: "Zed"\noriginal_url: https://husbandoutworld.blogspot.com/p/zed.html') and '## One' in md and 'no.md' not in os.listdir(out)
    assert '](../originals/big%20one.png)' in md, 'the same picture as an original is not kept twice'
    assert '](images/002.png)' in md and '](../art/c%20d.png)' in md and f']({u}4)' in md and f']({u}x)' not in md


def test_what_kind_of_picture_a_file_is(tmp_path):
    for start, ext in ((b'\x89PNG', '.png'), (b'\xff\xd8\xff', '.jpg'), (b'RIFF0000WEBP', '.webp'), (b'GIF89a', '.gif'), (b'x', '.bin')):
        (tmp_path / 'f').write_bytes(start)
        assert import_blogger.sniff(str(tmp_path / 'f')) == ext
    (tmp_path / 'bad.png').write_bytes(b'x')
    assert import_blogger.index_originals(str(tmp_path)) == [] and import_blogger.find_same(str(tmp_path / 'bad.png'), []) is None
