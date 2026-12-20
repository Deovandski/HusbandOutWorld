"""Fauna, Flora and Beasts on the Interactive World Map (issue #445): where each creature and plant of the World Lore
lives, and the land regions (Forests, Highlands, Lowlands, Open Land, Swamps) under Regions.

One source: content/habitats.json (its "_about" explains every field). A water region is named there as "water:<id>"
and drawn from content/water-regions.json, never copied. Each entry's Habitat line is read from the World Lore
(Legacy/Behind The Scenes/World Lore/Fauna.md, Flora.md, Beasts.md) at every build, so the dialog quotes it as written;
that line is Behind The Scenes, so it sits in a Behind The Scenes block. Every area is defined once (in <defs>) and each
entry draws it with <use>, so the page stays small.

build() returns the pieces world_map.build() puts on the page.
"""
import os
import re

GROUP_COLOR = {'Fauna': '#f0b44c', 'Flora': '#6fd27e', 'Beasts': '#ef6f6f'}
REGIONS = [('forests', 'Forests'), ('highlands', 'Highlands'), ('lowlands', 'Lowlands'), ('open-land', 'Open Land'), ('swamps', 'Swamps')]
EDGE = {'whiteland': 'Whiteland', 'woodland': 'Woodland', 'sunland': 'Sunland', 'newland': 'Newland'}
DOCS = ('Fauna', 'Flora', 'Beasts')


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


def build(hab, water, size, lore, esc, more, words, lore_dir):
    W, H = size
    ww, wh = water['size']
    wreg = {r['id']: r for r in water['regions']}
    areas = {a['id']: a for a in hab['areas']}
    lines = habitat_lines(lore_dir)

    def area_name(aid):
        if aid.startswith('water:'):
            return wreg[aid[6:]]['name']
        return areas[aid]['name']

    def d_path(shapes):
        return ''.join('M' + ' '.join(f'{x},{y}' for x, y in ring) + 'Z' for ring in shapes)

    used = {a for e in hab['entries'] for a in e['main'] + e['also']} | {a['id'] for a in hab['areas'] if a.get('region')}
    defs = ''
    for aid in sorted(used):
        if aid.startswith('water:'):
            r = wreg[aid[6:]]
            defs += (f'<path id="hab-{esc(aid.replace(":", "-"))}" transform="scale({W / ww:g},{H / wh:g})" vector-effect="non-scaling-stroke" '
                     f'd="{d_path(r["shapes"])}"/>')
        else:
            defs += f'<path id="hab-{esc(aid)}" vector-effect="non-scaling-stroke" d="{d_path(areas[aid]["shapes"])}"/>'
    use = lambda aid, cls, color: f'<use href="#hab-{esc(aid.replace(":", "-"))}" class="{cls}" style="--life:{color}"/>'

    def spot(aid):   # a point inside an area, for the dialog's close-up
        if aid.startswith('water:'):
            r = wreg[aid[6:]]
            return r['label'][0] * W / ww, r['label'][1] * H / wh
        a = areas[aid]
        if a.get('label'):
            return a['label']
        ring = max(a['shapes'], key=len)
        return sum(x for x, _ in ring) / len(ring), sum(y for _, y in ring) / len(ring)

    life_svg, panels, style, rows, items, keys, md = '', {}, [], [], [], '', ['## Fauna, Flora and Beasts', '', words['life_note'], '']
    order = ['Fauna', 'Flora', 'Beasts']
    last = None
    for e in sorted(hab['entries'], key=lambda e: (order.index(e['group']), e['category'], e['name'].lower())):
        s, color = slug(e['name']), GROUP_COLOR[e['group']]
        pid = f'life-{s}'
        x, y = spot(e['main'][0])
        g = ''.join(use(a, 'layer-map__life layer-map__life--also', color) for a in e['also'])
        g += ''.join(use(a, 'layer-map__life layer-map__life--main', color) for a in e['main'])
        life_svg += f'<g data-life="{esc(s)}" data-open="{pid}" data-x="{x:.0f}" data-y="{y:.0f}">{g}</g>'
        style.append(f'.layer-map.life-{s} g[data-life="{s}"]{{display:inline}}.layer-map.life-{s} [data-life-key="{s}"]{{display:block}}')
        for k in e.get('edge', []):
            style.append(f'.layer-map.life-{s}:not(.hide-life) .layer-map__pin[data-open="{k}"]{{outline:3px solid {color};outline-offset:2px}}')
        head = f'{e["group"]} · {e["category"]}'
        if head != last:
            items.append({'heading': head})
            last = head
        items.append({'class': f'life-{s}', 'title': e['name'], 'on': not rows})
        tags = ''.join(f'<li>{esc(t)}</li>' for t in e['tags'])
        facts = f'<div><dt>{esc(words["lives"])}</dt><dd>{esc(", ".join(area_name(a) for a in e["main"]))}</dd></div>'
        if e['also']:
            facts += f'<div><dt>{esc(words["also"])}</dt><dd>{esc(", ".join(area_name(a) for a in e["also"]))}</dd></div>'
        if e.get('edge'):
            facts += f'<div><dt>{esc(words["edge"])}</dt><dd>{esc(", ".join(EDGE.get(k, k) for k in e["edge"]))}</dd></div>'
        title = e.get('lore', e['name'])
        line = lines.get(title, '')
        quote = (f'<div class="layer bts"><p class="bts-label">Behind the Scenes</p><p><b>{esc(words["habitat"])}</b> '
                 f'{esc(line)}</p></div>') if line else ''
        link = lore.entry(title, 'life')
        panels[pid] = (f'<h3>{esc(e["name"])}</h3><p class="layer-map__kind">{esc(head)}</p><ul class="layer-map__pills">{tags}</ul>'
                       f'<dl class="layer-map__facts">{facts}</dl>{quote}' + more(link))
        keys += (f'<div class="layer-map__life-key" data-life-key="{esc(s)}"><span class="layer-map__swatch" style="--band:{color}"></span>'
                 f'<b>{esc(e["name"])}</b> <span class="layer-map__life-tags">{esc(" · ".join(e["tags"]))}</span> '
                 f'<button type="button" class="layer-map__key-btn" data-open="{pid}">{esc(words["about"])}</button></div>')
        rows.append((pid, e['name']))
        md.append(f'- **{e["name"]}** ({head}; {", ".join(e["tags"])}): lives in {", ".join(area_name(a) for a in e["main"])}'
                  + (f'; also found in {", ".join(area_name(a) for a in e["also"])}' if e['also'] else '') + '.')
    md.append('')

    # ---- the land regions, like the water regions: every area coloured and named; a press lists what lives there
    region_svg, region_rows = {}, {}
    for kid, title in REGIONS:
        g, labels, rws = '', '', []
        md += [f'## {title}', '']
        for a in sorted((a for a in hab['areas'] if a.get('region') == kid), key=lambda a: a['name'].lower()):
            pid = f'land-{a["id"]}'
            lx, ly = a['label']
            g += (f'<use href="#hab-{esc(a["id"])}" class="layer-map__land" data-open="{pid}" data-x="{lx}" data-y="{ly}" style="--land:{a["color"]}"/>')
            labels += f'<text class="layer-map__land-label" data-open="{pid}" x="{lx}" y="{ly}" text-anchor="middle">{esc(a["name"])}</text>'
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
        region_svg[kid] = g + labels
        region_rows[kid] = rws
    return {'defs': defs, 'life': life_svg, 'regions': region_svg, 'panels': panels, 'style': ''.join(style), 'keys': keys,
            'items': items, 'rows': rows, 'region_rows': region_rows, 'md': md}
