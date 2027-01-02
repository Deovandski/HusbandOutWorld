"""What arrives from Vraki Atlas every day: the city views, the fact sheets, the seasons, the map's data and the shared map.

Each tool copies from a made-up clone into a folder of the test, never into content/. What they refuse matters most: the
games read these files too.
"""
import json
import os
import shutil
import struct
import sys
import zlib

import pytest

import atlas_data
import city_views
import fact_sheets
import seasons
import shared_map

CONTENT = os.path.join(city_views.ROOT, 'content')


def png(w, h):
    def part(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 0, 0, 0, 0)) + part(b'IDAT', zlib.compress(b'\0' * (w + 1) * h)) + part(b'IEND', b'')


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data if isinstance(data, bytes) else json.dumps(data).encode())


def change(path, **new):
    data = json.loads(path.read_text('utf-8'))
    data.update(new)
    write(path, data)


@pytest.fixture
def call(monkeypatch, capsys):
    """call(tool, '--check'): what its main() printed, or what it stopped with."""
    def main(tool, *args):
        monkeypatch.setattr(sys, 'argv', [tool.__name__, *map(str, args)])
        tool.main()
        return capsys.readouterr().out
    return main


# ------------------------------------------------------------------ the city views

def view(i, **more):
    return {'id': i, 'format': city_views.FORMAT, 'size': [40, 20], 'pictures': {'pixel': {'file': f'pixel/{i}.png', 'size': [40, 20]}},
            'points': [{'id': 'hall', 'at': [5, 5]}], 'exits': [{'id': 'road', 'at': [0, 10]}], 'walk': ['10a'] * 5, **more}


@pytest.fixture
def views(tmp_path, monkeypatch):
    """A clone of the Atlas with a town, and the inside of it."""
    atlas = tmp_path / 'atlas'
    write(atlas / 'views/types.json', {'default': 'pixel', 'types': [{'id': 'pixel'}]})
    write(atlas / 'views/home.json', view('home', doors=[{'id': 'gate', 'at': [5, 5], 'point': 'hall', 'to': 'home-inside', 'arrive': 'out'}]))
    write(atlas / 'views/pixel/home.png', png(40, 20))
    inside = view('home-inside', side='inside', of='home', doors=[{'id': 'out', 'at': [1, 1], 'to': 'home', 'arrive': 'gate'}], parent='home',
                  floors=[{'id': 'f1', 'x': [0, 40], 'y': 3}], rooms=[{'id': 'r1', 'area': [[0, 0], [5, 5]]}], ways=[{'id': 'w1', 'points': [[1, 1]]}])
    inside['pictures']['pixel']['file'] = 'sides/pixel/home-inside.png'
    write(atlas / 'views/sides/home-inside.json', inside)
    write(atlas / 'views/sides/pixel/home-inside.png', png(80, 40))
    inside['pictures']['pixel']['size'] = [80, 40]
    write(atlas / 'views/sides/home-inside.json', inside)
    write(atlas / 'drafts/layouts/home.json', {'id': 'home'})
    here = tmp_path / 'here'
    write(here / 'README.md', b'kept')
    write(here / 'layouts/old.json', {})
    monkeypatch.setattr(city_views, 'HERE', str(here))
    return atlas


def test_the_city_views_are_copied_and_what_is_gone_goes(views, tmp_path, call):
    said = call(city_views, '--atlas', views)
    assert '7 files changed: home, home-inside, old' in said and '1 places, 1 second views, 2 pictures, whole' in said
    assert '::warning::home has a layout in content/city-views/ and is not in content/world-map.json' in said
    here = tmp_path / 'here'
    assert (here / 'README.md').read_bytes() == b'kept' and not (here / 'layouts/old.json').exists()
    assert call(city_views, '--atlas', views).startswith('0 files changed')
    city_views.publish(str(tmp_path / 'site'))
    index = json.loads((tmp_path / 'site/data/city-views/index.json').read_text())
    assert index == {'format': city_views.FORMAT, 'views': ['home'], 'sides': ['home-inside'], 'layouts': ['home']}
    assert not (tmp_path / 'site/data/city-views/README.md').exists()
    write(here / 'stray.json', {})
    with pytest.raises(SystemExit, match='home-inside|stray'):
        call(city_views, '--check')


@pytest.mark.parametrize('file, new, says', [
    ('home', {'format': 99}, 'format 99: this repository and the games read format'),
    ('home', {'id': 'other'}, 'its id is not its file name'),
    ('home', {'pictures': {}}, 'no pixel picture'),
    ('home', {'pictures': {'pixel': {'file': '../../secret.png', 'size': [40, 20]}}}, 'a picture this repository does not know'),
    ('home', {'pictures': {'pixel': {'file': 'pixel/home.png', 'size': [80, 20]}}}, 'not a picture in the shape of 40 x 20'),
    ('home', {'points': [{'id': 'hall', 'at': [41, 5]}]}, 'hall is outside the picture'),
    ('home', {'walk': ['9a'] * 5}, 'a row of walk is not as wide'),
    ('home', {'walk': ['10a'] * 4}, 'walk is not as high'),
    ('home', {'walk': None}, 'TypeError'),
    ('home', {'doors': [{'id': 'gate', 'at': [1, 1], 'to': 'moon', 'arrive': 'x'}]}, 'leads to moon, which is not a view'),
    ('home', {'doors': [{'id': 'gate', 'at': [1, 1], 'point': 'attic', 'to': 'home-inside', 'arrive': 'out'}]}, 'is at attic, which is not one of its points'),
    ('home', {'doors': [{'id': 'gate', 'at': [1, 1], 'to': 'home-inside', 'arrive': 'x'}]}, 'comes out at x, which is not a door of home-inside'),
    ('home', {'doors': [{'id': 'gate', 'at': [1, 1], 'to': 'back'}] * 2}, 'two doors called gate'),
    ('home', {'enter': 'moon'}, 'its enter is moon, which is not a view'),
    ('sides/home-inside', {'side': 'In side'}, 'has more than small letters'),
    ('sides/home-inside', {'zone': 'x'}, 'says one thing about where it is'),
    ('sides/home-inside', {'of': '../x'}, 'which is not the id of a place'),
    ('sides/home-inside', {'of': 'far'}, 'a second view of far, which has no layout'),
])
def test_a_city_view_that_is_not_whole_is_refused(views, call, tmp_path, file, new, says):
    change(views / f'views/{file}.json', **new)
    with pytest.raises(SystemExit) as stop:
        call(city_views, '--atlas', views)
    assert says in str(stop.value)
    assert (tmp_path / 'here/layouts/old.json').exists(), 'nothing was copied'


def test_a_zone_that_is_not_there_and_a_shared_view(views, call):
    path = views / 'views/sides/home-inside.json'
    whole = json.loads(path.read_text())
    del whole['of']
    write(path, {**whole, 'zone': 'the-moon'})
    with pytest.raises(SystemExit, match='not the id of a zone'):
        call(city_views, '--atlas', views)
    write(path, {**whole, 'shared': 1})
    with pytest.raises(SystemExit, match='its shared is not true'):
        call(city_views, '--atlas', views)
    write(path, {**whole, 'shared': True})
    call(city_views, '--atlas', views)


def test_a_door_with_no_way_back(views):
    a, b = {'doors': [{'id': 'x', 'to': 'b', 'arrive': 'y'}], 'points': []}, {'doors': [{'id': 'y', 'to': 'c', 'arrive': 'z'}], 'points': []}
    assert any('there is no way back: y leads to c' in w for w in city_views.lost({'a': a, 'b': b, 'c': {'doors': [{'id': 'z', 'to': 'back'}], 'points': []}}))


def test_a_link_is_never_followed(views, call):
    target = views / 'views/pixel/home.png'
    target.rename(views / 'elsewhere.png')
    target.symlink_to(views / 'elsewhere.png')
    with pytest.raises(SystemExit, match='pixel/home.png is a link'):
        call(city_views, '--atlas', views)


def test_odd_types_and_odd_names(views, call):
    write(views / 'drafts/layouts/Bad Name.json', {})
    with pytest.raises(SystemExit, match='layouts/Bad Name.json: its name'):
        call(city_views, '--atlas', views)
    write(views / 'views/types.json', {'default': 'oil', 'types': [{'id': 'pixel'}]})
    with pytest.raises(SystemExit, match='the default type is not in the list'):
        call(city_views, '--atlas', views)


def test_the_size_of_a_picture():
    from io import BytesIO
    from PIL import Image
    assert city_views.picture_size(png(40, 20)) == (40, 20) and city_views.picture_size(b'GIF89a') is None
    for kind, options in (('RGB', {}), ('RGB', {'lossless': True}), ('RGBA', {})):
        raw = BytesIO()
        Image.new(kind, (33, 17), (9, 9, 9, 99)[:len(kind)]).save(raw, 'WEBP', **options)
        assert city_views.picture_size(raw.getvalue()) == (33, 17)
    assert city_views.picture_size(b'RIFF0000WEBPVP8X' + b'\0' * 8 + b'\x20\0\0\x10\0\0') == (33, 17)
    assert city_views.picture_size(b'RIFF0000WEBPxxxx') is None


# ------------------------------------------------------------------ the fact sheets

@pytest.fixture
def facts(tmp_path, monkeypatch):
    atlas = tmp_path / 'atlas'
    shutil.copytree(fact_sheets.HERE, atlas / 'facts', ignore=shutil.ignore_patterns('README.md'))
    here = tmp_path / 'here'
    write(here / 'gone.json', {})
    monkeypatch.setattr(fact_sheets, 'HERE', str(here))
    return atlas


def test_the_fact_sheets_are_copied_and_published(facts, tmp_path, call):
    said = call(fact_sheets, '--atlas', facts)
    assert 'gone.json' in said and ', whole' in said and not (tmp_path / 'here/gone.json').exists()
    fact_sheets.publish(str(tmp_path / 'site'))
    index = json.loads((tmp_path / 'site/data/facts/index.json').read_text())
    assert index['places'] == fact_sheets.places(str(tmp_path / 'here')) != []
    write(tmp_path / 'here/examples/stray.json', {})
    with pytest.raises(SystemExit, match='files no fact sheet uses: examples/stray.json'):
        call(fact_sheets, '--check')


@pytest.mark.parametrize('new, says', [
    ({'format': 99}, 'format 99'), ({'place': 'other'}, 'its place is not its file name'), ({'extra': 1.5}, 'extra is 1.5, not a text or a whole number'),
    ({'extra': [{'a': True}]}, r'extra\[0\].a is true'), ({'limits': [{'id': '../x'}]}, 'is not a file name'), ({'limits': [{'id': 'nothing'}]}, 'FileNotFoundError')])
def test_a_fact_sheet_that_is_not_whole_is_refused(facts, call, new, says):
    place = fact_sheets.places(str(facts / 'facts'))[0]
    change(facts / f'facts/{place}.json', **new)
    with pytest.raises(SystemExit, match=says):
        call(fact_sheets, '--atlas', facts)


def test_a_fact_sheet_without_a_field(facts, call):
    path = facts / f'facts/{fact_sheets.places(str(facts / "facts"))[0]}.json'
    sheet = json.loads(path.read_text('utf-8'))
    del sheet['effects']
    write(path, sheet)
    with pytest.raises(SystemExit, match='it has no effects'):
        call(fact_sheets, '--atlas', facts)


def test_a_sheet_that_names_a_spot_the_map_does_not_have(facts, call):
    path = facts / f'facts/{fact_sheets.places(str(facts / "facts"))[0]}.json'
    sheet = json.loads(path.read_text('utf-8'))
    sheet['fixed'].append({'at': 'places/atlantis'})
    sheet['effects'].append({'zone': 'the-moon'})
    write(path, sheet)
    said = call(fact_sheets, '--atlas', facts)
    assert 'places/atlantis' in said and 'zones/the-moon' in said


# ------------------------------------------------------------------ the seasons

@pytest.fixture
def year(tmp_path, monkeypatch):
    atlas = tmp_path / 'atlas/seasons'
    for name in seasons.FILES:
        write(atlas / name, open(os.path.join(seasons.HERE, name), 'rb').read())
    for name in seasons.PICTURES:
        write(atlas / f'generated/{name}.webp', open(os.path.join(seasons.HERE, f'{name}.webp'), 'rb').read())
    here = tmp_path / 'here'
    write(here / 'gone.webp', b'x')
    monkeypatch.setattr(seasons, 'HERE', str(here))
    return atlas


RULES = {'months': [['A', 10], ['B', 10], ['C', 10]], 'turns': [{'from': ['A', 3], 'until': ['A', 4], 'to': 'spring'}, {'from': ['B', 1], 'until': ['B', 5], 'to': 'summer'}]}


def test_which_season_a_day_has():
    assert seasons.look(RULES, 0) == ('summer', 'summer', 1), 'before the first turn it is still the last season of the year before'
    assert seasons.look(RULES, 2) == ('summer', 'spring', 0) and seasons.look(RULES, 3) == ('summer', 'spring', .5)
    assert seasons.look(RULES, 4) == ('spring', 'spring', 1) and seasons.look(RULES, 12) == ('spring', 'summer', .4)
    assert seasons.look(RULES, 30 + 12) == seasons.look(RULES, 12)


def test_the_seasons_are_copied_and_published(year, tmp_path, call):
    said = call(seasons, '--atlas', year.parent)
    assert 'gone.webp' in said and '10 files, whole' in said
    seasons.publish(str(tmp_path / 'site'))
    index = json.loads((tmp_path / 'site/data/seasons/index.json').read_text())
    assert index['size'] == [2400, 1200] and set(index['pictures']) == set(seasons.PICTURES) and 'Mitsukiven and Feiourm' in index['credit']
    write(tmp_path / 'here/stray.webp', b'x')
    with pytest.raises(SystemExit, match='files no season uses: stray.webp'):
        call(seasons, '--check')


def test_a_painted_season_wins(year, tmp_path, call):
    write(year / 'by-hand/spring.webp', (year / 'generated/fall.webp').read_bytes())
    call(seasons, '--atlas', year.parent)
    assert (tmp_path / 'here/spring.webp').read_bytes() == (year / 'generated/fall.webp').read_bytes()


def test_odd_seasons_are_refused(year, call):
    def refused(says):
        with pytest.raises(SystemExit, match=says):
            call(seasons, '--atlas', year.parent)
    whole = (year / 'generated/snow.webp').read_bytes()
    write(year / 'generated/snow.webp', whole + b'more')
    refused('snow.webp: it is cut off, or has something after its end')
    write(year / 'generated/snow.webp', png(40, 20))
    refused('snow.webp: it is not a WebP picture')
    write(year / 'generated/snow.webp', whole)
    rules = json.loads((year / 'seasons.json').read_text('utf-8'))
    write(year / 'seasons.json', {**rules, 'format': 99})
    refused('format 99')
    write(year / 'seasons.json', {**rules, 'turns': rules['turns'][1:]})
    refused('does not turn once to every season')
    write(year / 'seasons.json', {**rules, 'months': [[n, d + (i == 0)] for i, (n, d) in enumerate(rules['months'])]})
    refused('the examples say')
    write(year / 'seasons.json', rules)
    write(year / 'greens.json', {'of': {}})
    refused('greens.json does not have every season')
    (year / 'greens.json').unlink()
    refused('greens.json')


def test_the_map_opens_on_a_day_of_summer():
    rules = json.load(open(os.path.join(seasons.HERE, 'seasons.json'), encoding='utf-8'))
    summer = next(d for d in range(365) if seasons.look(rules, d) == ('summer', 'summer', 1))
    assert sum(days for _, days in seasons.months(summer)) == 365
    with pytest.raises(ValueError, match='a day of summer'):
        seasons.months(next(d for d in range(365) if seasons.look(rules, d)[0] == 'winter'))


# ------------------------------------------------------------------ the map's data

@pytest.fixture
def data(tmp_path, monkeypatch):
    for folder in ('atlas/world', 'here'):
        for name in atlas_data.LORE:
            write(tmp_path / folder / name, open(os.path.join(CONTENT, name), 'rb').read())
    monkeypatch.setattr(atlas_data, 'CONTENT', str(tmp_path / 'here'))
    monkeypatch.setattr(atlas_data.lore_numbers, 'warn', lambda *a: None)
    return tmp_path / 'atlas'


def test_what_changed_in_the_maps_data_is_said(data, tmp_path, call):
    assert call(atlas_data, '--atlas', data) == 'Nothing new.\n'
    change(data / 'world/travel.json', _about=['new words'])
    creatures = json.loads((data / 'world/creatures.json').read_text('utf-8'))
    change(data / 'world/creatures.json', brand_new=1)
    said = call(atlas_data, '--atlas', data)
    assert 'travel.json: only its notes or its layout' in said and 'creatures.json: brand_new\n    in words: each creature' in said
    assert json.loads((tmp_path / 'here/creatures.json').read_text('utf-8'))['brand_new'] == 1 and 'brand_new' not in creatures
    assert 'fit together' in call(atlas_data, '--check')
    (tmp_path / 'site/data').mkdir(parents=True)
    atlas_data.publish(str(tmp_path / 'site'))
    assert sorted(os.listdir(tmp_path / 'site/data')) == ['calendar.json', 'creatures.json']


def test_map_data_that_does_not_fit_is_refused(data, call):
    def refused(says):
        with pytest.raises(SystemExit, match=says):
            call(atlas_data, '--atlas', data)
    change(data / 'world/calendar.json', format=99)
    refused('calendar.json has format 99')
    change(data / 'world/calendar.json', format=1)
    change(data / 'world/world-map.json', water='other.json')
    refused('has its waters in other.json')
    write(data / 'world/world-map.json', {'water': 'water-regions.json'})
    refused('a field that this repository reads is missing')
    write(data / 'world/world-map.json', b'{"cut')
    refused('world-map.json is not whole')


# ------------------------------------------------------------------ the shared map

@pytest.fixture
def site(tmp_path, monkeypatch):
    """A built copy of the Atlas's website with the smallest map there can be."""
    built, files = tmp_path / 'built', {g: [] for g in shared_map.GROUPS}
    files['map'] = ['map/vraki-map.js', 'map/part.js', 'map/words.json', 'data/map.json', 'map/example.html']
    files['travel'] = ['map/vraki-travel.js', 'data/map-travel.json', 'data/paths.json']
    write(built / 'map/index.json', {'format': shared_map.FORMAT, 'files': files})
    write(built / 'map/vraki-map.js', b'import "./part.js"; // {"commit": "' + b'a' * 40 + b'"}')
    for name in ('map/part.js', 'map/vraki-travel.js'):
        write(built / name, b'1')
    for name in ('map/words.json', 'data/map.json', 'data/map-travel.json'):
        write(built / name, {'words': {}})
    here = tmp_path / 'here'
    write(here / 'map/old.js', b'1')
    write(here / 'README.md', b'kept')
    monkeypatch.setattr(shared_map, 'FOLDER', str(here))
    monkeypatch.setattr(shared_map.here, '__defaults__', (str(here),))
    return built


def test_the_shared_map_is_copied(site, tmp_path, call):
    said = call(shared_map, '--site', f'{site}/')
    assert 'new: map/vraki-map.js' in said and 'gone: map/old.js' in said and 'example' not in said and 'paths.json' not in said
    assert shared_map.words() == {'words': {}} and 'is whole: 6 files' in call(shared_map, '--check')
    write(site / 'map/vraki-map.js', (site / 'map/vraki-map.js').read_bytes().replace(b'a' * 40, b'b' * 40))
    assert call(shared_map, '--site', site) == 'Nothing new.\n', 'only the commit it was made from is new'
    write(site / 'map/part.js', b'2')
    assert call(shared_map, '--site', site) == 'What changed:\nchanged: map/part.js\n'
    shared_map.publish(str(tmp_path / 'out'))
    out = tmp_path / 'out/data/shared-map'
    assert (out / 'data/seasons/fall.webp').exists() and (out / 'data/paths.json').exists() and not (out / 'README.md').exists()


def test_a_shared_map_that_does_not_fit_is_refused(site, tmp_path, call):
    def refused(says, *args):
        with pytest.raises(SystemExit, match=says):
            call(shared_map, *(args or ('--site', site)))
    write(site / 'map/vraki-map.js', b'import("./gone.js")')
    refused('map/vraki-map.js loads map/gone.js, which is not here')
    write(site / 'map/vraki-map.js', b' ' * (shared_map.MOST + 1))
    refused('is over 5,000,000 bytes')
    write(site / 'map/vraki-map.js', b'1')
    write(site / 'data/map.json', b'{')
    refused('data/map.json is not whole')
    index = json.loads((site / 'map/index.json').read_text())
    index['files']['map'].append('../../etc/passwd')
    write(site / 'map/index.json', index)
    refused('a file with an odd name')
    write(site / 'map/index.json', {'format': 99})
    refused('has format 99')
    refused('map/vraki-travel.js is missing', '--check')


@pytest.mark.parametrize('tool', [city_views, fact_sheets, seasons, atlas_data, shared_map])
def test_a_tool_with_nothing_to_do_says_what_it_needs(tool, call):
    with pytest.raises(SystemExit) as stop:
        call(tool)
    assert stop.value.code == 2


@pytest.mark.parametrize('tool', [city_views, fact_sheets, seasons, atlas_data, shared_map])
def test_what_is_in_content_is_whole(tool, call):
    assert 'whole' in call(tool, '--check') or tool is atlas_data
