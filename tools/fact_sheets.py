#!/usr/bin/env python3
"""The fact sheets: what is true about a place that changes, copied from Vraki Atlas, checked, and published for the games.

  python tools/fact_sheets.py --atlas ../vraki-atlas    copy them from a local clone of Deovandski/vraki-atlas
  python tools/fact_sheets.py --check                   is everything here whole? (the build and every pull request run it)

They are made in Vraki Atlas, in its facts/ folder: one sheet for each place (Bahyum Castle first), its shape, and examples
that test a game's own check. content/facts/ is a copy, so nobody edits it here. .github/workflows/city-views.yml runs the
first command several times a day, beside the city views, and keeps one pull request open.

Only JSON files are copied. Nothing from the other repository is ever run: whether an example keeps or breaks a limit is
checked there.
"""
import argparse
import json
import os
import shutil
import sys

from city_views import NAME, on_disk, read

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, 'content', 'facts')
FORMAT = 1                      # the shape of <place>.json; facts/README.md in Vraki Atlas explains it
SCHEMAS = ('facts.schema.json', 'made.schema.json')


def places(folder):
    return sorted(f[:-5] for f in os.listdir(folder) if f.endswith('.json') and f not in SCHEMAS)


def plain(value, where):
    """Games in any engine read these, so a field is a text or a whole number: never null, true or 1.5."""
    if isinstance(value, dict):
        for k, v in value.items():
            plain(v, f'{where}.{k}')
    elif isinstance(value, list):
        for n, v in enumerate(value):
            plain(v, f'{where}[{n}]')
    elif isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError(f'{where} is {json.dumps(value)}, not a text or a whole number')


def gather(folder):
    """{path: bytes} of the fact sheets, their schemas and their examples. Raises ValueError when something is missing or odd."""
    out, wrong = {}, []

    def take(path):
        out[path] = read(folder, path)
        return json.loads(out[path])

    required = [take(s) for s in SCHEMAS][0]['required']
    for place in places(folder):
        try:
            f = take(f'{place}.json')
            if not NAME.fullmatch(place) or f['place'] != place:
                raise ValueError('its place is not its file name')
            if f['format'] != FORMAT:
                raise ValueError(f'format {f["format"]}: this repository and the games read format {FORMAT}. Change them first')
            missing = [k for k in required if k not in f]
            if missing:
                raise ValueError(f'it has no {", ".join(missing)}')
            plain(f, place)
            for name in ['good'] + [f'broken-{limit["id"]}' for limit in f['limits']]:
                if not NAME.fullmatch(name):
                    raise ValueError(f'{name} is not a file name')
                if take(f'examples/{place}/{name}.json')['place'] != place:
                    raise ValueError(f'its example {name} is of another place')
        except (ValueError, KeyError, TypeError, OSError) as e:
            wrong.append(f'{place}: {e if isinstance(e, ValueError) else repr(e)}')
    if wrong:
        raise ValueError('\n  '.join(['The fact sheets are not whole:'] + wrong))
    return out


def strangers():
    """Points and zones a sheet names that the official map doesn't have. Only a warning, as with the city views: one of
    the two repositories always changes first."""
    def load(name):
        with open(os.path.join(ROOT, 'content', name), encoding='utf-8') as f:
            return json.load(f)
    wm = load('world-map.json')
    known = {f'{kind}/{row["id"]}' for kind in ('places', 'unnamed', 'circles') for row in wm[kind]}
    zones = {z['id'] for z in load('zones.json')['zones']}
    out = []
    for place in places(HERE):
        f = json.loads(read(HERE, f'{place}.json'))
        out += [f'{place}: {r["at"]}' for r in f['fixed'] if r['at'] and r['at'] not in known]
        out += [f'{place}: zones/{r["zone"]}' for r in f['effects'] if r['zone'] not in zones]
    return out


def check():
    """The folder's own files, checked the same way. Returns how many places and examples there are."""
    files = gather(HERE)
    extra = sorted(set(on_disk(HERE)) - set(files))
    if extra:
        raise ValueError(f'content/facts/ has files no fact sheet uses: {", ".join(extra)}')
    return len(places(HERE)), len([p for p in files if p.startswith('examples/')])


def copy(atlas):
    new, old = gather(os.path.join(atlas, 'facts')), on_disk(HERE)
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
    """/data/facts/ on the website: the same files and a list of the places, beside castle-mood.json."""
    n, examples = check()
    to = os.path.join(out, 'data', 'facts')
    shutil.rmtree(to, ignore_errors=True)
    shutil.copytree(HERE, to, ignore=shutil.ignore_patterns('README.md'))
    with open(os.path.join(to, 'index.json'), 'w', encoding='utf-8') as f:   # what there is, for a project that reads the website
        json.dump({'format': FORMAT, 'places': places(HERE)}, f)
    print(f'fact sheets: {n} places, {examples} examples')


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
        n, examples = check()
        print(f'content/facts/: {n} places, {examples} examples, whole')
        for s in strangers():
            print(f'::warning::A fact sheet names a point or a zone the official map does not have. {s}')
    except (ValueError, OSError) as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()
