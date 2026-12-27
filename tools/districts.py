"""The districts of the kingdoms (Deovandski, 2026-12-26; World Lore Q&A › World Map, M38 and M39).

A district is a part of a city with a name of its own: those of Sanbi, Forway, Tolerideme and Freeish, Gandew's three levels, and Waterfall's upper and lower city. Their borders are drawn in
Vraki Atlas and arrive with the city views: the items of the kind "district" or "level" in "districts" of
content/city-views/layouts/<city>.json, in the world map's own pixels. Nothing is written here: tools/world_map.py
lists them on the city's card, and the map has a "Districts" layer of its own. One marked "proposed" waits for Deovandski in the Atlas, so it
isn't shown here: the website never shows a name he hasn't given or approved.
"""
import json, os

from gates import LAYOUTS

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
