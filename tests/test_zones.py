"""The zones every layer of the map is made of (tools/zones.py)."""
import json
import sys

import pytest

import small_world
import zones

SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10]]
NEXT = [[10, 0], [20, 0], [20, 10], [10, 10]]
HOLE = [[3, 3], [3, 6], [6, 6], [6, 3]]


@pytest.fixture
def files():
    return small_world.world(), small_world.water(), small_world.habitats(), small_world.zones()


def test_inside_leaves_a_hole_out():
    assert zones.inside(5, 5, [SQUARE]) and not zones.inside(15, 5, [SQUARE])
    assert not zones.inside(5, 5, [SQUARE, HOLE]) and zones.inside(1, 1, [SQUARE, HOLE])


def test_distance_to_the_nearest_border():
    assert zones.distance(13, 14, [SQUARE]) == 5
    assert zones.distance(5, 4, [SQUARE]) == 4


def test_area_says_which_way_a_ring_runs():
    assert zones.area(SQUARE) == 100 and zones.area(SQUARE[::-1]) == -100


def test_two_neighbours_become_one_shape():
    ring, = zones.join([[SQUARE], [NEXT]])
    assert sorted(ring) == [[0, 0], [0, 10], [20, 0], [20, 10]] and zones.area(ring) == 200


def test_a_lake_in_a_forest_stays_a_hole():
    outer, hole = zones.join([[SQUARE, HOLE]])
    assert zones.area(outer) == 100 and zones.area(hole) == -9
    assert not zones.inside(5, 5, [outer, hole])


def test_a_zone_that_fills_the_hole_closes_it():
    ring, = zones.join([[SQUARE, HOLE], [HOLE]])
    assert zones.area(ring) == 100


def test_zones_apart_stay_two_shapes_largest_first():
    big = [[100, 0], [150, 0], [150, 50], [100, 50]]
    assert [abs(zones.area(r)) for r in zones.join([[SQUARE], [big]])] == [2500, 100]


def test_a_round_area():
    ring = zones.round_area(50, 50, 10)
    assert len(ring) == 24 and ring[0] == [60, 50] and ring[6] == [50, 60]


def test_a_circle_stands_on_land_or_in_its_own_water(files):
    world, _, _, z = files
    got = zones.circle_zones(world, z['zones'])
    assert got == {1: 'land', 2: 'land', 3: 'land', 4: 'water', 5: 'water', 6: 'land'}
    world['circles'][3]['x'] = 48              # a boat's circle by the shore is in the nearest water
    world['circles'][0]['zone'] = 'water'      # and a zone written on a circle wins
    got = zones.circle_zones(world, z['zones'])
    assert got[4] == 'water' and got[1] == 'water'


def test_every_name_of_a_zone_becomes_its_shape(files):
    before = json.dumps(files)
    world, water, hab, z = zones.expand(*files)
    assert json.dumps(files) == before, 'the files themselves stay as they are'
    assert abs(zones.area(water['regions'][0]['shapes'][0])) == 50 * 100 / 4      # drawn at half the size
    assert len(hab['areas'][0]['shapes']) == 2 and hab['areas'][1]['shapes'] == [[[1, 1], [2, 1], [2, 2]]]
    assert abs(zones.area(world['economy'][0]['shapes'][0])) == 100 * 100
    areas = {a['id']: a for a in world['factions'][0]['areas']}
    assert areas['gang-1-reach']['reaches'] and abs(zones.area(areas['gang-1-reach']['shapes'][0])) == 50 * 100
    assert areas['gang-2']['shapes'][0][0] == [15, 50] and areas['gang-3']['shapes'][0][0] == [46, 20]


def test_danger_is_the_grounds_unless_a_place_has_its_own(files):
    world, _, _, z = zones.expand(*files)
    d = world['danger']
    assert d['circles']['1'] == [2, 1] and d['circles']['2'] == [3, 1] and d['circles']['4'] == [1, 2]
    assert d['hash']['bands']['places'] == {'home': 4, 'far': 1} and d['hash']['bands']['circles']['4'] == 2
    land, water = z['zones']
    assert land['circles'] == [1, 2, 3, 6] and land['towns'] == ['home'] and land['neighbours'] == ['water'] and water['neighbours'] == ['land']
    assert world['zones'][0]['ids'] == [1, 2, 3, 6]


def test_a_map_that_fits_has_nothing_wrong(files):
    assert zones.check(*files) == []


def test_a_border_moved_in_one_zone_only(files):
    files[3]['zones'][0]['shapes'][0][1] = [49, 0]
    wrong = zones.check(*files)
    assert any('neighbours must share every point' in x for x in wrong)


@pytest.mark.parametrize('change, says', [
    (lambda w, r, h, z: z['zones'][1].update(id='land'), 'two zones have the same id'),
    (lambda w, r, h, z: z['zones'][0].update(region='nowhere'), 'no region "nowhere"'),
    (lambda w, r, h, z: z['zones'][0].update(hash=6), 'a level is out of range'),
    (lambda w, r, h, z: z['zones'][0].update(table='x'), 'no encounter table "x"'),
    (lambda w, r, h, z: z['zones'][0].update(economy=['x']), 'no economic region "x"'),
    (lambda w, r, h, z: r['regions'][0].update(zones=['x']), 'water region W1: no zone "x"'),
    (lambda w, r, h, z: h['areas'][0].update(towns=['x']), 'habitat area fields: no city "x"'),
    (lambda w, r, h, z: w['factions'][0]['areas'][2].update(village='x'), 'faction gang: no village "x"'),
    (lambda w, r, h, z: w['circles'][0].update(zone='x'), 'road circle 1: no zone "x"'),
])
def test_what_does_not_fit_is_said(files, change, says):
    change(*files)
    assert any(says in x for x in zones.check(*files)), zones.check(*files)


def test_the_real_map_fits(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(sys, 'argv', ['zones.py', '--write', str(tmp_path)])
    zones.main()
    assert 'fit together' in capsys.readouterr().out
    written = json.loads((tmp_path / 'zones.json').read_text('utf-8'))
    world = json.loads((tmp_path / 'world-map.json').read_text('utf-8'))
    assert sum(len(z['circles']) for z in written['zones']) == len(world['circles'])


def test_a_map_that_does_not_fit_stops_the_build(monkeypatch, files):
    files[3]['zones'][0].update(hash=6)
    monkeypatch.setattr(zones, 'load', lambda: files)
    with pytest.raises(SystemExit, match='a level is out of range'):
        zones.main()
