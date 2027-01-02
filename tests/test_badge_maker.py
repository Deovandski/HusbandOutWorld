"""The Badge Maker's data (tools/badge_maker.py), and its art, cut from the illustrators' badges (tools/badge_art.py)."""
import json
import os
import sys
from types import SimpleNamespace

import numpy as np
import pytest
from PIL import Image

import badge_art
import badge_maker
import build


def test_the_link_stands_under_the_words_about_badges():
    page, anchor = badge_maker.T['lore']['url'].split('#')
    section = f'<section><h3 id="{anchor}">Badges</h3><p>Wood.</p><h3>Next</h3></section>'
    out = badge_maker.with_link(section, page)
    assert out.index('Wood.') < out.index('play-link') < out.index('Next')
    assert badge_maker.with_link(section, '/other/') == section and badge_maker.with_link('<p>x</p>', page) == '<p>x</p>'


def test_a_badge_from_the_books_cites_the_book(monkeypatch):
    badge_maker.check_cites(build)
    monkeypatch.setitem(badge_maker.T, 'presets', [{'name': 'Nobody', 'cite': ['vol-1', 'words that no volume has']}])
    with pytest.raises(SystemExit, match='the badge of Nobody cites words'):
        badge_maker.check_cites(build)


def test_what_the_fields_suggest():
    fam = SimpleNamespace(public=['A', 'B', 'Gone'], badges={'A': {'guild': 'Zed', 'full': 'Zed-Of-It'}, 'B': {'guild': 'Arc'}, 'Secret': {'guild': 'Hidden'}})
    data = badge_maker.badge(SimpleNamespace(families=fam), build)
    assert data['guilds'] == ['Arc', 'Zed Of It'], 'only the public characters'
    assert 'Long-Bridge' in data['places'] and data['places'] == sorted(data['places'], key=build.alpha_key), 'a name on a badge is one word'
    assert data['version'].startswith('?v=') and {p['rank'] for p in data['presets']} <= {r['id'] for r in data['ranks']}


def test_ink_is_found_and_painted_over():
    wood = np.full((400, 1000, 3), 150.)
    wood[200:204, 300:500] = 40
    found = badge_art.ink(wood)
    assert found[202, 400] and not found[100, 400]
    clean = badge_art.fill(wood, found, np.full_like(wood, 150.))
    assert abs(clean[202, 400] - 150).max() < 5


def test_a_ball_is_measured_and_cut_out():
    y, x = np.mgrid[:100, :100]
    px = np.zeros((100, 100, 4), 'uint8')
    px[(x - 40) ** 2 + (y - 40) ** 2 <= 20 ** 2] = (200, 0, 0, 255)
    im = Image.fromarray(px)
    cx, cy, d = badge_art.ball_at(im, 0, 0, 100, 100)
    assert (round(cx), round(cy), round(d)) == (40, 40, 41)
    cut = badge_art.ball(im, cx, cy, d)
    assert cut.size == (badge_art.BALL,) * 2 and cut.getpixel((34, 34)) == (200, 0, 0, 255) and cut.getpixel((0, 0))[3] == 0


def test_the_art_comes_out_as_it_is_committed(tmp_path, monkeypatch):
    committed = badge_art.OUT
    monkeypatch.setattr(badge_art, 'OUT', str(tmp_path))
    monkeypatch.setattr(sys, 'argv', ['badge_art.py'])
    badge_art.main()
    assert sorted(os.listdir(tmp_path / 'art')) == sorted(os.listdir(os.path.join(committed, 'art')))
    for f in os.listdir(tmp_path / 'art'):
        new, old = (np.asarray(Image.open(os.path.join(d, 'art', f)).convert('RGBA')).astype(int) for d in (str(tmp_path), committed))
        assert new.shape == old.shape and abs(new - old).mean() < 2, f
    new, old = (json.load(open(os.path.join(d, 'glyphs.json'), encoding='utf-8')) for d in (str(tmp_path), committed))
    assert new == old


def test_a_blank_badge_that_is_missing(tmp_path, capsys):
    assert badge_art.from_clean(str(tmp_path)) == {} and 'Badge - Pearl: not in' in capsys.readouterr().out
