"""How long a letter takes (tools/winga_mail.py), on a small world worked out by hand, and its command line on the real one."""
import runpy
import sys

import pytest

import small_world
import winga_mail
from winga_mail import Post


def post(**rule):
    return Post({**small_world.winga(), **rule}, small_world.world(), small_world.stretches())


def test_two_circles_a_day():
    p = post()
    assert p.circles('home', 'far') == 4 and p.days('home', 'far') == 2 and p.way('home', 'far') == [1, 2, 3, 4]
    assert post(circles_per_day=3).days('home', 'far') == 2, 'a day that has begun counts'


def test_an_answer_takes_as_long_back():
    p = post()
    assert p.answer('home', 'far') == 4 and p.answer('home', 'home') == 1


def test_a_short_way_still_takes_a_day_and_a_letter_within_town_none():
    p = post()
    assert p.circles('home', 'forway') == 1 and p.days('home', 'forway') == 1 and p.days('home', 'home') == 0


def test_a_landmark_has_its_citys_mail():
    assert post().days('home-embassy', 'far') == 2 and post().nearest('home-embassy') == 'home'


def test_a_village_has_its_mail_at_the_nearest_embassy():
    p = post()
    assert p.nearest('ham') == 'far', 'two circles to far (3 and 4), and three to home'
    assert p.days('ham', 'far') is None and p.answer('ham', 'far') is None


def test_an_outpost_gets_mail_without_an_embassy():
    world = small_world.world()
    world['places'].append({'id': 'camp', 'name': 'Camp', 'kind': 'poi', 'x': 41, 'y': 22})
    flights = small_world.stretches() + [{'id': '3~camp', 'a': 3, 'b': 'camp', 'on': 'air', 'who': ['winga'], 'points': [[40, 30]], 'zones': ['land'], 'roads': []}]
    p = Post({**small_world.winga(), 'outposts': {'ham': 'camp'}}, world, flights)
    assert p.way('home', 'ham') == [1, 2, 3, (40, 30)] and p.days('home', 'ham') == 2 and p.nearest('ham') == 'ham'


def test_a_storm_keeps_a_winga_on_the_ground_for_a_day():
    p = post()
    assert p.held('home', 'far', 100, lambda day, at: False) == []
    # the first day is over circles 1 and 2, the second over 3 and 4
    assert p.held('home', 'far', 100, lambda day, at: (day, at) == (100, 2)) == [0]
    assert p.held('home', 'far', 100, lambda day, at: (day, at) == (102, 3)) == [], 'the storm comes after it has passed'
    assert p.held('home', 'far', 100, lambda day, at: day in (100, 102)) == [0, 1], 'the first storm pushes it into the second'


def test_examples_that_no_longer_fit_the_roads():
    winga_mail.check(post())
    with pytest.raises(SystemExit, match='home to far is 9 circles and 5 days, but the roads of content/world-map.json make it 4 and 2'):
        winga_mail.check(post(examples=[['home', 'far', 9, 5]]))
    with pytest.raises(SystemExit, match='does not have both'):
        winga_mail.check(post(examples=[['home', 'x', 1, 1]]))
    with pytest.raises(SystemExit, match='the mail of ham is at home'):
        winga_mail.check(post(nearest_examples=[['ham', 'home']]))


def test_storm_examples():
    bad = lambda day, at: day == 7
    winga_mail.check_storms(post(storm_examples=[['home', 'far', 7, 3], ['home', 'far', 9, 2]]), bad)
    with pytest.raises(SystemExit, match='takes 2 days, and here it takes 3'):
        winga_mail.check_storms(post(storm_examples=[['home', 'far', 7, 2]]), bad)


def test_a_winga_rests_at_least_once_a_day():
    winga_mail.check_stops(post())
    with pytest.raises(SystemExit, match='without a rest stop'):
        winga_mail.check_stops(post(rest_stops=[]))
    with pytest.raises(SystemExit, match='stop is at 99, where no Winga flies'):
        winga_mail.check_stops(post(rest_stops=[{'id': 'stop', 'kind': 'winga-rest', 'by': [99]}]))
    with pytest.raises(SystemExit, match='needs its x and y'):
        winga_mail.check_stops(post(rest_stops=[{'id': 'stop', 'kind': 'inn', 'by': [2]}]))


def test_where_the_rest_stops_are():
    stops = [{'id': 'a', 'kind': 'winga-rest', 'by': [2]}, {'id': 'warm-inn', 'kind': 'inn', 'by': [2]}, {'id': 'c', 'kind': 'inn', 'by': [2], 'x': 1, 'y': 2}]
    assert [(s['x'], s['y']) for s in winga_mail.rest_stops(post(rest_stops=stops))] == [(30, 50), (31, 52), (1, 2)]


def test_the_open_ocean_is_what_is_far_from_land():
    world, zones = small_world.world(), small_world.zones()['zones']
    # circle 4 is 20 km from the shore and circle 5 is 98
    assert winga_mail.open_ocean(small_world.winga(), world, zones) == [5]
    assert winga_mail.open_ocean({**small_world.winga(), 'shore_km': 10}, world, zones) == [4, 5]
    winga_mail.check_ocean(small_world.winga(), world, zones)
    with pytest.raises(SystemExit, match=r'should be \[5\]'):
        winga_mail.check_ocean({**small_world.winga(), 'open_ocean': []}, world, zones)


def test_a_line_only_some_letters_take():
    line = {'from': 'home', 'to': 'forway', 'carries': 'news'}
    assert winga_mail.own_lines(post(own_lines=[line])) == [{**line, 'circles': 1, 'days': 1, 'way': [6]}]
    with pytest.raises(SystemExit, match='no Winga can fly the line from home to beyond'):
        winga_mail.own_lines(post(own_lines=[{'from': 'home', 'to': 'beyond'}]))


def test_what_the_games_read():
    out = winga_mail.published(small_world.winga(), small_world.world(), small_world.stretches(), small_world.zones()['zones'])
    assert out['embassies'] == ['far', 'forway', 'home']
    assert out['days'] == [[0, 3, 2], [3, 0, 1], [2, 1, 0]]
    assert out['ways'][0] == [[4, 3, 2, 1, 6], [4, 3, 2, 1]] and out['nearest'] == {'ham': 'far'}
    assert out['zones'] == {'1': 'land', '2': 'land', '3': 'land', '4': 'water', '6': 'land'}


WEATHER = '''
class Weather:
    def __init__(self, data): self.data = data
    def climate(self, name): return name
    def at(self, day, hour, x, y, climate): return {'kind': 'storm' if (day, climate) == (5, 'wet') else 'clear'}
'''


def test_storms_come_from_the_atlas(tmp_path):
    (tmp_path / 'weather').mkdir()
    (tmp_path / 'weather' / 'weather.py').write_text(WEATHER)
    (tmp_path / 'weather' / 'weather.json').write_text('{"zones": {"wet": ["water"], "dry": ["land"]}}')
    p = post()
    bad = winga_mail.storms(p, small_world.zones()['zones'], str(tmp_path))
    assert bad(5, 4) and not bad(5, 1) and not bad(6, 4)
    assert p.held('home', 'far', 4, bad) == [1]


@pytest.mark.parametrize('args, says', [
    (['sanbi', 'forway'], 'sanbi to forway: '), (['bahyum'], 'bahyum: its mail is at '), ([], 'forw'),
    (['aldemeri', 'sanbi'], 'Winga mail flies only between embassies')])
def test_the_command_line(monkeypatch, capsys, args, says):
    monkeypatch.setattr(sys, 'argv', ['winga_mail.py', *args])
    runpy.run_path(winga_mail.__file__, run_name='__main__')
    assert says in capsys.readouterr().out


def test_a_letter_on_a_day_needs_the_weather(monkeypatch):
    monkeypatch.setattr(sys, 'argv', ['winga_mail.py', 'sanbi', 'forway', '9'])
    with pytest.raises(SystemExit, match='needs two towns with an embassy'):
        runpy.run_path(winga_mail.__file__, run_name='__main__')
