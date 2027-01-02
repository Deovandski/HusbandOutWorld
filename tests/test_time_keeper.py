"""The Time Keeper: what the workbook says about its sixteen half timehunks, and what other websites and games get."""
import json
import os

import openpyxl
import pytest
from lxml import html

import i18n
import time_keeper as T

WORKBOOK = os.path.join(i18n.ROOT, 'Legacy', 'Behind The Scenes', 'Spreadsheets', 'World Calendar & UOM.xlsx')
PICTURE, DIAL = {'src': '/w-t.webp', 'full': '/w.webp', 'w': 100, 'h': 200, 'alt': 'The "watch"'}, {'cx': 50, 'cy': 90, 'inner': 20, 'outer': 40}


@pytest.fixture(scope='module')
def hunks():
    return T.read(WORKBOOK)


def test_the_sixteen_half_timehunks(hunks):
    day, titles = hunks
    assert titles == {'name': 'Half Timehunk', 'compare': 'Comparison'}
    assert [h['part'] for h in day] == ['Daytime'] * 8 + ['Nighttime'] * 8 and len({h['name'] for h in day}) == 16
    assert all(len(h['colors']) == 2 and h['colors'][0].startswith('#') and len(h['colors'][0]) == 7 for h in day)


def test_a_workbook_with_too_few(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'UOM'
    for row in (['Daytime'], ['Color', 'Half Timehunk', 'Comparison'], ['', 'Sunnulow', '~6am']):
        ws.append(row)
    wb.save(tmp_path / 'x.xlsx')
    with pytest.raises(SystemExit, match='expected 16 half timehunks .* found 1'):
        T.read(str(tmp_path / 'x.xlsx'))


def test_the_watch_on_a_page(hunks):
    page = T.time_keeper_html(hunks[0], PICTURE, DIAL, more=('/how', 'How'), how=('/spec', 'Spec'), place='inline', credit='<b>c</b>', words={'title': 'Watch'})
    root = html.fragment_fromstring(page)
    assert root.get('data-dial') == '50,90,20,40' and root.get('data-start') == '360' and root.get('data-place') == 'inline'
    picks = root.xpath('.//button[@data-tk-pick]')
    assert [p.get('data-tk-en') for p in picks] == [h['name'] for h in hunks[0]] and [h.text for h in root.iter('h3')] == ['Daytime', 'Nighttime']
    assert [a.get('href') for a in root.iter('a')] == ['/how', '/spec'] and root.xpath('string(.//h2)') == 'Watch' and 'The &quot;watch&quot;' in page
    bare = T.time_keeper_html([{'name': 'a', 'compare': '', 'part': 'p', 'colors': None}], PICTURE, DIAL)
    assert 'data-place' not in bare and 'time-keeper__links' not in bare and 'style=' not in bare


def test_what_other_websites_get(hunks, tmp_path):
    name = hunks[0][0]['name']
    langs = [('ar', {'dir': 'rtl', 'html_lang': 'ar'}, {i18n.seg_hash('How'): 'كيف', i18n.seg_hash('The "watch"'): 'ساعة'})]
    T.share(str(tmp_path), 'https://w.example', hunks[0], PICTURE, DIAL, more=('/lore/', 'How'), langs=langs)
    data = tmp_path / 'data'
    info = json.loads((data / 'time-keeper.json').read_text('utf-8'))
    assert info['minutes'] == 90 and [h['from'] for h in info['hunks']][:2] == [360, 450] and info['hunks'][12]['from'] == 0, 'the thirteenth begins at midnight'
    assert info['picture']['full'] == 'https://w.example/w.webp' and info['more'] == {'url': 'https://w.example/lore/', 'label': 'How'}
    assert 'src="https://w.example/w-t.webp"' in (data / 'time-keeper.html').read_text('utf-8')
    arabic = html.fromstring((data / 'time-keeper.ar.html').read_text('utf-8'))
    more = arabic.find_class('time-keeper__more')[0]
    assert arabic.get('dir') == 'rtl' and more.text == 'كيف' and more.get('href') == 'https://w.example/ar/lore/'
    missing = [e for e in arabic.iter() if e.text == name and e.get('lang') == 'en']
    assert missing and missing[0].get('dir') == 'ltr', 'what has no translation yet stays English and says so'
    assert info['languages']['ar']['hunks'][0] == name and 'data-time-keeper-src' in (data / 'time-keeper-example.html').read_text()
