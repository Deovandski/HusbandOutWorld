"""The travel rules and the list of paths, joined with the map (tools/travel.py, tools/paths.py, tools/gates.py, tools/districts.py)."""
import json
import types

import pytest

import districts
import gates
import paths
import small_world
import travel

LEVELS = {'circles': {1: {'bandits': 2, 'nature': 1, 'hash': 4}}, 'places': {'home': {'hash': 3}}}


def test_rules_that_fit_the_map():
    travel._check(small_world.rules(), small_world.world())


@pytest.mark.parametrize('change, says', [
    (lambda r: r['fares'].update(main_roads=[['home', 'x']]), 'main road home–x names a place'),
    (lambda r: r['fares'].update(main_roads=[['forway', 'far']]), 'main road forway–far is not a road'),
    (lambda r: r['crossings'][0].update(place='x'), 'the ferry names a place'),
    (lambda r: r['crossings'][0].update(sides=[['forway']]), 'the ferry names a road far–forway'),
    (lambda r: r['private_only'].update(places=['x']), 'private_only names x'),
    (lambda r: r['guild_rides'][0].update(stops={'home': 'x'}), 'the guild stops at home › x'),
    (lambda r: r['guild_rides'][0].update(house='x'), 'the guild names a house x'),
    (lambda r: r['guild_rides'][0].update(roads=[['home', 'x']]), 'the guild names a road home–x'),
    (lambda r: r.update(ways=[{'id': 'walk'}]), 'the ways need "shared"'),
])
def test_a_rule_the_map_does_not_have_stops_the_build(change, says):
    rules = small_world.rules()
    change(rules)
    with pytest.raises(SystemExit, match=says):
        travel._check(rules, small_world.world())


def test_a_road_inn_is_at_its_nearest_circle_and_a_camp_far_away_is_none():
    assert travel.road_inns(small_world.world(), {1, 2, 3}, near=20) == [{'id': 'warm-inn', 'name': 'Warm Inn', 'circle': 2}]
    assert travel.road_inns(small_world.world(), set()) == []


def test_what_a_trip_needs():
    out = travel.published(small_world.rules(), small_world.world(), LEVELS, small_world.stretches())
    circles = {c['id']: c for c in out['circles']}
    assert circles[1]['d'] == [2, 1, 4] and 'd' not in circles[2]
    assert circles[4]['water'] == 'sea' and 'water' not in circles[1]
    far, forway = out['routes']
    assert far['main'] and far['private_only'] and 'main' not in forway and 'private_only' not in forway
    assert out['lanes'] == [{'from': 'far', 'to': 'beyond', 'ids': [5], 'heading': 'east', 'private_only': True, 'nature': 3}]
    assert out['map'] == {'w': 100, 'h': 100, 'km_per_px': 2} and out['levels'] == {'1': 'Low'}
    places = {p['id']: p for p in out['places']}
    assert places['home']['d'] == [0, 0, 3] and places['beyond']['off_map'] and places['home-embassy']['in'] == 'home'
    assert len(out['_about']) == 2 and out['fares'] == small_world.rules()['fares']


def test_the_list_of_paths_fits_the_map():
    data = {'format': 1, 'paths': small_world.stretches()}
    assert paths.check(data, small_world.world(), small_world.zones()) == []
    del data['paths'][1]
    assert paths.check(data, small_world.world(), small_world.zones()) == ['paths.json has no stretch from 1 to 2, on the road from home to far']
    data['paths'][0]['zones'] = ['moon']
    assert 'home~1 in paths.json is in a zone that zones.json does not have' in paths.check(data, small_world.world(), small_world.zones())


def test_a_road_over_a_circle_that_is_not_there():
    world = small_world.world()
    world['routes'][1]['ids'] = [77]
    wrong = paths.check({'format': 1, 'paths': small_world.stretches()}, world, small_world.zones())
    assert 'the road from home to forway goes by 77, which is not on the map' in wrong


def test_another_format_is_refused():
    assert 'format 2' in paths.check({'format': 2}, {}, {})[0]


def test_the_danger_of_a_stretch_is_the_worst_on_it(tmp_path, monkeypatch):
    own = tmp_path / 'content'
    own.mkdir()
    (own / 'zones.json').write_text(json.dumps(small_world.zones()))
    rows = small_world.stretches()[:4] + [{'id': 'air', 'a': 'home', 'b': 'far', 'on': 'air', 'who': ['winga'], 'zones': ['land', 'water'], 'roads': []}]
    (own / 'paths.json').write_text(json.dumps({'format': 1, 'paths': rows}))
    (tmp_path / 'data').mkdir()
    monkeypatch.setattr(paths, 'CONTENT', str(own))
    levels = {'circles': {1: {'bandits': 1, 'nature': 3, 'hash': 5}, 2: {'bandits': 2, 'nature': 1, 'hash': 3}}}
    paths.write(str(tmp_path), small_world.world(), levels)
    danger = {s['id']: s['danger'] for s in json.loads((tmp_path / 'data' / 'paths.json').read_text('utf-8'))['paths']}
    assert danger['1~2'] == [2, 3, 3], 'the lowest Hash band has the most Hash'
    assert danger['3~4'] == [2, 2, 2], 'no circle of its own: its zones'
    assert danger['air'] == [2, 2, 2]


@pytest.fixture
def layouts(tmp_path, monkeypatch):
    town = {'id': 'home', 'frame': {'space': 'world'},
            'gates': [{'id': 'g', 'kind': 'road', 'at': [12, 50], 'joins': ['home~10', 'home~2'], 'bends': {'10': [[15, 51]]}}, {'id': 'free', 'kind': 'dock', 'at': [1, 1]}],
            'districts': [{'id': 'w', 'name': 'west', 'kind': 'district', 'points': []}, {'id': 'e', 'name': 'East', 'kind': 'level', 'points': []},
                          {'id': 'p', 'name': 'Maybe', 'kind': 'district', 'basis': 'proposed', 'points': []}, {'id': 'b', 'name': 'B', 'kind': 'business', 'points': []}]}
    (tmp_path / 'home.json').write_text(json.dumps(town))
    (tmp_path / 'far.json').write_text(json.dumps({**town, 'id': 'far', 'frame': {'space': 'own'}}))
    (tmp_path / 'README.md').write_text('not a town')
    monkeypatch.setattr(gates, 'LAYOUTS', str(tmp_path))
    monkeypatch.setattr(districts, 'LAYOUTS', str(tmp_path))
    return tmp_path


def test_a_road_ends_at_its_gate(layouts):
    found = gates.read()
    assert [g['id'] for g in found] == ['g', 'free'], 'a layout with its own scale has no place on the map'
    assert gates.by_stretch(found) == {'home~2': [[12, 50]], 'home~10': [[15, 51], [12, 50]]}


def test_a_proposed_district_is_never_shown(layouts):
    assert {k: [d['name'] for d in v] for k, v in districts.read().items()} == {'home': ['East', 'west']}


def test_no_layouts_no_gates(monkeypatch, tmp_path):
    monkeypatch.setattr(gates, 'LAYOUTS', str(tmp_path / 'none'))
    monkeypatch.setattr(districts, 'LAYOUTS', str(tmp_path / 'none'))
    assert gates.read() == [] and districts.read() == {}


def test_the_real_files_are_published(tmp_path):
    import zones
    world = zones.expand(*zones.load())[0]
    m = types.SimpleNamespace(CONTENT=paths.CONTENT)
    travel.build(types.SimpleNamespace(out=str(tmp_path)), m, world, {'circles': {}, 'places': {}})
    out = {n: json.loads((tmp_path / 'data' / n).read_text('utf-8')) for n in ('travel.json', 'paths.json', 'winga-mail.json')}
    assert {r['from'] for r in out['travel.json']['routes']} <= {p['id'] for p in out['travel.json']['places']}
    days = out['winga-mail.json']['days']
    assert all(days[i][j] == days[j][i] for i in range(len(days)) for j in range(len(days))), 'a letter takes as long back as there'


def test_without_rules_nothing_is_written(tmp_path):
    travel.build(types.SimpleNamespace(out=str(tmp_path)), types.SimpleNamespace(CONTENT=str(tmp_path)), {}, {})
    assert list(tmp_path.iterdir()) == []
