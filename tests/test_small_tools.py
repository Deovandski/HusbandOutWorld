"""The smaller tools: habitats, tech specs, the Writers' Room, the installable app, FastTabs, pixel Deo and the fonts."""
import importlib
import json
import os
import re
from types import SimpleNamespace

import pytest
from PIL import Image

import fast_tab
import fonts
import habitats
import map_page
import pixel_deo
import pwa
import tech_specs
import warn
import writers_room


def test_a_habitat_is_read_from_the_lore(tmp_path):
    (tmp_path / 'Fauna.md').write_text('# **Sea Dog**\n* **Looks**\n    * Grey.\n* **Habitat**\n    * Lives in bays. (See World Lore Q&A › Fauna, L1.)\n    * ![][image1]\n    * And lakes\\.\n* **Food**\n    * Fish.\n# **Bird**\n* **Habitat**\n    * Trees.\n# **Empty**\n')
    assert habitats.habitat_lines(str(tmp_path)) == {'Sea Dog': 'Lives in bays. And lakes.', 'Bird': 'Trees.'}
    assert habitats.slug('Égua & Co.') == 'gua-co'


def test_a_water_named_like_a_village_says_so():
    name = next(iter(habitats.ALSO_A_VILLAGE))
    assert habitats.water_name(name, str) == name + '<!--the water, not the village-->' and habitats.water_name('X', str) == 'X'


def test_every_block_of_a_spec_has_a_plain_copy():
    md = tech_specs._md
    steps = [{'title': 'A', 'text': 'why', 'code': 'a.py', 'branches': [{'label': 'yes', 'steps': [{'title': 'B'}]}]}, {'title': 'C'}]
    assert md({'chart': {'title': 'T', 'steps': steps}}) == '**T**\n\n1. A: why (`a.py`)\n  - yes:\n    1. B\n1. C'
    assert md({'p': 'See <b>the</b> <a href="/x/">map</a> in <code translate="no">a.py</code>.'}) == 'See the [map](/x/) in `a.py`.'
    assert md({'code': 'x'}) == '```\nx\n```' and md({'sheet': [['S', '<i>v</i>']]}) == '- **S**: v' and md({'why': [['W', 'so']]}) == '- **W**: so'
    with pytest.raises(SystemExit, match='none of chart'):
        md({'picture': 1})


def test_counting_words_as_the_backups_were_counted(tmp_path):
    f = tmp_path / 'a.md'
    f.write_text('# A title\n\n- one - two [link](http://x.y/z)\n| a b | --- | c |\n![pic](a b.png)\n[image1]: <data:x>\n---\n')
    assert writers_room.count([f], True) == (8, 4) and writers_room.count([f], False) == (8, 3)


def test_no_words_found_stops_the_build(tmp_path):
    with pytest.raises(SystemExit, match='found no words'):
        writers_room.today(SimpleNamespace(BTS=str(tmp_path), CFG={'volumes': []}))


def test_the_installable_app(tmp_path):
    Image.new('RGBA', (300, 200), (255, 0, 0, 255)).save(tmp_path / 'logo.png')
    out = tmp_path / 'out'
    made = pwa.write(str(out), base='/Repo', name='Long Name', logo=str(tmp_path / 'logo.png'), background_color='#102030', homes=['/', '/ar/'], version='v7', skip_files=['/big.pdf'],
                     shortcuts=[{'name': 'Map', 'url': '/lore/map/', 'description': 'D', 'image': str(tmp_path / 'logo.png')}, {'name': 'B', 'url': 'b/'}])
    assert made == json.loads((out / 'manifest.webmanifest').read_text()) and made['start_url'] == '/Repo/' and made['short_name'] == 'Long Name'
    assert made['shortcuts'][0]['url'] == '/Repo/lore/map/' and 'icons' in made['shortcuts'][0] and 'icons' not in made['shortcuts'][1]
    for icon in made['icons']:
        assert '%dx%d' % Image.open(out / icon['src'][len('/Repo/'):]).size == icon['sizes']
    touch, plain = Image.open(out / 'icons/apple-touch-icon.png'), Image.open(out / 'icons/icon-192.png')
    assert touch.mode == 'RGB' and touch.getpixel((0, 0)) == (0x10, 0x20, 0x30), 'iOS makes what is see-through black'
    assert plain.getpixel((0, 0))[3] == 0 and plain.getpixel((96, 96)) == (255, 0, 0, 255)
    sw = (out / 'sw.js').read_text()
    assert not re.search(r'__(?!PLACEHOLDERS)[A-Z_]+__', sw) and "'v7'" in sw and '["", "ar/"]' in sw and '"big.pdf"' in sw


def test_a_fast_tab():
    out = fast_tab.fast_tab_html('A & B', '<p>x</p>', id='g', summary='<1>')
    assert '<details class="fasttab" id="g">' in out and 'A &amp; B' in out and '&lt;1&gt;' in out and out.endswith('<p>x</p></div></details>')
    assert 'id=' not in fast_tab.fast_tab_html('A', '')


def test_a_warning_shows_on_the_runs_page(monkeypatch):
    monkeypatch.setenv('GITHUB_ACTIONS', 'true')
    assert importlib.reload(warn).WARN == '::warning::'
    monkeypatch.delenv('GITHUB_ACTIONS')
    assert importlib.reload(warn).WARN == 'warning: '


def test_pixel_deo_shrugs():
    assert [pixel_deo.js_round(x) for x in (.5, 1.5, 2.5, -.5)] == [1, 2, 3, 0], "JavaScript's rounding"
    svg = pixel_deo.shrug_deo_html('Deo "shrugs"', {'hat': '#123456'}, 'big')
    assert 'class="shrug-deo big"' in svg and 'aria-label="Deo &quot;shrugs&quot;"' in svg and '#123456' in svg and svg.count('<g ') == 2
    down, up = (pixel_deo.render(p, pixel_deo.DEFAULT_COLORS) for p in pixel_deo.SHRUG)
    assert down != up and len(down) == pixel_deo.GH and {len(r) for r in down} == {pixel_deo.GW} and 'aria-hidden="true"' in pixel_deo.shrug_deo_html()
    assert pixel_deo._paths([['a', 'a', None, 'b'], ['a', None, None, None]]) == '<path fill="a" d="M0 0h2v1h-2zM0 1h1v1h-1z"/><path fill="b" d="M3 0h1v1h-1z"/>'


def test_the_fonts_keep_their_letters_and_get_their_new_names(tmp_path, monkeypatch, capsys):
    from fontTools.ttLib import TTFont
    monkeypatch.setattr(fonts, 'OUT', str(tmp_path))
    monkeypatch.setattr(fonts, 'STYLES', {'regular': fonts.STYLES['regular']})
    fonts.main()
    latin, ext = (TTFont(tmp_path / f'hoow-schola-regular{x}.woff2') for x in ('', '-ext'))
    assert ord('a') in latin.getBestCmap() and ord('a') not in ext.getBestCmap() and 0x1EA1 in ext.getBestCmap()
    assert 'HOOW' in latin['name'].getDebugName(1) and 'Gyre' not in latin['name'].getDebugName(4)


def test_the_cards_of_the_map_know_their_key():
    assert map_page.key_of('road-x', {'road-x': [5, 6, 7]}) == 'circles/6' and map_page.key_of('forway', {}) == 'places/forway'
    for start, what in map_page.PREFIX.items():
        assert map_page.key_of(start + 'a', {}) == what + '/a'


def test_what_another_website_gets_of_the_map(monkeypatch):
    monkeypatch.setattr(map_page.shared_map, 'words', lambda: {'words': {'day': 'Day'}, 'names': {'places/forway': 'Forway', 'places/x': 'X'}})
    panel = '<a class="layer-map__more" href="/lore/cities/?mode=bts#forway">All about it</a>'
    html = map_page.build('m', 'Map', [('Cities', [('forway', 'Forway'), ('x', 'Another X')])], {'forway': panel}, {}, {'Cities': 'A <note>'}, keys='<p>k</p>')
    assert html.count('data-named') == 1 and 'A &lt;note&gt;' in html and '<span data-name="places/x">X</span>' in html and 'data-name="places/forway"' not in html
    assert map_page.handed_over(html, 'https://h.org') == {'words': {}, 'names': {}, 'links': {'places/forway': {'href': 'https://h.org/lore/cities/?mode=bts#forway', 'spoilers': True}}}
