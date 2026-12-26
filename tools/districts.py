"""The districts of the kingdoms (Deovandski, 2026-12-26; World Lore Q&A › World Map, M38 and M39).

A district is a part of a city with a name of its own: those of Sanbi, Forway, Tolerideme and Freeish, Gandew's three levels, and Waterfall's upper and lower city. Their borders are drawn in
Vraki Atlas and arrive with the city views: the items of the kind "district" or "level" in "districts" of
content/city-views/layouts/<city>.json, in the world map's own pixels. Nothing is written here: tools/world_map.py draws
them ("Districts") and lists them in the city's dialog. One marked "proposed" waits for Deovandski in the Atlas, so it
isn't shown here: the website never shows a name he hasn't given or approved.
"""
import json, os
from html import escape

from gates import LAYOUTS

# one per district of a city, in the order of the layout; two neighbours never get the same
COLORS = ('#e8b84a', '#4aa3e8', '#d9698a', '#6fbf73', '#9a7be0', '#e8824a', '#4cc0b5')


def read():
    """{city: [{id, name, points}, …]}, each list A to Z by name. A city with no district Deovandski named or approved is left out."""
    out = {}
    for f in sorted(os.listdir(LAYOUTS)) if os.path.isdir(LAYOUTS) else []:
        if not f.endswith('.json'):
            continue
        town = json.load(open(os.path.join(LAYOUTS, f), encoding='utf-8'))
        if (town.get('frame') or {}).get('space') != 'world':
            continue   # only a layout drawn in the world map's pixels can be laid over it
        found = [{'id': d['id'], 'name': d['name'], 'points': d['points']} for d in town.get('districts') or []
                 if d.get('kind') in ('district', 'level') and d.get('name') and d.get('basis') != 'proposed']
        if found:
            out[town['id']] = sorted(found, key=lambda d: d['name'].lower())
    return out


def _heart(ring):
    """The middle of a shape, where its name goes."""
    size = x = y = 0
    for (ax, ay), (bx, by) in zip(ring, ring[1:] + ring[:1]):
        part = ax * by - bx * ay
        size, x, y = size + part, x + (ax + bx) * part, y + (ay + by) * part
    return (x / (3 * size), y / (3 * size)) if size else ring[0]


def svg(districts):
    """The "Districts" layer: each district's ground, and its name in it, on one line or a word to a line, whichever is bigger."""
    shapes = names = ''
    for town in districts.values():
        for i, d in enumerate(town):
            x, y = _heart(d['points'])
            xs, ys = [p[0] for p in d['points']], [p[1] for p in d['points']]
            font, words = max((min((max(xs) - min(xs)) / max(map(len, w)), (max(ys) - min(ys)) / (len(w) * 1.6), 14), w)
                              for w in ([d['name']], d['name'].split()))
            shapes += (f'<polygon class="layer-map__district" style="--district:{COLORS[i % len(COLORS)]}" '
                       f'points="{" ".join(f"{px:g},{py:g}" for px, py in d["points"])}"/>')
            lines = ' '.join(f'<tspan x="{x:.1f}" y="{y + (n - (len(words) - 1) / 2) * font:.1f}">{escape(w)}</tspan>' for n, w in enumerate(words))
            names += f'<text class="layer-map__district-name" font-size="{font:.1f}" stroke-width="{font / 5:.1f}">{lines}</text>'
    return shapes + names
