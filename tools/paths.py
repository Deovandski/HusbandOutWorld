"""The paths of the world map: one list of every stretch somebody can travel, for travellers and Wingas alike.

Deovandski, 2026-12-26: "let's have an universal pathing system shared by winga and the current pathing system, but each
pathing will have attributes such what can/cannot travel, danger etc..." (World Lore Q&A › Travel, T17).

The list is content/paths.json. Vraki Atlas makes it from the roads and the travel rules (`npm run world` there; its
world/README.md says what each field is), and tools/atlas_data.py copies it here beside them, so it is never edited here.
The travel planner and the Wingas both go by it, and the build publishes it as /data/paths.json, with the danger of 1039 A.G.
on every stretch. It isn't in the list itself, because the bandits change with the years: Vraki Atlas has every year.
"""
import json
import os

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'content')
FORMAT = 1


def read():
    return json.load(open(os.path.join(CONTENT, 'paths.json'), encoding='utf-8'))


def check(data, world, zoned):
    """What is wrong with the list, as sentences: a road it doesn't have, or a name nobody knows."""
    if data['format'] != FORMAT:
        return [f'paths.json has format {data["format"]}, and this repository reads {FORMAT}: change the readers first']
    ends = {x['id'] for x in world['places'] + world['unnamed'] + world['circles']}
    ids, off_map = {z['id'] for z in zoned['zones']}, {p['id'] for p in world['places'] if p.get('off_map')}
    have = {frozenset((s['a'], s['b'])) for s in data['paths']}
    bad = [f'{s["id"]} in paths.json is in a zone that zones.json does not have' for s in data['paths'] if not set(s['zones']) <= ids]
    for r in world['routes'] + [x for x in world['lanes'] if x.get('from') and x.get('to')]:
        way = [r['from'], *r['ids'], r['to']]
        bad += [f'the road from {way[0]} to {way[-1]} goes by {e}, which is not on the map' for e in way if e not in ends]
        bad += [f'paths.json has no stretch from {a} to {b}, on the road from {way[0]} to {way[-1]}' for a, b in zip(way, way[1:])
                if not off_map & {a, b} and frozenset((a, b)) not in have]
    return bad


def write(out_dir, world, levels):
    """/data/paths.json: the list, with the danger of 1039 A.G. on every stretch, as [bandits, nature, Hash band]."""
    zoned = {z['id']: z for z in json.load(open(os.path.join(CONTENT, 'zones.json'), encoding='utf-8'))['zones']}
    data = read()

    def worst(rows):
        out = []
        for k in ('bandits', 'nature', 'hash'):
            n = [r[k] for r in rows if isinstance(r.get(k), int) and r[k]]
            out.append((min if k == 'hash' else max)(n) if n else 0)   # band 1 has the most Hash
        return out
    for s in data['paths']:
        own = [levels['circles'][e] for e in (s['a'], s['b']) if e in levels.get('circles', {})]
        s['danger'] = worst(own if own and s['on'] != 'air' else [zoned[z] for z in s['zones']])
    data['_about'] = [
        'Every stretch of road, lane and flight on the world map of #HusbandOutWorld, for travellers and Wingas alike. Published by the build (tools/paths.py).',
        '"a" and "b" are its two ends, by the ids of /data/world-map.json: a text is a place, a number a road circle. "id" is both, joined by "~". It goes both ways.',
        '"on" is "land", "sea", "lake" (a river too), "swamp", or "air" for a flight of the Wingas with no road under it, whose "points" are the spots on the way: each counts as one road circle.',
        '"roads" are the roads and lanes it is part of. "zones" are the zones it lies in, for its weather and what lives there.',
        '"who" says who can go along it, and who isn\'t in it can\'t: "shared", "walk", "private", "ride" and "ride_escort" are the ways to travel of /data/travel.json, a guild\'s boat has its own id there ("guild_rides"), and "winga" is a Winga with mail.',
        '"danger" is [bandits, nature, Hash band] in 1039 A.G., the worst on the stretch: 1 Low, 2 Watch out, 3 High, and Hash from band 1, the most, to 5; 0 is none. Bandits change with the years: Vraki Atlas has every year (danger-years.json, by zone and circle).',
    ]
    with open(os.path.join(out_dir, 'data', 'paths.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
