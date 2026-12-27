"""Where the world's roads meet a city's streets (Deovandski, 2026-12-26; World Lore Q&A › World Map, M37).

A road ends at a gate and a boat at a dock, not at the city's marker. The gates are drawn in Vraki Atlas and arrive with
the city views: "gates" in content/city-views/layouts/<city>.json, in the world map's own pixels. Nothing is written
here: tools/travel.py publishes them in /data/travel.json, for whoever draws a trip. No day, fare or circle depends on one.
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
