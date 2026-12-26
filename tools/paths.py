"""The paths of the world map: one list of every stretch somebody can travel, for travellers and Wingas alike.

Deovandski, 2026-12-26: "let's have an universal pathing system shared by winga and the current pathing system, but each
pathing will have attributes such what can/cannot travel, danger etc..." (World Lore Q&A › Travel, T17).

A stretch joins two neighbours: a road circle and the next one, or a place and the first circle of its road. The roads and
the lanes past the map's edge are content/world-map.json; the Wingas' own straight flights, and the rules for who may go
where, are content/travel.json. This file joins them into content/paths.json, which is never edited by hand:

    python tools/paths.py            # writes content/paths.json: after a road, a zone's border or a travel rule changes
    python tools/paths.py --check    # is it up to date? The build checks it too, and stops when it isn't

What a stretch says:
- "id": its two ends, joined by "~". Places come first, then the lower circle, so there is one id both ways.
- "a", "b": its ends. A text is a place's id, a number is a road circle.
- "on": "land", "sea", "lake" (a river too), "swamp" (by boat, all three), or "air" for a flight with no road under it.
  A stretch that touches a water circle is on that water, but for the ones "ashore" in content/travel.json: there the road
  runs from the town's gate down to the landing (T21).
- "roads": the roads it is part of, "from~to". Two roads can share a stretch. An "air" one has none.
- "who": who can go along it, by the ids of "ways" and "guild_rides" in content/travel.json, and "winga" for a Winga with
  mail. Who isn't in it can't. Where two roads share a stretch, it is open to everybody one of them is open to.
- "zones": the zones it lies in, by the ids of content/zones.json, for its danger, its weather and what lives there.
- "points": for "air", the spots on the way, each worth one road circle (T16).

Danger isn't written here, because the bandits change with the years: it is the zones' (or a circle's own, "danger" in
content/world-map.json), and Vraki Atlas has every year. The published copy, /data/paths.json, adds the levels of 1039 A.G.
"""
import json
import math
import os
import sys

import zones

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'content')
FILE = os.path.join(CONTENT, 'paths.json')
WATER = {'deep blue': 'sea', 'teal': 'lake', 'deep green': 'swamp'}
ABOUT = [
    'Every stretch of road, lane and flight on the world map, for travellers and Wingas alike: made by tools/paths.py, never edited by hand.',
    'The top of that file says what each field is. A road changes in world-map.json, and who may use it in travel.json; then run it again.',
]


def key(a, b):
    """A stretch's two ends in their one order: places first, then the lower circle."""
    return tuple(sorted((a, b), key=lambda e: (isinstance(e, int), e)))


def flight_points(a, b, gap):
    """The spots of a straight flight that count as a road circle each: one every "gap" pixels, at even distances."""
    (x, y), (u, v) = a, b
    pieces = max(1, math.floor(math.hypot(u - x, v - y) / gap + .5))
    return [[math.floor(x + (u - x) * i / pieces + .5), math.floor(y + (v - y) * i / pieces + .5)] for i in range(1, pieces)]


def stretches(world, travel, zone_list):
    places = {p['id']: p for p in world['places']}
    circles = {c['id']: c for c in world['circles']}
    at = {x['id']: (x['x'], x['y']) for x in world['places'] + world['unnamed'] + world['circles']}
    mail, private = travel['winga_mail'], set(travel['private_only']['places'])
    at.update((s['id'], (s['x'], s['y'])) for s in mail['rest_stops'] if 'x' in s)   # a flight can go by a rest stop that isn't on the map
    # Who needs shared travel can't go where only private boats do: the Shared Wagon and Boat, and a walker, who crosses the
    # water by the Shared Boat (T10, T12, Q13, Q14 and Q18).
    ways = [w['id'] for w in travel['ways']]
    public = {w['id'] for w in travel['ways'] if w['id'] == 'shared' or w.get('land_only')}
    guilds = {r['id']: {frozenset(road) for road in r['roads']} for r in travel['guild_rides']}
    never, round_ = set(mail['open_ocean']) | set(mail['avoids']), set(mail['goes_round'])
    order = [*ways, *guilds, 'winga']
    out = {}

    def zone(x, y):
        return next((z['id'] for z in zone_list if zones.inside(x, y, z['shapes'])), None)

    def add(a, b, on, who, road=None, points=None):
        a, b = key(a, b)
        s = out.setdefault((a, b), {'id': f'{a}~{b}', 'a': a, 'b': b, 'on': on, 'roads': [], 'who': set(), 'zones': []})
        s['who'] |= set(who)
        if road and road not in s['roads']:
            s['roads'].append(road)
        for spot in [at[a], *(points or []), at[b]]:
            z = zone(*spot)
            if z and z not in s['zones']:
                s['zones'].append(z)
        if points:
            s['points'] = points

    for r in world['routes'] + [x for x in world['lanes'] if x.get('from') and x.get('to')]:
        a, b = ends = (r['from'], r['to'])
        who = {w for w in ways if w not in public or not private & set(ends)}
        who |= {g for g, roads in guilds.items() if frozenset(ends) in roads}
        flies = not (places[a].get('off_map') or places[b].get('off_map') or round_ & set(ends))
        way = [a, *r['ids'], b]
        for p, q in zip(way, way[1:]):
            if places.get(q, {}).get('off_map') or places.get(p, {}).get('off_map'):
                continue   # the lane goes on past the map's edge, and nobody has counted how far
            wet = [WATER[circles[c]['look']] for c in (p, q) if isinstance(c, int) and circles[c]['look'] in WATER]
            add(p, q, wet[0] if wet else 'land', who | ({'winga'} if flies and not never & {p, q} else set()), f'{a}~{b}')
    for p, q in mail['flights']:
        if key(p, q) in out:
            raise SystemExit(f'content/travel.json: the flight {p}–{q} of winga_mail is a road already')
        first, last = key(p, q)
        add(first, last, 'air', {'winga'}, points=flight_points(at[first], at[last], mail['flight_px']))
    ends = {s['id']: s for s in out.values()}
    for i in travel['ashore']:
        if ends.get(i, {}).get('on') not in WATER.values():
            raise SystemExit(f'content/travel.json: ashore names {i}, which is no stretch on the water')
        ends[i]['on'] = 'land'
    rows = sorted(out.values(), key=lambda s: [(isinstance(e, int), e if isinstance(e, int) else 0, str(e)) for e in (s['a'], s['b'])])
    return [{**s, 'who': [w for w in order if w in s['who']]} for s in rows]


def text(rows):
    lines = ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows)
    about = ',\n'.join('  ' + json.dumps(a, ensure_ascii=False) for a in ABOUT)
    return f'{{\n "_about": [\n{about}\n ],\n "format": 1,\n "paths": [\n{lines}\n ]\n}}\n'


def read():
    return (json.load(open(os.path.join(CONTENT, f), encoding='utf-8')) for f in ('world-map.json', 'travel.json', 'zones.json'))


def check():
    world, travel, zoned = read()
    want = text(stretches(world, travel, zoned['zones']))
    have = open(FILE, encoding='utf-8').read() if os.path.exists(FILE) else ''
    if have != want:
        raise SystemExit('content/paths.json is not up to date with the roads and the travel rules: run python tools/paths.py')
    return json.loads(want)


def write(out_dir, world, levels):
    """/data/paths.json: the list, with the danger of 1039 A.G. on every stretch, as [bandits, nature, Hash band]."""
    zoned = {z['id']: z for z in json.load(open(os.path.join(CONTENT, 'zones.json'), encoding='utf-8'))['zones']}
    data = check()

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


if __name__ == '__main__':
    if '--check' in sys.argv:
        print(f'content/paths.json is up to date: {len(check()["paths"])} stretches.')
    else:
        w, t, z = read()
        rows = stretches(w, t, z['zones'])
        with open(FILE, 'w', encoding='utf-8') as f:
            f.write(text(rows))
        print(f'content/paths.json: {len(rows)} stretches, {sum("winga" in r["who"] for r in rows)} for Wingas.')
