"""The Story Chronology: a made-up workbook read into volumes, and the grid and the table made from them."""
import os

import openpyxl
import pytest
from lxml import html
from openpyxl.styles import PatternFill

import chronology as C

DARK, LIGHT = (PatternFill('solid', fgColor=c) for c in ('FF101010', 'FFCCCCCC'))


@pytest.fixture
def book(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Vol 1'
    ws['A1'], ws['A1'].fill = 'Soul Realm. Time stands still.', DARK
    ws['C1'], ws['C1'].fill = 'Memory', LIGHT
    ws.append(C.HEADER)
    rows = [['Chapter I', 1.0, 1039, 'Asa  1st', 'Noon', 'Sanbi', 'Sinoi', 'All | of them'], ['Chapter I', 2, 1039, 'Asa 1st', 'Dusk', '', 'Sinoi', ''],
            ['Chapter I', 3, None, None, None, None, 'Sinoi', 'Peeta'], ['Chapter II', 1, 1020, 'Asa 2nd', '', 'Forway', 'Peeta', ''],
            ['Chapter II', 2, None, None, None, None, 'Peeta', ''], ['# of subs', 5], ['Chapter III', 1, 1039, 'Asa 3rd', '', '', '', '']]
    for r in rows:
        ws.append(r)
    for row, fill in ((5, DARK), (6, LIGHT), (7, LIGHT)):
        ws.cell(row, 3).fill = fill
    path = str(tmp_path / 'story.xlsx')
    wb.save(path)
    return path


def test_the_workbook_is_read_up_to_its_count(book):
    vol, = C.read(book)
    assert vol['sheet'] == 'Vol 1' and C.count(vol) == 5
    assert vol['legend'] == [{'kind': 'dark', 'title': 'Soul Realm.', 'text': 'Time stands still.'}, {'kind': 'muted', 'title': 'Memory', 'text': ''}]
    assert [c['title'] for c in vol['chapters']] == ['Chapter I', 'Chapter II']
    first = vol['chapters'][0]['subs'][0]
    assert first == {'sub': '1', 'year': '1039', 'day': 'Asa 1st', 'time': 'Noon', 'location': 'Sanbi', 'perspective': 'Sinoi', 'participants': 'All | of them', 'kind': ''}
    assert [s['kind'] for c in vol['chapters'] for s in c['subs']] == ['', '', 'dark', 'muted', ''], 'a light cell without a date is no memory'


def test_a_sheet_without_its_header_stops_the_build(tmp_path):
    path = str(tmp_path / 'x.xlsx')
    openpyxl.Workbook().save(path)
    with pytest.raises(SystemExit, match='has no "Chapter | Sub'):
        C.read(path)


def test_the_table_for_the_markdown_twin(book):
    lines = C.markdown(C.read(book)[0], 'Volume 1').splitlines()
    assert lines[0] == '### Volume 1' and lines[4] == '| Chapter I | 1 | 1039 | Asa 1st | Noon | Sanbi | Sinoi | All \\| of them |'
    assert lines[6] == '| Chapter I | 3 |  |  |  | Soul Realm | Sinoi | Peeta |' and '| Forway (Memory) |' in lines[7]
    assert '5 subs.' in lines and lines[-1].startswith('- **Memory**') and C.subs_word(1) == '1 sub'


def test_the_grid_on_the_page(book):
    tabs = C.tabs(C.read(book), {'Vol 1': ('one', 'Volume <1>')}, times={'Noon'}) + [{'id': 'cal', 'title': 'Calendar', 'html': '<p id="own">x</p>'}]
    root = html.fragment_fromstring(C.tree_grid_html('g', tabs, 'cal', 'Volumes', legend=C.read(book)[0]['legend'], open=False))
    assert root.get('data-current') == 'cal' and root.get('data-start') == 'closed'
    assert [(b.get('data-tab'), b.get('aria-selected')) for b in root.xpath('.//*[@role="tab"]')] == [('one', 'false'), ('cal', 'true')]
    assert root.xpath('string(.//*[@id="g-panel-one"]/h3)') == 'Volume <1> 5 subs' and root.get_element_by_id('own') is not None
    assert [s.text for s in root.xpath('.//tbody[1]//*[@class="tree-grid__sum"]')] == ['3 subs', 'Asa 1st']
    assert [b.get('data-time-keeper') for b in root.xpath('.//td/button')] == ['Noon'], 'only a half timehunk opens the Time Keeper'
    dark = root.xpath('.//tr[@data-kind="dark"]')[0]
    assert dark.xpath('string(td[@colspan="4"])') == 'Soul Realm' and len(root.xpath('.//thead')) == 1


def test_one_tab_needs_no_tabs():
    grid = C.tree_grid_html('g', [{'id': 'a', 'title': 'A', 'columns': ['x'], 'groups': []}], current='gone')
    assert 'role="tab' not in grid and 'data-current="a"' in grid and 'data-start' not in grid


def test_the_real_workbook():
    vols = C.read(os.path.join(os.path.dirname(C.__file__), '..', 'Legacy', 'Behind The Scenes', 'Light Novel', 'Story Chronology.xlsx'))
    assert [v['sheet'] for v in vols][:3] == ['Vol 1', 'Vol 2', 'Vol 3'] and all(C.count(v) > 10 and v['legend'] for v in vols)
    assert all(s['perspective'] for v in vols for c in v['chapters'] for s in c['subs'])
