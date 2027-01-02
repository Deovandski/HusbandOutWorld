"""The Vraki Calendar: how a date is read out of the author's sentences, and the year that is drawn."""
import os

import openpyxl
import pytest
from lxml import html

import vraki_calendar as V
from test_time_keeper import WORKBOOK

ROMAN = {'i': 1, 'ii': 2, 'iv': 4}.get


@pytest.fixture(scope='module')
def cal():
    months, weekdays, _ = V.spec(WORKBOOK)
    return V.Cal(months, weekdays)


def test_the_year_in_the_workbook():
    months, weekdays, rest = V.spec(WORKBOOK)
    assert [(m['name'], m['days']) for m in months] == [('Asa', 85), ('Paulin', 110), ('Moacir', 85), ('Adrian', 85)]
    assert len(weekdays) == 5 and months[0]['earth'] == '01-01' and rest, 'a year is exactly 73 weeks of five days'


def test_a_workbook_that_cannot_be_read(tmp_path):
    wb = openpyxl.Workbook()
    wb.active.title = 'Gregorian Calendar Comparison'
    wb.save(tmp_path / 'x.xlsx')
    with pytest.raises(SystemExit, match='could not read the months'):
        V.spec(str(tmp_path / 'x.xlsx'))
    for row in (['Asa (spring)'], ['One', '', 'Two'], [1, 'not a date', 2]):
        wb.active.append(row)
    wb.save(tmp_path / 'x.xlsx')
    with pytest.raises(SystemExit, match='no Earth date beside day 1 of Asa'):
        V.spec(str(tmp_path / 'x.xlsx'))


@pytest.mark.parametrize('said, year, month, day', [
    ('born Paulin 14th', None, 2, 14), ('1039 A.G. Paulin 14th', 1039, 2, 14), ('1023 Asa 39', 1023, 1, 39), ('1,023 A.G. Asa 39th', 1023, 1, 39),
    ('Paulin 25 769 A.G', 769, 2, 25), ('20 B.G. Adrian 2nd', -20, 4, 2), ('sub 2 Paulin 5th', None, 2, 5)])
def test_a_date_in_a_sentence(cal, said, year, month, day):
    (_, y, m, d), = cal.find(f'It was {said}.')
    assert (y, m, d) == (year, month, day)


def test_a_day_that_no_month_has(cal):
    assert cal.find('Asa 86th') == [] and len(cal.find('Paulin 110th')) == 1 and cal.find('Asa was tall') == []


def test_which_day_of_the_week(cal):
    assert cal.weekday(2, 1) == cal.weekdays[0], 'every month begins the week again'
    assert cal.weekday(1, 1) == cal.weekdays[0] and cal.weekday(1, 6) == cal.weekdays[0] and cal.weekday(1, 7) == cal.weekdays[1] and cal.doy(4, 85) == 365
    text = f'a {cal.weekdays[3]}, Paulin 84th'
    assert cal.weekday_named(text, cal.find(text)[0][0]) == cal.weekdays[3] and cal.weekday_named('Asa 1st', cal.find('Asa 1st')[0][0]) is None


def test_the_authors_words_without_the_marks():
    assert V.plain('* **Bold** and _it_ [a link](x.md) ![gone](p.png) 1 \\= 2\\.') == 'Bold and it a link 1 \\= 2.'
    assert V.plain('## 1. Title') == '1. Title'


def test_the_sentence_around_a_date():
    text = 'One thing. He was born Asa 1st in Sanbi! Another.'
    at = text.index('Asa')
    assert V.sentence(text, at, at + 7) == 'He was born Asa 1st in Sanbi!'
    long = 'word ' * 60 + 'Asa 1st ' + 'more ' * 60
    at = long.index('Asa')
    cut = V.sentence(long, at, at + 7, 80)
    assert cut.startswith('…word') and cut.endswith('more…') and 'Asa 1st' in cut and len(cut) <= 82


def test_a_chapter_by_its_title():
    assert V.chapter_key('Chapter IV - The Sea', ROMAN) == V.chapter_key('chapter 4', ROMAN) == ('ch', 4)
    assert V.chapter_key('Epilogue - After', ROMAN) == ('x', 'epilogue')


def test_the_year_on_the_page():
    months = [{'name': 'Asa', 'days': 91, 'note': 'Spring', 'earth': '01-01'}, {'name': 'Paulin', 'days': 91}]
    items = [{'m': 1, 'd': 2, 'y': 1039, 'kind': 'story', 'when': 'Asa 2nd', 'html': '<p>x</p>'}, {'m': 2, 'd': 3, 'y': 1000, 'repeat': True, 'kind': 'birthday', 'when': 'Paulin 3rd', 'html': ''}]
    years = [{'y': -1855, 'label': '1,855 B.G.', 'html': 'long ago'}]
    root = html.fragment_fromstring(V.year_calendar_html('c', 1039, months, ['Saday', 'Sunday'], items, years, [('story', 'Story')], rest=[1]))
    assert [(o.get('value'), o.text, o.get('selected')) for o in root.iter('option')] == [('-1855', '1,855 B.G.', None), ('1000', '1000 A.G.', None), ('1039', '1039 A.G.', 'selected')]
    found = root.xpath('.//ol/li')
    assert [(i.get('data-y'), i.get('data-m'), i.get('data-d'), i.get('data-repeat')) for i in found] == [('1039', '1', '2', None), ('1000', '2', '3', '')]
    assert [m.get('data-days') for m in root.find_class('year-calendar__month')] == ['91', '91'] and len(root.xpath('.//th[@data-rest]')) == 2
