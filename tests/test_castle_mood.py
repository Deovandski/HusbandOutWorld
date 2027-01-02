"""Today's Bahyum-meter (tools/castle_mood.py): the date, the mood, the sign and what other sites get."""
import datetime
import json

import pytest

import castle_mood
from castle_mood import castle_mood_html, mood, vraki_date


def on(text, months):
    return vraki_date(datetime.date.fromisoformat(text), months)


def test_the_first_and_last_day_of_a_year(months):
    assert on('2019-01-01', months) == {'year': 1093, 'month': 1, 'name': 'Asa', 'day': 1, 'doy': 1}
    assert on('2019-12-31', months) == {'year': 1093, 'month': 4, 'name': 'Adrian', 'day': 91, 'doy': 365}
    assert on('2018-12-31', months)['year'] == 1092


def test_a_month_ends_where_the_next_begins(months):
    assert (on('2019-04-01', months)['name'], on('2019-04-01', months)['day']) == ('Asa', 91)
    assert (on('2019-04-02', months)['name'], on('2019-04-02', months)['day']) == ('Paulin', 1)


def test_february_29_shares_its_day_with_february_28(months):
    assert on('2024-02-29', months) == on('2024-02-28', months)
    assert on('2024-03-01', months)['doy'] == 60 == on('2023-03-01', months)['doy']
    assert on('2024-12-31', months)['doy'] == 365


def test_a_century_is_a_leap_year_only_every_400_years(months):
    assert on('1900-12-31', months)['doy'] == on('2000-12-31', months)['doy'] == 365


def test_the_clock_does_not_matter(months):
    assert vraki_date(datetime.datetime(2026, 12, 21, 23, 59), months) == on('2026-12-21', months)


def test_months_that_are_no_whole_year_are_refused(months):
    with pytest.raises(ValueError, match='274 days, not 365'):
        on('2019-12-31', months[:3])


def test_the_mood_is_the_same_every_time_and_stays_in_its_bands():
    seen = [mood(1100, d) for d in range(1, 366)]
    assert seen == [mood(1100, d) for d in range(1, 366)]
    assert all(0 <= m < 1 and band == int(m * 5) + 1 for m, band in seen)
    assert {band for _, band in seen} == {1, 2, 3, 4, 5}


def test_the_mood_moves_slowly_from_one_five_day_spell_to_the_next():
    # the steepest part of 3f^2 - 2f^3 over a fifth of the way is 0.296
    m = [mood(1100, d)[0] for d in range(1, 366)]
    assert max(abs(a - b) for a, b in zip(m, m[1:])) < 0.3


def test_the_mood_goes_on_over_new_year():
    assert mood(1100, 366) == mood(1101, 1)


@pytest.mark.parametrize('year, doy, value, band', [(1039, 1, 0.029887, 1), (1093, 1, 0.902673, 5), (1100, 355, 0.775964, 4)])
def test_the_mood_of_these_days_never_changes(year, doy, value, band):
    """Written down on 2027-01-02. A change here changes the mood in every game and on every website."""
    m, b = mood(year, doy)
    assert (round(m, 6), b) == (value, band)


def test_the_sign_has_the_calendar_the_script_reads(months, weekdays):
    page = castle_mood_html(months, weekdays)
    assert page.count('<li data-days="91">') == 3 and '<li data-days="92">Moacir</li>' in page
    assert '<li>Forrday</li>' in page and 'data-epoch="2019,1093"' in page
    assert '<strong class="castle-mood__status"' in page and 'data-place' not in page


def test_the_sign_takes_its_options(months, weekdays):
    page = castle_mood_html(months, weekdays, about=('/x/?a=1&b=2', 'Why "so"'), place='inline', layer='bts', credit='<b>who</b>', words={'title': 'The <sign>'})
    assert 'href="/x/?a=1&amp;b=2"' in page and 'Why &quot;so&quot;' in page
    assert 'data-place="inline"' in page and 'data-layer="bts"' in page
    assert '<p class="castle-mood__from"><b>who</b></p>' in page and 'The &lt;sign&gt;' in page


def test_the_sign_stops_on_a_short_year_and_on_a_missing_name(months, weekdays):
    with pytest.raises(SystemExit, match='274 days, not 365'):
        castle_mood_html(months[:3], weekdays)
    with pytest.raises(SystemExit, match='4 band names for 5 bands'):
        castle_mood_html(months, weekdays, names=['a', 'b', 'c', 'd'])


class Page:
    def __init__(self, url, html):
        self.url, self.html = url, html


class Site:
    def __init__(self, *pages):
        self.pages = pages


ENTRY = ('<section class="entry x" id="bahyum"><div class="layer public"><p>A castle &amp; its mood.</p><p class="src src-pub">s</p></div>'
         '<div class="layer bts"><p class="bts-label">B</p><p>Opening.</p><h4 id="moody">Moody</h4><p>It eats.</p>'
         '<p><strong>Visual reference</strong></p><h4 id="village">V</h4><p>Other.</p><p class="abridged-note">n</p></div></section>')


def test_the_castle_is_told_in_the_entrys_own_words():
    site = Site(Page('/lore/land/', ENTRY))
    assert castle_mood._entry(site, '/lore/land/#bahyum')[0] == '<p>A castle &amp; its mood.</p>'
    c = {'entry': '/lore/land/#bahyum', 'part': 'moody', 'title': 'T', 'abridged': 'A', 'more': 'M', 'inside_title': 'I', 'inside_more': 'More on {name}',
         'inside': [{'name': 'Bahyum', 'entry': '/lore/land/#bahyum'}]}
    told = castle_mood._castle(site, c)
    assert told['btsHtml'] == '<p>Opening.</p><p>It eats.</p>'
    assert told['inside'][0]['more'] == 'More on Bahyum'
    assert castle_mood._plain(told['html']) == 'A castle & its mood.'


def test_an_entry_or_a_part_that_is_gone_stops_the_build():
    site = Site(Page('/lore/land/', ENTRY))
    with pytest.raises(SystemExit, match='no World Lore entry'):
        castle_mood._entry(site, '/lore/land/#gone')
    with pytest.raises(SystemExit, match='no part "gone"'):
        castle_mood._castle(site, {'entry': '/lore/land/#bahyum', 'part': 'gone'})


def test_what_other_sites_get(tmp_path, months, weekdays):
    castle_mood.share(str(tmp_path), 'https://example.test', months, weekdays, about=('/lore/bahyum-meter/', 'What each mood means'), bad_from=4)
    data = tmp_path / 'data'
    info = json.loads((data / 'castle-mood.json').read_text('utf-8'))
    assert info['epoch'] == {'earth': 2019, 'vraki': 1093} and info['bad_from'] == 4 and info['languages'] == {}
    by_day = {e['utc']: e for e in info['examples']}
    assert by_day['2024-02-28']['vraki'] == by_day['2024-02-29']['vraki'] and by_day['2024-02-28']['mood'] == by_day['2024-02-29']['mood']
    for e in info['examples']:
        m, band = mood(e['vraki']['year'], e['vraki']['doy'])
        assert (e['mood'], e['band'], e['name']) == (round(m, 6), band, castle_mood.NAMES[band - 1])
    meter = (data / 'castle-mood.html').read_text('utf-8')
    assert 'href="https://example.test/lore/bahyum-meter/"' in meter and 'href="/' not in meter
    assert 'data-castle-mood-src="castle-mood.html"' in (data / 'castle-mood-example.html').read_text('utf-8')
