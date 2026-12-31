#!/usr/bin/env python3
"""The world map that every website of the project shares, copied from Vraki Atlas and checked.

  python tools/shared_map.py --site                    copy the newest from Vraki Atlas's website
  python tools/shared_map.py --site ../vraki-atlas/_site    the same from a build of it on this computer
  python tools/shared_map.py --check                   is it whole? (every pull request runs it)

Deovandski, 2026-12-26, choosing between three plans: "Shared map first, Astro afterwards". So the map, its layers and the
trip planner are Vraki Atlas's (src/shared-map/ there), made into files at each of its builds. content/shared-map/ is a copy
of those files, which nobody edits here: a new need of this website is an option there.
.github/workflows/city-views.yml runs the first command once a day and keeps one pull request open.

It comes from the Atlas's website and not from its repository, because it is made by its build. What this website doesn't
show stays out (GROUPS). tools/map_page.py puts it on /lore/map/.
"""
import argparse
import json
import os
import re
import shutil
import sys
import urllib.request

import seasons

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, 'content', 'shared-map')
SITE = 'https://atlas.husbandoutworld.com'
FORMAT = 1                          # what site/js/world-map.js here can use; tell the Atlas project before it changes
GROUPS = ('map', 'danger', 'travel', 'regions', 'banners', 'towns', 'clock')   # of the groups of map/index.json: no weather or animals. The clock is what the seasons go by
SEASONS = ('fall.webp', 'greens.json', 'snow.webp', 'spring.webp', 'turn.webp', 'winter.webp')   # its group "seasons", from content/seasons/
LEFT_OUT = {'map/example.html', 'data/paths.json'}   # the paths are content/paths.json already
MOST = 5_000_000                    # bytes for one file: more means that something is wrong
SAFE = re.compile(r'(map|data)/[A-Za-z0-9_/-]+\.(js|json|webp)')
COMMIT = re.compile(rb'"commit":\s*"[0-9a-f]{40}"')


def fetch(source, path):
    if re.match(r'https?://', source):
        with urllib.request.urlopen(f'{source}/{path}', timeout=60) as answer:
            data = answer.read(MOST + 1)
    else:
        with open(os.path.join(source, path), 'rb') as f:
            data = f.read(MOST + 1)
    if len(data) > MOST:
        raise ValueError(f'{path} is over {MOST:,} bytes')
    return data


def wanted(index):
    """The files of the groups this website shows. Raises ValueError when the list isn't what this tool knows."""
    if index.get('format') != FORMAT:
        raise ValueError(f'the shared map has format {index.get("format")}, and this website reads {FORMAT}')
    files = [f for group in GROUPS for f in index['files'][group] if f not in LEFT_OUT]
    odd = [f for f in files if not SAFE.fullmatch(f)]
    if odd:
        raise ValueError(f'a file with an odd name: {", ".join(odd)}')
    return files


def wrong_in(files):
    """What doesn't fit, as sentences. files: {path: bytes}."""
    out = []
    for path, raw in files.items():
        if not path.endswith('.js'):
            continue
        folder = path.rsplit('/', 1)[0]
        for name in re.findall(r'''["'`](\.{1,2}/[\w./-]+\.js)["'`]''', raw.decode('utf-8')):   # the parts it loads
            part = os.path.normpath(os.path.join(folder, name))
            if part not in files:
                out.append(f'{path} loads {part}, which is not here')
    for path in ('map/vraki-map.js', 'map/vraki-travel.js', 'map/words.json', 'data/map.json', 'data/map-travel.json'):
        if path not in files:
            out.append(f'{path} is missing')
    for path in files:
        if path.endswith('.json'):
            try:
                json.loads(files[path])
            except ValueError as e:
                out.append(f'{path} is not whole: {e}')
    return out


def here(folder=FOLDER):
    out = {}
    for base, _, names in os.walk(folder):
        for name in names:
            path = os.path.relpath(os.path.join(base, name), folder).replace(os.sep, '/')
            if path != 'README.md':
                with open(os.path.join(base, name), 'rb') as f:
                    out[path] = f.read()
    return out


def copy(source):
    """Copies what changed, and returns the names. A file where only the commit it was made from is new stays as it was."""
    new = {path: fetch(source, path) for path in wanted(json.loads(fetch(source, 'map/index.json')))}
    wrong = wrong_in(new)
    if wrong:
        raise ValueError('\n  '.join(['The shared map does not fit together:', *wrong]))
    old, said = here(), []
    for path, raw in new.items():
        if path in old and COMMIT.sub(b'', old[path]) == COMMIT.sub(b'', raw):
            continue
        said.append(('changed: ' if path in old else 'new: ') + path)
        os.makedirs(os.path.dirname(os.path.join(FOLDER, path)), exist_ok=True)
        with open(os.path.join(FOLDER, path), 'wb') as f:
            f.write(raw)
    for path in sorted(set(old) - set(new)):
        os.remove(os.path.join(FOLDER, path))
        said.append(f'gone: {path}')
    return said


def publish(out):
    """Into the website, at /data/shared-map/: map/ and data/ beside each other, as the script expects them. The pictures of
    the seasons and the list of paths are the Atlas's too, and content/ has them already (tools/seasons.py and
    tools/atlas_data.py), so they come from there."""
    to = os.path.join(out, 'data', 'shared-map')
    shutil.copytree(FOLDER, to, dirs_exist_ok=True, ignore=shutil.ignore_patterns('README.md'))
    os.makedirs(os.path.join(to, 'data', 'seasons'), exist_ok=True)
    for name in SEASONS:
        shutil.copyfile(os.path.join(seasons.HERE, name), os.path.join(to, 'data', 'seasons', name))
    shutil.copyfile(os.path.join(ROOT, 'content', 'paths.json'), os.path.join(to, 'data', 'paths.json'))


def words():
    """{'words': …, 'names': …}: every word and name of the map and the planner, in English, by key."""
    with open(os.path.join(FOLDER, 'map', 'words.json'), encoding='utf-8') as f:
        return json.load(f)


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--site', nargs='?', const=SITE, help=f'copy from here: {SITE}, or a built copy of that website')
    p.add_argument('--check', action='store_true', help='only look at what is here')
    args = p.parse_args()
    if not args.site and not args.check:
        p.error('say --site or --check')
    try:
        if args.site:
            said = copy(args.site.rstrip('/'))
            print('\n'.join(['What changed:', *said]) if said else 'Nothing new.')
        else:
            files = here()
            wrong = wrong_in(files)
            if wrong:
                raise ValueError('\n  '.join(['The shared map does not fit together:', *wrong]))
            print(f'The shared map is whole: {len(files)} files, {sum(map(len, files.values())):,} bytes.')
    except (ValueError, KeyError, OSError) as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()
