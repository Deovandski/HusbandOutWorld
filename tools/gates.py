"""Where the world's roads meet a city's streets (Deovandski, 2026-12-26; World Lore Q&A › World Map, M37).

A road ends at a gate and a boat at a dock, not at the city's marker. The gates are drawn in Vraki Atlas and arrive with
the city views: "gates" in content/city-views/layouts/<city>.json, in the world map's own pixels. Nothing is written
here: tools/world_map.py draws them ("City gates") and tools/travel.py gives them to the travel planner, whose lane goes
through them. No day, fare or circle depends on one. Before the first gates arrive, both work as they did.

Also the small roads: "small_roads" in content/world-map.json, to the places no main road reaches.
"""
import json, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAYOUTS = os.path.join(HERE, 'content', 'city-views', 'layouts')


def read():
    """Every gate: {town, id, kind ("road" or "dock"), at, ways: {road circle: [[x, y], …] from the circle to the gate, without the circle}}."""
    out = []
    for f in sorted(os.listdir(LAYOUTS)) if os.path.isdir(LAYOUTS) else []:
        if not f.endswith('.json'):
            continue
        town = json.load(open(os.path.join(LAYOUTS, f), encoding='utf-8'))
        if (town.get('frame') or {}).get('space') != 'world':
            continue   # only a layout drawn in the world map's pixels can say where a road ends on it
        for g in town.get('gates') or []:
            bends = g.get('bends') or {}
            ways = {c: (bends.get(c) or []) + [g['at']] for c in (j.split('~')[1] for j in g.get('joins') or [])}
            out.append({'town': town['id'], 'id': g['id'], 'kind': g['kind'], 'at': g['at'], 'ways': ways})
    return out


def by_stretch(gates):
    """{"sanbi~125": [[x, y], …]}: the end of each road, from its last circle (left out) to the gate, by the stretch's id in content/paths.json."""
    return {f'{g["town"]}~{c}': way for g in gates for c, way in sorted(g['ways'].items(), key=lambda kv: int(kv[0]))}


def _line(points):
    return ' '.join(f'{x:g},{y:g}' for x, y in points)


def gates_svg(data, gates):
    """The "City gates" layer: each gate, and the last stretch of every road to it."""
    at = {str(c['id']): [c['x'], c['y']] for c in data['circles']}
    lines = ''.join(f'<polyline class="layer-map__gate-road layer-map__gate-road--{g["kind"]}" points="{_line([at[c]] + way)}"/>'
                    for g in gates for c, way in g['ways'].items() if c in at)
    marks = ''.join((f'<rect class="layer-map__gate" x="{g["at"][0] - 7:g}" y="{g["at"][1] - 7:g}" width="14" height="14"/>' if g['kind'] == 'road' else
                     f'<circle class="layer-map__gate layer-map__gate--dock" cx="{g["at"][0]:g}" cy="{g["at"][1]:g}" r="8"/>') for g in gates)
    return lines + marks


def small_roads_svg(data):
    """The "Small roads to villages" layer. The village's own point is left out of "points", so its line follows it when it moves."""
    at = {p['id']: [p['x'], p['y']] for p in data['places'] + data.get('unnamed', []) if p.get('id')}
    circles = {c['id'] for c in data['circles']}
    out = ''
    for r in data.get('small_roads', []):
        if r['id'] not in at or (r['to'] not in at and r['to'] not in circles):
            raise SystemExit(f'content/world-map.json: the small road to {r["id"]} from {r["to"]} names a place or circle that isn\'t on the map')
        out += f'<polyline class="layer-map__small-road layer-map__small-road--{r["kind"]}" points="{_line(r["points"] + [at[r["id"]]])}"/>'
    return out
