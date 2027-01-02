"""Vraki and Gregorian side by side (tools/calendar_match.py)."""
import datetime

import pytest

from calendar_match import calendar_match_html, english, markdown, spans


def test_each_month_gets_its_first_and_last_day(months):
    assert [(m['name'], f'{a:%m-%d}', f'{z:%m-%d}') for m, a, z in spans(months)] == [
        ('Asa', '01-01', '04-01'), ('Paulin', '04-02', '07-01'), ('Moacir', '07-02', '10-01'), ('Adrian', '10-02', '12-31')]


def test_the_workbooks_own_first_day_has_to_agree(months):
    months[1]['earth'] = '04-02'
    spans(months)
    months[1]['earth'] = '04-03'
    with pytest.raises(SystemExit, match='Paulin 1 is 04-03 in the workbook, but the count gives 04-02'):
        spans(months)


def test_a_year_of_another_length_stops_the_build(months):
    months[0]['days'] = 90
    with pytest.raises(SystemExit, match='364 days, not 365'):
        spans(months)


def test_a_date_in_english():
    assert english(datetime.date(2019, 3, 7)) == 'March 7'


def test_the_page_has_every_month_and_marks_the_rest_days(months, weekdays):
    months[3]['note'] = 'winter <cold>'
    page = calendar_match_html('gregorian', months, weekdays, rest=(2,), words={'today': 'Now & here'})
    assert page.count('data-cx-grid=') == 4 and page.count('<th scope="col" data-rest data-cx-weekday>Forrday') == 4
    assert 'winter &lt;cold&gt;' in page and 'Now &amp; here' in page
    assert '<time datetime="04-02" data-cx-date translate="no">April 2</time>' in page
    assert page.count('data-cx-earth-month') == 12 and 'flex-grow:28' in page


def test_the_plain_text_copy(months):
    lines = markdown([dict(m, note='winter') for m in months], {'month': 'Moon'}).split('\n')
    assert lines[0] == '| Moon | Days | First day | Last day |'
    assert lines[-1] == '| Adrian (winter) | 91 | October 2 | December 31 |'
