"""The travel rules, published (issue #519): /data/travel.json, /data/paths.json and /data/winga-mail.json.

One source each: the roads, their circles and every place are content/world-map.json; the travel rules (fares, ways to
travel, Eguas, nights, food, off the road) are content/travel.json, whose lines are written in the World Lore
(Economy.md › Travel) and settled in World Lore Q&A › Travel. Both files are copies of Vraki Atlas's (tools/atlas_data.py).
The build joins the two into /data/travel.json, one file with everything a trip needs, for the games and the Vraki West
March campaign. The trip planner on the Interactive World Map is Vraki Atlas's and has a file of its own
(content/shared-map/).

build(b, m, data, levels) is called by tools/world_map.py, which passes its map data and the danger levels it worked out.
The build stops if a rule names a road or a place the map file doesn't have.
"""
import json
import math
import os

import gates


def _check(rules, data):
    ids = {p['id'] for p in data['places']}
    ends = {frozenset((r['from'], r['to'])) for r in data['routes']}
    for a, b in rules['fares']['main_roads']:
        if a not in ids or b not in ids:
            raise SystemExit(f'content/travel.json: main road {a}–{b} names a place content/world-map.json does not have')
        if frozenset((a, b)) not in ends:
            raise SystemExit(f'content/travel.json: main road {a}–{b} is not a road in content/world-map.json')
    for f in rules.get('crossings', []):
        if f['place'] not in ids:
            raise SystemExit(f'content/travel.json: the {f["name"]} names a place content/world-map.json does not have')
        for side in f.get('sides', []):
            for other in side:
                if frozenset((f['place'], other)) not in ends:
                    raise SystemExit(f'content/travel.json: the {f["name"]} names a road {f["place"]}–{other} content/world-map.json does not have')
    for p in (rules.get('private_only') or {}).get('places', []):
        if p not in ids:
            raise SystemExit(f'content/travel.json: private_only names {p}, a place content/world-map.json does not have')
    for r in rules.get('guild_rides', []):
        for town, stop in r.get('stops', {}).items():
            if town not in ids or stop not in ids:
                raise SystemExit(f'content/travel.json: the {r["name"]} stops at {town} › {stop}, which content/world-map.json does not have')
        if r['house'] not in ids:
            raise SystemExit(f'content/travel.json: the {r["name"]} names a house {r["house"]} content/world-map.json does not have')
        for a, b in r['roads']:
            if frozenset((a, b)) not in ends:
                raise SystemExit(f'content/travel.json: the {r["name"]} names a road {a}–{b} content/world-map.json does not have')
    if not any(w['id'] == 'shared' for w in rules['ways']):
        raise SystemExit('content/travel.json: the ways need "shared" (the water of a land-only way goes by it)')


def road_inns(data, circle_ids, near=60):
    """The road inns the World Lore names (World Lore Q&A › Places to Sleep, P4): points of interest called an inn, a
    rest or a camp that sit by a road circle, each matched to its nearest circle on a road (within near pixels)."""
    circ = {c['id']: c for c in data['circles'] if c['id'] in circle_ids}
    out = []
    for p in data['places']:
        n = p['name'].lower()
        if p['kind'] != 'poi' or p.get('off_map') or not any(w in n for w in (' inn', ' rest', 'camp')):
            continue
        best = min(circ.values(), key=lambda c: (c['x'] - p['x']) ** 2 + (c['y'] - p['y']) ** 2, default=None)
        if best and math.hypot(best['x'] - p['x'], best['y'] - p['y']) <= near:
            out.append({'id': p['id'], 'name': p['name'], 'circle': best['id']})
    return out


def published(rules, data, levels, stretches):
    """/data/travel.json: the rules, plus what the planner needs from the map file (one file to load)."""
    on_road = set()
    for r in data['routes'] + data.get('lanes', []):
        on_road.update(r['ids'])
    circ_lv = levels.get('circles', {})
    place_lv = levels.get('places', {})
    # by boat: deep blue at sea, teal on a lake or a river (World Lore Q&A › World Map, M31)
    water = {'deep blue': 'sea', 'teal': 'lake', 'deep green': 'swamp'}
    circles = []
    for c in data['circles']:
        if c['id'] not in on_road:
            continue
        row = {'id': c['id'], 'x': c['x'], 'y': c['y']}
        if c.get('look') in water:
            row['water'] = water[c['look']]
        lv = circ_lv.get(c['id']) or {}
        d = [lv.get('bandits') or 0, lv.get('nature') or 0, lv.get('hash') or 0]
        if any(d):
            row['d'] = d
        circles.append(row)
    places = []
    for p in data['places']:
        row = {'id': p['id'], 'name': p['name'], 'kind': p['kind'], 'x': p['x'], 'y': p['y']}
        for k in ('in', 'off_map'):
            if p.get(k):
                row[k] = p[k]
        lv = place_lv.get(p['id']) or {}
        d = [lv.get('bandits') or 0, lv.get('nature') or 0, lv.get('hash') or 0]
        if any(d):
            row['d'] = d
        places.append(row)
    off_nature = (data.get('danger') or {}).get('off_map') or {}
    main = {frozenset(x) for x in rules['fares']['main_roads']}
    # a road or lane with a stretch no Shared Boat goes along (T10, T12), from the one list of paths (T17)
    private = {road for s in stretches if 'shared' not in s['who'] and s['on'] != 'air' for road in s['roads']}
    routes = []
    for r in data['routes']:
        row = {'from': r['from'], 'to': r['to'], 'ids': r['ids'], 'look': r['look']}
        if r.get('via'):
            row['via'] = r['via']
        if frozenset((r['from'], r['to'])) in main and not r.get('via'):
            row['main'] = True
        if f'{r["from"]}~{r["to"]}' in private:
            row['private_only'] = True
        routes.append(row)
    lanes = [{'from': l['from'], 'to': l['to'], 'ids': l['ids'], 'heading': l.get('heading', ''),
              **({'private_only': True} if f'{l["from"]}~{l["to"]}' in private else {}),
              'nature': (off_nature.get(l['to']) if isinstance(off_nature.get(l['to']), int) else (off_nature.get(l['to']) or {}).get('nature'))}
             for l in data.get('lanes', []) if l.get('from') and l.get('to')]   # a lane that only branches off another into open sea is left out
    out = {'_about': rules['_about'] + [
        'Published by the build (tools/travel.py) from content/travel.json and content/world-map.json. "map": the size of the '
        'map in pixels and its scale. "places", "circles", "routes" and "lanes" are the map file\'s, cut to what the planner '
        'needs: a circle\'s "water" marks a circle travelled by boat: "sea" (deep blue), "lake" (teal, a lake or a river) or "swamp" (deep green, the Cruro swamps); "d" is [bandits, nature, Hash band] (0 for '
        'none); a route\'s "main" marks a main road, and its "private_only" (a lane\'s too) one with no Shared Boat or Shared Wagon. "road_inns" are the road inns the World Lore names, by their nearest circle. "gates" is where a road ends at a city, by the '
        'stretch\'s id in /data/paths.json: its points from the last circle to the gate. Only for drawing: nothing is counted on it.']}
    out.update({k: v for k, v in rules.items() if k != '_about'})
    out['map'] = {'w': data['size'][0], 'h': data['size'][1], 'km_per_px': (data.get('scale') or {}).get('km_per_px', 1.5)}
    out['places'] = places
    out['circles'] = circles
    out['routes'] = routes
    out['lanes'] = lanes
    out['gates'] = gates.by_stretch(gates.read())
    out['road_inns'] = road_inns(data, on_road)
    out['levels'] = {str(lv['n']): lv['title'] for lv in (data.get('danger') or {}).get('levels', [])}
    return out


def build(b, m, data, levels):
    path = os.path.join(m.CONTENT, 'travel.json')
    if not os.path.exists(path):
        return
    rules = json.load(open(path, encoding='utf-8'))
    _check(rules, data)
    import paths
    stretches = paths.read()['paths']
    out = published(rules, data, levels, stretches)
    os.makedirs(os.path.join(b.out, 'data'), exist_ok=True)
    with open(os.path.join(b.out, 'data', 'travel.json'), 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
    import winga_mail
    paths.write(b.out, data, levels)   # /data/paths.json: every stretch, and who can go along it (T17)
    winga_mail.write(b.out, rules, data, stretches)   # /data/winga-mail.json: the days a letter takes (T13)
