#!/usr/bin/env python3
"""The seasons of the world map: spring, fall, winter and a snowy day, copied from Vraki Atlas, checked, and published.

  python tools/seasons.py --atlas ../vraki-atlas    copy them from a local clone of Deovandski/vraki-atlas
  python tools/seasons.py --check                   is everything here whole? (the build and every pull request run it)

Mitsukiven and Feiourm drew the original world map. On top of it, AI was used to change the map's own layers for the
seasons, and above all to turn one season into the next. They are made in Vraki Atlas, in its seasons/ folder (its README
explains every step), and Deovandski approved them on 2026-12-26. content/seasons/ is a copy, so nobody edits it here.
.github/workflows/city-views.yml runs the first command once a day, beside the city views, and keeps one pull request open.

Summer is the official map itself, World Map (No Names).png, so it has no picture of its own here. Nothing from the other
repository is ever run: the two Godot files are only passed on.

On a page it is the SeasonMap component (src/components/SeasonMap.astro, site/js/season-map.js, site/css/season-map.css): the
map with a year to move through. months() gives it the year.
"""
import argparse
import json
import os
import shutil
import sys

from city_views import on_disk, picture_size, read    # nothing to install: the daily workflow runs this with plain Python

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, 'content', 'seasons')
FORMAT = 1                      # the shape of seasons.json and of the pictures; seasons/README.md in Vraki Atlas explains it
SIZE = (2400, 1200)
SEASONS = ('spring', 'fall', 'winter')
PICTURES = (*SEASONS, 'snow', 'turn')
FILES = ('seasons.json', 'greens.json', 'examples.json', 'seasons.gd', 'season_map.gdshader')
CREDIT = ('The original world map was drawn by Mitsukiven and Feiourm. On top of it, AI was used to change its layers for '
          'the seasons and for the transition between them.')


def look(rules, day):
    """What the map shows on a day: (the season it is, the one that comes, how much of the turn is done). The same steps as
    look() in site/js/season-map.js, and as Vraki Atlas's own."""
    starts, n = {}, 0
    for name, days in rules['months']:
        starts[name], n = n, n + days
    turns = [(t['to'], starts[t['from'][0]] + t['from'][1] - 1, starts[t['until'][0]] + t['until'][1]) for t in rules['turns']]
    now = day % n
    i = max((k for k, t in enumerate(turns) if t[1] <= now), default=-1)
    to, first, end = turns[i]    # before the first turn of the year it is still the last season of the old one
    return (to, to, 1) if i < 0 or now >= end else (turns[i - 1][0], to, (now - first) / (end - first))


def gather(folder, pictures):
    """{name: bytes} of the seasons. `pictures` says where a picture is. Raises ValueError when something is missing or odd."""
    out, wrong = {}, []
    for name in FILES:
        try:
            out[name] = read(folder, name)
        except OSError as e:
            wrong.append(f'{name}: {e!r}')
    for name in PICTURES:
        try:
            raw = out[f'{name}.webp'] = pictures(name)
            if raw[:4] != b'RIFF' or raw[8:12] != b'WEBP' or picture_size(raw) != SIZE:
                raise ValueError(f'it is not a WebP picture of {SIZE}, but of {picture_size(raw)}')
            if int.from_bytes(raw[4:8], 'little') + 8 != len(raw):
                raise ValueError('it is cut off, or has something after its end')
            if name == 'turn' and raw[12:16] != b'VP8L':
                raise ValueError('its numbers are only right in a lossless picture')
        except (ValueError, OSError) as e:
            wrong.append(f'{name}.webp: {e}')
    try:
        rules = json.loads(out['seasons.json'])
        if rules['format'] != FORMAT:
            raise ValueError(f'format {rules["format"]}: this repository and the games read format {FORMAT}. Change them first')
        if sorted(t['to'] for t in rules['turns']) != sorted((*SEASONS, 'summer')):
            raise ValueError('it does not turn once to every season')
        for day, a, b, part in json.loads(out['examples.json'])['look']:
            got = look(rules, day)
            if got[:2] != (a, b) or abs(got[2] - part) > 1e-3:
                raise ValueError(f'on day {day} the examples say {a}, {b}, {part}, and the steps here {got}')
        if set(json.loads(out['greens.json'])['of']) != {*SEASONS, 'summer', 'snow'}:
            raise ValueError('greens.json does not have every season')
    except (ValueError, KeyError, TypeError) as e:
        wrong.append(f'seasons.json: {e if isinstance(e, ValueError) else repr(e)}')
    if wrong:
        raise ValueError('\n  '.join(['The seasons are not whole:'] + wrong))
    return out


def check():
    """The folder's own files, checked the same way."""
    files = gather(HERE, lambda name: read(HERE, f'{name}.webp'))
    extra = sorted(set(on_disk(HERE)) - set(files))
    if extra:
        raise ValueError(f'content/seasons/ has files no season uses: {", ".join(extra)}')
    return len(files)


def copy(atlas):
    folder = os.path.join(atlas, 'seasons')

    def picture(name):    # one painted by hand comes before the generated one
        by_hand = os.path.join('by-hand', f'{name}.webp')
        return read(folder, by_hand if os.path.exists(os.path.join(folder, by_hand)) else os.path.join('generated', f'{name}.webp'))
    new, old = gather(folder, picture), on_disk(HERE)
    changed = sorted(p for p in set(new) | set(old) if new.get(p) != old.get(p))
    os.makedirs(HERE, exist_ok=True)
    for p in changed:
        if p not in new:
            os.remove(os.path.join(HERE, p))
            continue
        with open(os.path.join(HERE, p), 'wb') as f:
            f.write(new[p])
    return changed


def publish(out):
    """/data/seasons/ on the website: the same files and a list of them, beside world-map.json."""
    n = check()
    to = os.path.join(out, 'data', 'seasons')
    shutil.rmtree(to, ignore_errors=True)
    shutil.copytree(HERE, to, ignore=shutil.ignore_patterns('README.md'))
    with open(os.path.join(to, 'index.json'), 'w', encoding='utf-8') as f:   # what there is, for a project that reads the website
        json.dump({'format': FORMAT, 'size': SIZE, 'pictures': {p: f'{p}.webp' for p in PICTURES}, 'rules': 'seasons.json',
                   'greens': 'greens.json', 'examples': 'examples.json', 'godot': ['seasons.gd', 'season_map.gdshader'],
                   'web': '/js/season-map.js', 'credit': CREDIT}, f, indent=1)
    print(f'seasons: {n} files')


def months(start):
    """The Vraki year for the SeasonMap component: [name, days] of every month. `start` is the day the map opens on, which has to
    be a day of summer, because that is the picture that is there before the script runs."""
    rules = json.loads(read(HERE, 'seasons.json'))
    if look(rules, start) != ('summer', 'summer', 1):
        raise ValueError('the season map has to start on a day of summer')
    return rules['months']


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
            print(f'{len(changed)} files changed' + (f': {", ".join(changed)}' if changed else ''))
        print(f'content/seasons/: {check()} files, whole')
    except (ValueError, OSError) as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()
