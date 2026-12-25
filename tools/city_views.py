#!/usr/bin/env python3
"""The city, kingdom and village views (issue #547): copied from Vraki Atlas, checked, and published for the games.

  python tools/city_views.py --atlas ../vraki-atlas     copy them from a local clone of Deovandski/vraki-atlas
  python tools/city_views.py --check                    is everything here whole? (the build and every pull request run it)

They are made in Vraki Atlas: its drafts/layouts/ hold where everything stands, and its views/ hold a picture of each named
place in every background type ("pixel" first) with the data a game needs, and second views of some places in views/sides/
(the inside of Gandew's mountain, a lighthouse from close by). Views are joined by doors: a game goes from a town into its
castle and back. content/city-views/ is a copy, so nobody edits it here. .github/workflows/city-views.yml runs the first
command several times a day and keeps one pull request open.

What stops the copy is what is broken: a wrong format, a missing picture, a spot outside its picture, a door to a view that
isn't there or that has no way back. A key, a kind or a `side` this script doesn't know is passed on as it is: the games
decide which views they show, and skip the ones they don't know.

Only files are copied, and only the kinds named below. Nothing from the other repository is ever run.
"""
import argparse
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, 'content', 'city-views')
FORMAT = 1                      # the shape of <id>.json; views/README.md in Vraki Atlas explains it
NAME = re.compile(r'[a-z0-9]+(-[a-z0-9]+)*')
MAX_PICTURE = 8 * 1024 * 1024
KEEP = {'README.md'}            # written here, not copied


def picture_size(data):
    """(width, height) of a PNG or a WebP, or None when it is neither."""
    if data[:8] == b'\x89PNG\r\n\x1a\n' and data[12:16] == b'IHDR':
        return int.from_bytes(data[16:20], 'big'), int.from_bytes(data[20:24], 'big')
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        kind = data[12:16]
        if kind == b'VP8X':
            return int.from_bytes(data[24:27], 'little') + 1, int.from_bytes(data[27:30], 'little') + 1
        if kind == b'VP8L':
            n = int.from_bytes(data[21:25], 'little')
            return (n & 0x3FFF) + 1, (n >> 14 & 0x3FFF) + 1
        if kind == b'VP8 ':
            return int.from_bytes(data[26:28], 'little') & 0x3FFF, int.from_bytes(data[28:30], 'little') & 0x3FFF
    return None


def read(folder, path):
    """A file's bytes. A link is refused: it could point anywhere on this computer."""
    full = os.path.join(folder, path)
    if os.path.islink(full) or os.path.islink(os.path.dirname(full)):
        raise ValueError(f'{path} is a link')
    with open(full, 'rb') as f:
        return f.read()


def names(folder):
    """The ids of the views in a folder. A folder that isn't there has none: there were no second views at first."""
    return sorted(f[:-5] for f in os.listdir(folder) if f.endswith('.json') and f != 'types.json') if os.path.isdir(folder) else []


def positions(v):
    """(what it is, [x, y]) of everything a view places on its picture."""
    for p in v['points'] + v['exits'] + v.get('doors', []):
        yield p['id'], p['at']
    for f in v.get('floors', []):
        yield from ((f['id'], (x, f['y'])) for x in f['x'])
    for r in v.get('rooms', []):
        yield from ((r['id'], at) for at in r['area'])
    for w in v.get('ways', []):
        yield from ((w['id'], at) for at in w['points'])


def lost(whole):
    """What is wrong with the ways between the views, {id: view}: a door that leads nowhere, or has no way back."""
    wrong = []
    for i, v in whole.items():
        doors = v.get('doors', [])
        for d in doors:
            to, arrive = d.get('to'), d.get('arrive')
            if sum(e['id'] == d['id'] for e in doors) > 1:
                wrong.append(f'{i}: two doors called {d["id"]}')
            if 'point' in d and not any(p['id'] == d['point'] for p in v['points']):
                wrong.append(f'{i}: the door {d["id"]} is at {d["point"]}, which is not one of its points')
            if to == 'back':    # out of a building many towns share, to wherever one came from
                continue
            other = next((e for e in whole[to].get('doors', []) if e['id'] == arrive), None) if to in whole else None
            if to not in whole:
                wrong.append(f'{i}: the door {d["id"]} leads to {to}, which is not a view')
            elif not other:
                wrong.append(f'{i}: the door {d["id"]} comes out at {arrive}, which is not a door of {to}')
            elif other.get('to') not in (i, 'back'):
                wrong.append(f'{i}: the door {d["id"]} leads to {to}, and there is no way back: {arrive} leads to {other.get("to")}')
        wrong += [f'{i}: its {key} is {v[key]}, which is not a view' for key in ('enter', 'parent') if key in v and v[key] not in whole]
    return wrong


def gather(views, layouts):
    """{path: bytes} of every view and layout in the two folders. Raises ValueError on anything that isn't one."""
    out, wrong = {}, []

    def take(folder, path, to=None):
        data = read(folder, path)
        out[to or path] = data
        return data

    types = json.loads(take(views, 'types.json'))
    known = [t['id'] for t in types['types']]
    if types['default'] not in known or not all(NAME.fullmatch(t) for t in known):
        raise ValueError('types.json: the default type is not in the list, or an id has more than small letters, numbers and dashes')
    with open(os.path.join(ROOT, 'content', 'zones.json'), encoding='utf-8') as f:
        zones = {z['id'] for z in json.load(f)['zones']}

    def view(i, sub=''):
        """One view: its data and its pictures. A second view (sub is 'sides/') also says where it is: its place, its zone, or shared."""
        v = json.loads(take(views, f'{sub}{i}.json'))
        if not NAME.fullmatch(i) or v['id'] != i:
            raise ValueError('its id is not its file name')
        if v['format'] != FORMAT:
            raise ValueError(f'format {v["format"]}: this repository and the games read format {FORMAT}. Change them first')
        if sub and not NAME.fullmatch(v['side']):
            raise ValueError(f'its side, {v["side"]}, has more than small letters, numbers and dashes')
        if sub and [k in v for k in ('of', 'zone', 'shared')].count(True) != 1:
            raise ValueError('a second view says one thing about where it is: of (a place), zone (a zone of the world map) or shared (many towns have it)')
        if 'of' in v and not NAME.fullmatch(v['of']):
            raise ValueError(f'a second view of {v["of"]}, which is not the id of a place')
        if 'zone' in v and v['zone'] not in zones:
            raise ValueError(f'a second view in {v["zone"]}, which is not the id of a zone in content/zones.json')
        if 'shared' in v and v['shared'] is not True:
            raise ValueError('its shared is not true')
        if types['default'] not in v['pictures']:
            raise ValueError(f'no {types["default"]} picture')
        w, h = v['size']
        for kind, pic in v['pictures'].items():
            if kind not in known or pic['file'] not in (f'{sub}{kind}/{i}.png', f'{sub}{kind}/{i}.webp'):
                raise ValueError(f'a picture this repository does not know: {pic["file"]}')
            data = take(views, pic['file'])
            size = picture_size(data)
            if size != tuple(pic['size']) or size[0] * h != size[1] * w or len(data) > MAX_PICTURE:
                raise ValueError(f'{pic["file"]} is {size}, not a picture in the shape of {w} x {h}')
        for name, (x, y) in positions(v):
            if not (0 <= x <= w and 0 <= y <= h):
                raise ValueError(f'{name} is outside the picture')
        for row in v['walk']:
            if sum(int(n or 1) for n, _ in re.findall(r'(\d*)([a-z])', row)) * 4 != w:
                raise ValueError('a row of walk is not as wide as the picture')
        if len(v['walk']) * 4 != h:
            raise ValueError('walk is not as high as the picture')
        return v

    ids, sides, whole = names(views), names(os.path.join(views, 'sides')), {}
    wrong += [f'sides/{i}: there is a main view called {i} too' for i in sides if i in ids]
    for sub, i in [('', i) for i in ids] + [('sides/', i) for i in sides]:
        try:
            whole[i] = view(i, sub)
        except (ValueError, KeyError, TypeError, OSError) as e:
            wrong.append(f'{sub}{i}: {e if isinstance(e, ValueError) else repr(e)}')
    for f in sorted(os.listdir(layouts)):
        if f.endswith('.json'):
            try:
                if not NAME.fullmatch(f[:-5]):
                    raise ValueError('its name has more than small letters, numbers and dashes')
                json.loads(take(layouts, f, f'layouts/{f}'))
            except (ValueError, OSError) as e:
                wrong.append(f'layouts/{f}: {e}')
    wrong += [f'{i}: a view with no layout' for i in ids if f'layouts/{i}.json' not in out]
    wrong += [f'sides/{i}: a second view of {whole[i]["of"]}, which has no layout' for i in sides
              if 'of' in whole.get(i, {}) and f'layouts/{whole[i]["of"]}.json' not in out]
    if not wrong:           # a view that didn't load would make every door to it look broken
        wrong += lost(whole)
    if wrong:
        raise ValueError('\n  '.join(['The city views are not whole:'] + wrong))
    return out


def strangers():
    """Layouts here of a place the world map doesn't have. Only a warning: a place added or removed changes both
    repositories, and one of the two pull requests is always merged first."""
    with open(os.path.join(ROOT, 'content', 'world-map.json'), encoding='utf-8') as f:
        wm = json.load(f)
    ids = {p['id'] for p in wm['places'] + wm['unnamed']}
    return [f[:-5] for f in sorted(os.listdir(os.path.join(HERE, 'layouts'))) if f[:-5] not in ids]


def on_disk(folder):
    out = {}
    for base, _, names in os.walk(folder):
        for n in names:
            p = os.path.relpath(os.path.join(base, n), folder).replace(os.sep, '/')
            if p not in KEEP:
                out[p] = read(folder, p)
    return out


def check():
    """The folder's own files, checked the same way. Returns how many places, second views and pictures there are."""
    files = gather(HERE, os.path.join(HERE, 'layouts'))
    extra = sorted(set(on_disk(HERE)) - set(files))
    if extra:
        raise ValueError(f'content/city-views/ has files no view uses: {", ".join(extra)}')
    return len(names(HERE)), len(names(os.path.join(HERE, 'sides'))), len([p for p in files if p.endswith(('.png', '.webp'))])


def copy(atlas):
    new = gather(os.path.join(atlas, 'views'), os.path.join(atlas, 'drafts', 'layouts'))
    old = on_disk(HERE) if os.path.isdir(HERE) else {}
    changed = sorted(p for p in set(new) | set(old) if new.get(p) != old.get(p))
    for p in changed:
        full = os.path.join(HERE, p)
        if p not in new:
            os.remove(full)
            continue
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, 'wb') as f:
            f.write(new[p])
    return changed


def publish(out):
    """/data/city-views/ on the website: the same files and a list of them, for the games and any other project."""
    places, sides, pictures = check()
    to = os.path.join(out, 'data', 'city-views')
    shutil.rmtree(to, ignore_errors=True)
    shutil.copytree(HERE, to, ignore=shutil.ignore_patterns(*KEEP))
    index = {'format': FORMAT, 'views': names(HERE), 'sides': names(os.path.join(HERE, 'sides')), 'layouts': names(os.path.join(HERE, 'layouts'))}
    with open(os.path.join(to, 'index.json'), 'w', encoding='utf-8') as f:   # what there is, for a project that reads the website
        json.dump(index, f)
    print(f'city views: {places} places, {sides} second views, {pictures} pictures')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--atlas', help='a local clone of Deovandski/vraki-atlas to copy from')
    ap.add_argument('--check', action='store_true', help='only check what is here')
    a = ap.parse_args()
    if not a.atlas and not a.check:
        ap.error('say --atlas <clone> or --check')
    try:
        if a.atlas:
            changed = copy(a.atlas)
            places = sorted({os.path.basename(p).rsplit('.', 1)[0] for p in changed} - {'types'})
            print(f'{len(changed)} files changed' + (f': {", ".join(places)}' if places else ''))
        places, sides, pictures = check()
        print(f'content/city-views/: {places} places, {sides} second views, {pictures} pictures, whole')
        for i in strangers():
            print(f'::warning::{i} has a layout in content/city-views/ and is not in content/world-map.json')
    except ValueError as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()
