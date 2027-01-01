"""Fauna, Flora and Beasts on the Interactive World Map (issue #445): a card for each creature and plant of the World Lore,
with where it lives, and one for each land region (Forests, Highlands, Lowlands, Open Land, Swamps), with who lives there.

One source: content/habitats.json (its "_about" explains every field). A water region is named there as "water:<id>",
and its name comes from content/water-regions.json. Each entry's Habitat line is read from the World Lore
(Legacy/Behind The Scenes/World Lore/Fauna.md, Flora.md, Beasts.md) at every build, so the card quotes it as written;
that line is Behind The Scenes, so it sits in a Behind The Scenes block. The map draws the areas itself.

build() returns the pieces world_map.build() puts on the page.
"""
import os
import re

REGIONS = [('forests', 'Forests'), ('highlands', 'Highlands'), ('lowlands', 'Lowlands'), ('open-land', 'Open Land'), ('swamps', 'Swamps')]
EDGE = {'whiteland': 'Whiteland', 'woodland': 'Woodland', 'sunland': 'Sunland', 'newland': 'Newland'}
DOCS = ('Fauna', 'Flora', 'Beasts')


# A water region with a village's name. The website keeps one translation for each English text, so the water's name on its
# own carries a mark that nobody sees, and gets a translation of its own ("Ganyrami Bay (water)" in Vraki Atlas's glossaries).
ALSO_A_VILLAGE = {'Ganyrami Bay'}


def water_name(name, esc):
    """The HTML of a water region's name."""
    return esc(name) + ('<!--the water, not the village-->' if name in ALSO_A_VILLAGE else '')


def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def habitat_lines(lore_dir):
    """{entry title: the text of its Habitat bullet} from the World Lore's Fauna, Flora and Beasts docs."""
    out = {}
    for doc in DOCS:
        p = os.path.join(lore_dir, doc + '.md')
        if not os.path.exists(p):
            continue
        title, inside, lines = None, False, []
        for ln in open(p, encoding='utf-8').read().split('\n'):
            mt = re.match(r'^# \*\*(.+?)\*\*\s*$', ln)
            if mt:
                if title and lines:
                    out.setdefault(title, ' '.join(lines))
                title, inside, lines = mt.group(1).replace('\\', ''), False, []
                continue
            if re.match(r'^\* \*\*Habitat\*\*', ln):
                inside = True
                continue
            if inside:
                if re.match(r'^\* ', ln) or ln.startswith('#'):
                    inside = False
                    continue
                s = ln.strip()
                if s.startswith('*'):
                    s = re.sub(r'\s*\(See World Lore Q&A[^)]*\)', '', s.lstrip('* ')).replace('\\', '').strip()
                    s = re.sub(r'!\[\]\[[^\]]*\]', '', s).strip()
                    if s:
                        lines.append(s)
        if title and lines:
            out.setdefault(title, ' '.join(lines))
    return out


def build(hab, water, lore, esc, more, words, lore_dir):
    wreg = {r['id']: r for r in water['regions']}
    areas = {a['id']: a for a in hab['areas']}
    lines = habitat_lines(lore_dir)

    def area_name(aid):
        if aid.startswith('water:'):
            return wreg[aid[6:]]['name']
        return areas[aid]['name']

    panels, rows, md = {}, [], ['## Fauna, Flora and Beasts', '', words['life_note'], '']
    order = ['Fauna', 'Flora', 'Beasts']
    for e in sorted(hab['entries'], key=lambda e: (order.index(e['group']), e['category'], e['name'].lower())):
        pid = f'life-{slug(e["name"])}'
        head = f'{e["group"]} · {e["category"]}'
        tags = ''.join(f'<li>{water_name(t, esc)}</li>' for t in e['tags'])
        facts = f'<div><dt>{esc(words["lives"])}</dt><dd>{water_name(", ".join(area_name(a) for a in e["main"]), esc)}</dd></div>'
        if e['also']:
            facts += f'<div><dt>{esc(words["also"])}</dt><dd>{water_name(", ".join(area_name(a) for a in e["also"]), esc)}</dd></div>'
        if e.get('edge'):
            facts += f'<div><dt>{esc(words["edge"])}</dt><dd>{esc(", ".join(EDGE.get(k, k) for k in e["edge"]))}</dd></div>'
        title = e.get('lore', e['name'])
        line = lines.get(title, '')
        quote = (f'<div class="layer bts"><p class="bts-label">Behind the Scenes</p><p><b>{esc(words["habitat"])}</b> '
                 f'{esc(line)}</p></div>') if line else ''
        link = lore.entry(title, 'life')
        panels[pid] = (f'<h3>{esc(e["name"])}</h3><p class="layer-map__kind">{esc(head)}</p><ul class="layer-map__pills">{tags}</ul>'
                       f'<dl class="layer-map__facts">{facts}</dl>{quote}' + more(link))
        rows.append((pid, e['name']))
        md.append(f'- **{e["name"]}** ({head}; {", ".join(e["tags"])}): lives in {", ".join(area_name(a) for a in e["main"])}'
                  + (f'; also found in {", ".join(area_name(a) for a in e["also"])}' if e['also'] else '') + '.')
    md.append('')

    # ---- the land regions: who lives in each
    region_rows = {}
    for kid, title in REGIONS:
        rws = []
        md += [f'## {title}', '']
        for a in sorted((a for a in hab['areas'] if a.get('region') == kid), key=lambda a: a['name'].lower()):
            pid = f'land-{a["id"]}'
            here = [e for e in hab['entries'] if a['id'] in e['main'] or a['tag'] in e['tags']]
            also = [e for e in hab['entries'] if a['id'] in e['also'] and e not in here]
            names = lambda es: ', '.join(sorted({x['name'] for x in es}, key=str.lower)) or words['none']
            drawn = {'Deovandski': words['drawn_deo'], 'Claude': words['drawn_claude']}.get(a.get('drawn'), words['drawn_data'])
            panels[pid] = (f'<h3>{esc(a["name"])}</h3><p class="layer-map__kind">{esc(title)}</p>'
                           f'<dl class="layer-map__facts"><div><dt>{esc(words["lives_here"])}</dt><dd>{esc(names(here))}</dd></div>'
                           f'<div><dt>{esc(words["also_here"])}</dt><dd>{esc(names(also))}</dd></div>'
                           f'<div><dt>{esc(words["drawn"])}</dt><dd>{esc(drawn)}</dd></div></dl>')
            rws.append((pid, a['name']))
            md.append(f'- **{a["name"]}**: {names(here)}' + (f'; also found: {names(also)}' if also else '') + '.')
        md.append('')
        region_rows[kid] = rws
    return {'panels': panels, 'rows': rows, 'region_rows': region_rows, 'md': md}
