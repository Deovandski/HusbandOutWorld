#!/usr/bin/env python3
"""The official map and the travel rules, copied from Vraki Atlas and checked.

  python tools/atlas_data.py --atlas ../vraki-atlas    copy them from a local clone of Deovandski/vraki-atlas
  python tools/atlas_data.py --check                   do they fit together? (every pull request runs it)

Deovandski, 2026-12-27: "That way the HusbandOutWorld repo has the legacy, the novels, the text, while the atlas holds all
the "database" like items". So the six files below live in Vraki Atlas, in its world/ folder (its README says how each one is
changed), and content/ has a copy that nobody edits here. .github/workflows/city-views.yml runs the first command once a day,
beside the city views, and keeps one pull request open.

The World Lore is still this repository's, and it wins. Some of what is in these files is written there too, in words: what
a seat on a wagon costs, a water region's name, the ground of a faction. When a copy brings a change like that, its line in
Legacy changes with it, at Deovandski's word (LORE below says where to look).
"""
import argparse
import json
import os
import sys

import paths    # nothing to install: the daily workflow runs this with plain Python
import zones

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'content')
# each file, and where the World Lore says the same in words
LORE = {
    'habitats.json': 'the Habitat lines of Fauna.md, Flora.md and Beasts.md, and Land.md › Land Regions',
    'paths.json': None,
    'travel.json': 'Economy.md › Travel, and Embassies & Guilds.md for the mail',
    'water-regions.json': 'Land.md › Water Regions',
    'world-map.json': 'the entry of a place that is new, moved or renamed, and Factions.md for the ground of a faction',
    'zones.json': None,
}


def load(raw):
    """{name: data} of the six files. Raises ValueError when they aren't whole or don't fit together."""
    data = {}
    for name in LORE:
        try:
            data[name] = json.loads(raw[name])
        except ValueError as e:
            raise ValueError(f'{name} is not whole: {e}')
    world = data['world-map.json']
    try:
        if world['water'] != 'water-regions.json':
            raise ValueError(f'world-map.json has its waters in {world["water"]}, which is not copied')
        wrong = zones.check(world, data['water-regions.json'], data['habitats.json'], data['zones.json'])
        wrong += paths.check(data['paths.json'], world, data['zones.json'])
    except (KeyError, TypeError) as e:
        raise ValueError(f'a field that this repository reads is missing or odd: {e!r}')
    if wrong:
        raise ValueError('\n  '.join(['The map does not fit together:', *wrong]))
    return data


def read(folder):
    out = {}
    for name in LORE:
        with open(os.path.join(folder, name), 'rb') as f:
            out[name] = f.read()
    return out


def copy(atlas):
    """Copies what changed, and returns a line about each file: which parts of it differ, and where the lore says it too."""
    new, old = read(os.path.join(atlas, 'world')), read(CONTENT)
    data, said = load(new), []
    for name, lore in LORE.items():
        if new[name] == old[name]:
            continue
        now, was = data[name], json.loads(old[name])
        parts = [k for k in {**was, **now} if k != '_about' and was.get(k) != now.get(k)]
        said.append(f'{name}: {", ".join(parts) or "only its notes or its layout"}' + (f'\n    in words: {lore}' if parts and lore else ''))
        with open(os.path.join(CONTENT, name), 'wb') as f:
            f.write(new[name])
    return said


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--atlas', help='a clone of Deovandski/vraki-atlas to copy from')
    p.add_argument('--check', action='store_true', help='only look at what is here')
    args = p.parse_args()
    if not args.atlas and not args.check:
        p.error('say --atlas <clone> or --check')
    try:
        if args.atlas:
            said = copy(args.atlas)
            print('\n'.join(['What changed:', *said]) if said else 'Nothing new.')
        else:
            data = load(read(CONTENT))
            print(f'The map and the travel rules fit together: {len(data["world-map.json"]["places"])} places, '
                  f'{len(data["zones.json"]["zones"])} zones, {len(data["paths.json"]["paths"])} stretches.')
    except (ValueError, OSError) as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()
