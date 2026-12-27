"""The travel planner on the Interactive World Map (issue #519): from anywhere to anywhere, with the days and the cost.

One source each: the roads, their circles and every place are content/world-map.json; the travel rules (fares, ways to
travel, Eguas, nights, food, off the road) are content/travel.json, whose lines are written in the World Lore
(Economy.md › Travel) and settled in World Lore Q&A › Travel. Both files are copies of Vraki Atlas's (tools/atlas_data.py).
The build joins the two into /data/travel.json, the one file
the planner reads, on this site and on any other (Sinoi the Fisherman, the Vraki West March campaign).

Reusable component: travel_planner_html() (script site/js/travel-planner.js, styles site/css/travel-planner.css). It
sits beside a layer map (site/js/layer-map.js) and draws on it: the route as a dark lane with white chevrons riding it,
as Sinoi the Fisherman does (its issue #251). Usage, in a build:

    travel_planner_html(uid='travel', map_id='world-map', src='/data/travel.json', title='Travel planner')

On another site, with the map loaded from www.husbandoutworld.com (see the top of site/js/travel-planner.js):

    <div data-travel-planner-src="https://www.husbandoutworld.com/data/travel-planner.html" data-map="#my-map"></div>

build(b, m, data, levels) is called by tools/world_map.py, which passes its map data and the danger levels it worked out.
It writes /data/travel.json and returns the planner's markup for the map page. The build stops if a rule names a road or a
place the map file doesn't have.
"""
import json
import math
import os

import gates

from world_map import esc

WORDS = {
    'title': 'Travel planner',
    'lead': 'From anywhere to anywhere: pick two places, or press a spot on the map, and see the way, the days and the cost.',
    'from': 'From', 'to': 'To', 'swap': 'Swap From and To', 'pick': 'Pick on the map', 'picking': 'Press the map…',
    'place_hint': 'A city, village or place, or a spot on the map',
    'way': 'Travel by', 'people': 'Travellers', 'sleep': 'Nights at road inns', 'camp': 'Camp (free)',
    'egua': 'Egua', 'food': 'Count food', 'go': 'Find the way', 'clear': 'Clear',
    'share': 'Copy a link to this trip', 'copied': 'Link copied',
    'none': 'Pick where from and where to.',
    'no_way': 'No road or lane joins these two places.',
    'circles': 'circles', 'circle': 'circle', 'days': 'days', 'day': 'day', 'nights': 'nights', 'night': 'night',
    'total': 'Total', 'fares': 'Fares', 'escort': 'Escort', 'inns': 'Road inns', 'upkeep': 'Egua upkeep', 'food_cost': 'Food',
    'ferry': 'Ferry', 'stops': 'The way', 'by_boat': 'by boat', 'by_sea': 'by sea', 'by_lake': 'by lake or river', 'by_swamp': 'through the swamps', 'by_land': 'by land', 'main_road': 'main road',
    'off_road': 'Off the road', 'km': 'Km', 'edge': 'past the map\'s edge', 'beyond': 'Beyond the map\'s edge: no one has counted the way.',
    'danger': 'On the way', 'bandits': 'Bandits', 'nature': 'Nature', 'hash': 'Hash', 'band': 'band',
    'levels': {'1': 'Low', '2': 'Watch out', '3': 'High'},
    'inn_at': 'Road inn', 'proposed': 'Proposed: waits on the author\'s answer', 'rules': 'Travel rules',
    'free': 'free', 'pearls': 'pearls', 'pearl': 'pearl', 'each': 'each', 'party': 'for the party',
    'water_walk': 'The water is crossed by the shared boat.', 'no_shared': 'No Shared Boat goes that way, only a Private Boat.',
    'shorter': 'A Private Boat takes a shorter way, where no Shared Boat goes.', 'wagon': 'for the wagon', 'walk_free': 'free on foot', 'hours': 'h', 'up': 'up', 'down': 'down',
    'spot': 'A spot on the map', 'here_x': 'X', 'here_y': 'Y',
    'noscript': 'The travel planner needs JavaScript. The roads and their circles are in the lists under the map.',
}


def planner_names(data):
    """The names in the travel data as words for the planner's markup: {key: English}. A page that is translated writes
    them there, so its translations reach them; the ids, the numbers and the English stay in /data/travel.json."""
    out = {}
    for w in data['ways']:
        out[f'way-{w["id"]}'] = w['name']
        if w.get('water_name'):
            out[f'water-{w["id"]}'] = w['water_name']
            out[f'option-{w["id"]}'] = f'{w["name"]} / {w["water_name"].split(" ")[-1]}'   # "Shared Wagon / Boat"
    out.update({f'egua-{k["id"]}': k['name'] for k in data['eguas']['kinds']})
    out.update({f'tier-{t["id"]}': t['name'] for t in data['nights']['tiers']})
    out.update({f'ball-{b["id"]}': b['name'] for b in data['balls']})
    for x in data.get('crossings', []):
        out[f'crossing-{x["id"]}'] = x['name']
        if x.get('walk_name'):
            out[f'walk-{x["id"]}'] = x['walk_name']
    out.update({f'place-{p["id"]}': p['name'] for p in data['places']})
    return out


def travel_planner_html(uid, map_id, src, title=None, words=None, rules_link='', lore_link='', names=None):
    """The planner's form and result area. Everything the script needs is in data attributes: data-src (the travel data),
    data-map (a CSS selector for the layer map it draws on). Its words are in the markup, so the site's translations
    reach them. names (planner_names()) does the same for the places and the ways to travel; without it the planner
    shows the names in the travel data."""
    w = dict(WORDS, **(words or {}))
    script_words = ('circles', 'circle', 'days', 'day', 'nights', 'night', 'total', 'fares', 'escort', 'inns', 'upkeep',
                    'food_cost', 'ferry', 'stops', 'by_boat', 'by_sea', 'by_lake', 'by_swamp', 'by_land', 'main_road', 'off_road', 'km', 'edge', 'beyond',
                    'danger', 'bandits', 'nature', 'hash', 'band', 'inn_at', 'proposed', 'free', 'pearls', 'pearl', 'each',
                    'party', 'water_walk', 'no_shared', 'shorter', 'wagon', 'walk_free', 'hours', 'up', 'down', 'none', 'no_way', 'spot', 'picking', 'pick', 'copied', 'share')
    # the words the script writes with, as text in the page (so the site's translations reach them), never shown
    said = ''.join(f'<span data-w="{k}">{esc(w[k])}</span>' for k in script_words)
    said += ''.join(f'<span data-w="level{n}">{esc(v)}</span>' for n, v in w['levels'].items())
    said += ''.join(f'<span data-n="{esc(k)}">{esc(v)}</span>' for k, v in (names or {}).items())
    t = esc(title or w['title'])
    links = ''
    if rules_link or lore_link:
        links = '<p class="travel-planner__links">' + ' · '.join(
            x for x in (f'<a href="{esc(lore_link)}">{esc(w["rules"])}</a>' if lore_link else '',
                        f'<a href="{esc(rules_link)}" translate="no">travel.json</a>' if rules_link else '') if x) + '</p>'
    field = lambda k: (
        f'<div class="travel-planner__field"><label for="{uid}-{k}">{esc(w[k])}</label>'
        f'<div class="travel-planner__input"><input id="{uid}-{k}" type="text" data-end="{k}" list="{uid}-places" autocomplete="off" '
        f'placeholder="{esc(w["place_hint"])}">'
        f'<button type="button" class="travel-planner__pick" data-pick="{k}" aria-label="{esc(w["pick"])}: {esc(w[k])}" title="{esc(w["pick"])}">'
        f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5z"/></svg>'
        f'</button></div></div>')
    # a FastTab, as the site's other collapsible sections (fast_tab_html() in tools/build.py), but its own markup and
    # styles, so the component still needs no other stylesheet: collapsed to start, the title and the trip's summary
    # in its header, a chevron that flips. It opens by itself for a trip in the page's address, #<uid> or .plan().
    return (
        f'<section class="travel-planner" id="{esc(uid)}" data-travel-planner data-src="{esc(src)}" data-map="#{esc(map_id)}" '
        f'aria-labelledby="{esc(uid)}-title">'
        f'<details class="travel-planner__tab" data-tab><summary class="travel-planner__head">'
        f'<h2 class="travel-planner__title" id="{esc(uid)}-title">{t}</h2>'
        f'<span class="travel-planner__sum" data-sum></span>'
        f'<svg class="travel-planner__chevron" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false">'
        f'<path d="M3 6l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        f'</summary><div class="travel-planner__body">'
        f'<p class="travel-planner__lead">{esc(w["lead"])}</p>'
        f'<form class="travel-planner__form" novalidate>'
        f'<div class="travel-planner__ends">{field("from")}'
        f'<button type="button" class="travel-planner__swap" data-swap aria-label="{esc(w["swap"])}" title="{esc(w["swap"])}">⇅</button>'
        f'{field("to")}</div>'
        f'<datalist id="{uid}-places"></datalist>'
        f'<div class="travel-planner__opts">'
        f'<label class="travel-planner__opt"><span>{esc(w["way"])}</span><select data-opt="way"></select></label>'
        f'<label class="travel-planner__opt" data-needs-egua hidden><span>{esc(w["egua"])}</span><select data-opt="egua"></select></label>'
        f'<label class="travel-planner__opt"><span>{esc(w["people"])}</span><input type="number" data-opt="people" min="1" max="99" value="1" inputmode="numeric"></label>'
        f'<label class="travel-planner__opt"><span>{esc(w["sleep"])}</span><select data-opt="sleep"><option value="camp">{esc(w["camp"])}</option></select></label>'
        f'<label class="travel-planner__check"><input type="checkbox" data-opt="food" checked><span>{esc(w["food"])}</span></label>'
        f'</div>'
        f'<div class="travel-planner__buttons"><button type="submit" class="travel-planner__go">{esc(w["go"])}</button>'
        f'<button type="button" class="travel-planner__clear" data-clear>{esc(w["clear"])}</button>'
        f'<button type="button" class="travel-planner__share" data-share hidden>{esc(w["share"])}</button></div>'
        f'</form>'
        f'<div class="travel-planner__result" aria-live="polite"><p class="travel-planner__none">{esc(w["none"])}</p></div>'
        f'{links}</div></details><div class="travel-planner__words" hidden>{said}</div><noscript><p>{esc(w["noscript"])}</p></noscript></section>')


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
        return '', None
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
    from world_map import absolute
    base = m.CFG['base_url']
    html = travel_planner_html('travel', 'world-map', '/data/travel.json', lore_link='/lore/economy/?mode=bts#cat-travel',
                               rules_link='/data/travel.json', names=planner_names(out))
    with open(os.path.join(b.out, 'data', 'travel-planner.html'), 'w', encoding='utf-8') as f:   # for other sites, like world-map.html
        f.write(absolute(travel_planner_html('travel', 'world-map', f'{base}/data/travel.json', lore_link='/lore/economy/?mode=bts#cat-travel',
                                             rules_link='/data/travel.json'), base) + '\n')
    with open(os.path.join(b.out, 'data', 'travel-planner-example.html'), 'w', encoding='utf-8') as f:
        f.write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Travel planner: the planner and the map by themselves, for other sites</title>
<link rel="stylesheet" href="../css/layer-map.css">
<link rel="stylesheet" href="../css/travel-planner.css">
<style>body {{ margin: 1rem; font: 1rem/1.5 system-ui, sans-serif; }}</style>
</head>
<body>
<!-- All another site needs: the two stylesheets, the two scripts, and these two tags. How to use it: the top of travel-planner.js. -->
<div data-travel-planner-src="travel-planner.html" data-map="#the-map"><a href="{base}/lore/map/">The travel planner</a></div>
<div id="the-map" data-layer-map-src="world-map.html"><a href="{base}/lore/map/">The Interactive World Map</a></div>
<script src="../js/layer-map.js"></script>
<script src="../js/travel-planner.js"></script>
</body>
</html>
''')
    return html, out
