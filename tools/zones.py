"""The zones of the world map (content/zones.json, a copy from Vraki Atlas): one set of borders under every layer.

Deovandski, 2026-12-24: "we establish the zoning and all the structural for fauna, beasts, factions, hash, and everything
else on top of the same universal zoning". Every spot of the 4000 x 2000 map lies in exactly one zone, and neighbours share
the same border points. The other map files draw no borders of their own; they name zones:

- content/water-regions.json: a region's "zones" are its water;
- content/habitats.json: an area's "zones" (and "towns") are its ground;
- content/world-map.json: a faction's area has "zones" it holds, "reach" it only reaches into, "towns" or a "village";
  an Economic Region is every zone that names it in its "economy"; the Nature and Hash danger are the zones' own values.
  "danger" › "places" and "circles" keep only what differs from the zone they stand in.

expand() turns the names back into shapes and full lists, so the page's code, and every project that reads the published
/data/ files, find the same fields as before the zones: "shapes" everywhere, "danger" › "areas", all of "danger" ›
"circles", "danger" › "hash" › "bands" and the circle lists of "zones" (the West March encounter tables).

    python tools/zones.py --check            # the zones fit together, and every name in the other files exists
    python tools/zones.py --write <folder>   # the four expanded files, as the build publishes them

Standard library only.
"""
import copy
import json
import math
import os
import sys

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'content')
WATER_KINDS = ('fresh', 'salt')
LOOKS = {'deep blue': ('salt',), 'teal': ('fresh',), 'deep green': ('swamp',)}   # a boat circle stands in its water's zone


def edges(ring):
    return zip(ring, ring[1:] + ring[:1])


def area(ring):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in edges(ring)) / 2


def inside(x, y, shapes):
    """Even-odd: a hole's ring counts out what its outer ring counted in."""
    hit = False
    for ring in shapes:
        for (x1, y1), (x2, y2) in edges(ring):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                hit = not hit
    return hit


def distance(x, y, shapes):
    """How far a spot is from the nearest border of a shape."""
    best = math.inf
    for ring in shapes:
        for (x1, y1), (x2, y2) in edges(ring):
            dx, dy = x2 - x1, y2 - y1
            t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / ((dx * dx + dy * dy) or 1)))
            best = min(best, math.hypot(x - x1 - t * dx, y - y1 - t * dy))
    return best


def join(shapes_list):
    """Several zones as one shape: a border two of them share is walked once each way, so it cancels out."""
    left = {}
    for shapes in shapes_list:
        for ring in shapes:
            for a, b in edges([tuple(p) for p in ring]):
                key = (a, b) if a < b else (b, a)
                if key in left:
                    del left[key]
                else:
                    left[key] = (a, b)
    at = {}
    for a, b in left:
        at.setdefault(a, []).append(b)
        at.setdefault(b, []).append(a)
    out = []
    while at:
        start = min(at)
        ring, here = [], start
        while here in at:
            nxt = at[here].pop()
            if not at[here]:
                del at[here]
            at[nxt].remove(here)
            if not at[nxt]:
                del at[nxt]
            ring.append(here)
            here = nxt
        # drop the points on a straight line that a cancelled border left behind
        ring = [p for i, p in enumerate(ring) if (ring[i - 1][0] - p[0]) * (ring[(i + 1) % len(ring)][1] - p[1])
                != (ring[i - 1][1] - p[1]) * (ring[(i + 1) % len(ring)][0] - p[0])]
        out.append([list(p) for p in ring])
    # an outline runs one way and a hole in it (a lake in a forest) the other, so any way of filling a shape leaves it out
    for i, ring in enumerate(out):
        x, y = (ring[0][0] + ring[1][0]) / 2, (ring[0][1] + ring[1][1]) / 2
        hole = sum(inside(x, y, [r]) for j, r in enumerate(out) if j != i) % 2 == 1
        if (area(ring) < 0) != hole:
            ring.reverse()
    return sorted(out, key=lambda r: -abs(area(r)))


def round_area(x, y, r, n=24):
    return [[round(x + r * math.cos(2 * math.pi * i / n)), round(y + r * math.sin(2 * math.pi * i / n))] for i in range(n)]


def load(folder=CONTENT):
    """(world map, water regions, habitats, zones), as written in content/."""
    read = lambda n: json.load(open(os.path.join(folder, n), encoding='utf-8'))
    world = read('world-map.json')
    return world, read(world['water']), read('habitats.json'), read('zones.json')


def circle_zones(world, zones):
    """{circle id: zone id}. A boat circle stands in the water its look says, any other on land; "zone" on a circle wins."""
    out = {}
    for c in world['circles']:
        if c.get('zone'):
            out[c['id']] = c['zone']
            continue
        kinds = LOOKS.get(c['look'])
        ok = [z for z in zones if (z['kind'] in kinds if kinds else z['kind'] not in WATER_KINDS)]
        x, y = c['x'], c['y']
        out[c['id']] = next((z['id'] for z in ok if inside(x, y, z['shapes'])), None) \
            or min(ok, key=lambda z: distance(x, y, z['shapes']))['id']
    return out


def expand(world, water, hab, zfile):
    """Copies of the four files with every zone name turned back into shapes and full lists."""
    world, water, hab, zfile = (copy.deepcopy(x) for x in (world, water, hab, zfile))
    zones = zfile['zones']
    byid = {z['id']: z for z in zones}
    places = {p['id']: p for p in world['places']}
    danger = world['danger']
    joined = {}

    def shape(ids):
        key = tuple(sorted(ids))
        if key not in joined:
            joined[key] = join([byid[i]['shapes'] for i in key])
        return copy.deepcopy(joined[key])

    def town(tid):
        return round_area(places[tid]['x'], places[tid]['y'], danger['places'][tid]['r'])

    k = water['size'][0] / world['size'][0]
    for r in water['regions']:
        r['shapes'] = [[[round(x * k, 1), round(y * k, 1)] for x, y in ring] for ring in shape(r['zones'])]
    for a in hab['areas']:
        if 'shapes' not in a:
            a['shapes'] = (shape(a['zones']) if a.get('zones') else []) + [town(t) for t in a.get('towns', [])]
    for e in world.get('economy', []):
        e['shapes'] = shape([z['id'] for z in zones if e['id'] in z.get('economy', [])])
    for f in world.get('factions', []):
        for a in list(f['areas']):
            if a.get('village'):
                v = places[a['village']]
                a['shapes'] = [round_area(v['x'], v['y'], a['r'])]
            elif a.get('town'):
                a['shapes'] = [town(a['town'])]
            else:
                a['shapes'] = shape(a['zones'])
                if a.get('reach'):   # ground it only reaches into: an area of its own, drawn fainter
                    f['areas'].append({'id': a['id'] + '-reach', 'name': a.get('name', '') + ' (reaches in)', 'zones': a['reach'],
                                       'reaches': True, **({'hatched': True} if a.get('hatched') else {}), 'shapes': shape(a['reach'])})

    # danger: a zone's own levels, then what a place or a road circle keeps for itself
    cz = circle_zones(world, zones)
    own = danger.get('circles', {})
    danger['circles'] = {str(c['id']): [own.get(str(c['id']), {}).get(t, byid[cz[c['id']]][t]) for t in ('bandits', 'nature')]
                         for c in world['circles']}
    pz = {pid: next(z['id'] for z in zones if inside(places[pid]['x'], places[pid]['y'], z['shapes'])) for pid in danger['places']}
    danger['hash'] = {**danger.get('hash', {}), 'bands': {
        '_about': "Every city's and road circle's Hash band, 1 Most to 5 Rarest: its zone's (content/zones.json), or its own.",
        'places': {pid: p.get('hash', byid[pz[pid]]['hash']) for pid, p in danger['places'].items()},
        'circles': {str(c['id']): own.get(str(c['id']), {}).get('hash', byid[cz[c['id']]]['hash']) for c in world['circles']}}}
    danger['areas'] = [{'id': f'nature-{n}', 'nature': n, 'shapes': shape([z['id'] for z in zones if z['nature'] == n])}
                       for n in (1, 2, 3)]

    # the encounter tables a circle's zone calls for, whatever its road's own (the West March campaign)
    for t in world.get('zones', []):
        t['ids'] = [c['id'] for c in world['circles'] if byid[cz[c['id']]].get('table') == t['id']]

    border = {}
    for z in zones:
        for ring in z['shapes']:
            for a, b in edges([tuple(p) for p in ring]):
                border.setdefault((a, b) if a < b else (b, a), []).append(z['id'])
    near = {z['id']: set() for z in zones}
    for ids in border.values():
        for a in ids:
            near[a] |= set(ids) - {a}
    for z in zones:
        z['circles'] = [c for c, zid in cz.items() if zid == z['id']]
        z['towns'] = [p for p, zid in pz.items() if zid == z['id']]
        z['neighbours'] = sorted(near[z['id']])
    return world, water, hab, zfile


def check(world, water, hab, zfile):
    """What is wrong, as a list of sentences: a gap or an overlap between zones, or a name that isn't a zone's."""
    bad, seen, ids = [], {}, [z['id'] for z in zfile['zones']]
    W, H = zfile['size']
    if len(set(ids)) != len(ids):
        bad.append('two zones have the same id')
    for z in zfile['zones']:
        for ring in z['shapes']:
            for a, b in edges([tuple(p) for p in ring]):
                seen.setdefault((a, b) if a < b else (b, a), []).append(z['id'])
        if z['region'] not in zfile['regions']:
            bad.append(f'{z["id"]}: no region "{z["region"]}"')
        if z['hash'] not in (1, 2, 3, 4, 5) or z['nature'] not in (1, 2, 3) or z['bandits'] not in (1, 2, 3):
            bad.append(f'{z["id"]}: a level is out of range')
        if z.get('table') not in {x['id'] for x in world['zones']}:
            bad.append(f'{z["id"]}: no encounter table "{z.get("table")}"')
        for e in z['economy']:
            if e not in {x['id'] for x in world['economy']}:
                bad.append(f'{z["id"]}: no economic region "{e}"')
    frame = lambda a, b: (a[0] == b[0] and a[0] in (0, W)) or (a[1] == b[1] and a[1] in (0, H))
    for (a, b), who in seen.items():
        if len(who) != (1 if frame(a, b) else 2):
            bad.append(f'the border {list(a)} to {list(b)} belongs to {len(who)} zones ({", ".join(who)}): neighbours must share every point')
    towns, places = set(world['danger']['places']), {p['id'] for p in world['places']}
    named = [(f'water region {r["id"]}', r['zones']) for r in water['regions']]
    named += [(f'habitat area {a["id"]}', a.get('zones', [])) for a in hab['areas']]
    named += [(f'faction {f["id"]}', a.get('zones', []) + a.get('reach', [])) for f in world['factions'] for a in f['areas']]
    named += [(f'road circle {c["id"]}', [c['zone']]) for c in world['circles'] if c.get('zone')]
    for who, zs in named:
        bad += [f'{who}: no zone "{z}"' for z in zs if z not in ids]
    for who, ts in [(f'habitat area {a["id"]}', a.get('towns', [])) for a in hab['areas']] \
            + [(f'faction {f["id"]}', [a['town']] if a.get('town') else []) for f in world['factions'] for a in f['areas']]:
        bad += [f'{who}: no city "{t}"' for t in ts if t not in towns]
    bad += [f'faction {f["id"]}: no village "{a["village"]}"' for f in world['factions'] for a in f['areas'] if a.get('village') and a['village'] not in places]
    return bad


def main():
    files = load()
    bad = check(*files)
    if bad:
        sys.exit('zones: ' + '\nzones: '.join(bad))
    if '--write' in sys.argv:
        out = sys.argv[sys.argv.index('--write') + 1]
        os.makedirs(out, exist_ok=True)
        for name, data in zip(('world-map.json', files[0]['water'], 'habitats.json', 'zones.json'), expand(*files)):
            with open(os.path.join(out, name), 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
    print(f'zones: {len(files[3]["zones"])} zones fit together, and every name in the map files is one of them.')


if __name__ == '__main__':
    main()
