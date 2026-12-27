"""The Interactive World Map page (/lore/map/, issues #171 and #176).

The map and the trip planner on it are Vraki Atlas's (content/shared-map/, tools/shared_map.py; how the page puts them there
is tools/map_page.py). This file makes what stands under them: a card for everything on the map, with what the World Lore and
the map's data know about it and the link to its entry. Every point is public; when its entry is only in Behind The Scenes,
the card says so before the link.

Everything comes from one file, content/world-map.json (its "_about" explains every field), plus the water regions it names
(content/water-regions.json), where creatures and plants live (content/habitats.json, tools/habitats.py) and the zones that
hold every border (content/zones.json, tools/zones.py). All of them are copies of Vraki Atlas's (its world/ folder,
tools/atlas_data.py), never edited here. The build also publishes them at /data/ for the games and the Vraki West March
campaign, with the borders filled in.

Pictures: the Legacy maps are never changed. A card's close-up is the map without names, moved and enlarged. Sanbi's card
also has the city from above, Vraki Atlas's picture (content/city-views/), marked as a draft while it is one. It took the
place of the older Sanbi City Map there (Deovandski, 2026-12-27, choosing "Show the Atlas's town picture instead").

Called from tools/build.py: world_map.build(builder, build_module).
"""
import hashlib, html, json, os, re, shutil
from urllib.parse import quote

from PIL import Image

import districts as city_districts, zones

Image.MAX_IMAGE_PIXELS = None
VERSION = 'wm1'  # bump to re-make the pictures

CITY_WORDS = {'title': 'City map', 'draft': 'The city from above, in Vraki Atlas. This is a draft, drawn by code an AI wrote from the author\'s sketches, and it can still change.'}


def esc(s):
    return html.escape(str(s), quote=True)


# The dialog's danger boxes (#470): Hash's five bands (1 Most … 5 Rarest) on the three boxes, 1 green, 2 yellow, 3 red,
# like bandits and nature. Band 1 is the most Hash, so bands 1 and 2 are red, 3 yellow, 4 and 5 green.
BAND_BOX = {1: 3, 2: 3, 3: 2, 4: 1, 5: 1}
KIND = {'city': 'City', 'village': 'Village', 'poi': 'Point of interest', 'landmark': 'Landmark'}


# --------------------------------------------------------------------------- addresses in full, for other sites

def absolute(markup, base):
    """The same markup with every address that starts at this site's root ("/media/…", "/lore/…") written in full, so it
    works on any site. Covers src, href, data-full and each address in a srcset."""
    markup = re.sub(r'\b(src|href|data-full)="/(?!/)', lambda x: f'{x.group(1)}="{base}/', markup)
    return re.sub(r'\bsrcset="([^"]*)"', lambda x: 'srcset="' + ', '.join(
        (base + u if u.startswith('/') and not u.startswith('//') else u) for u in (s.strip() for s in x.group(1).split(','))) + '"', markup)


# --------------------------------------------------------------------------- pictures

def _pictures(b, m, data):
    """Web copies of the Legacy map without names, for the cards' close-ups and The Writers' Room. Cached by its size."""
    plain = os.path.join(m.ROOT, data['pictures']['plain'])
    if not os.path.exists(plain):
        return None
    key = hashlib.sha1(f'{VERSION}:{os.path.getsize(plain)}'.encode()).hexdigest()[:12]
    out = {'plain': f'/media/world-map-{key}.webp', 'plain_s': f'/media/world-map-{key}-s.webp'}
    c = lambda u: os.path.join(b.media.cache, os.path.basename(u))
    if not all(os.path.exists(c(u)) for u in out.values()):
        p = Image.open(plain).convert('RGB')
        p.save(c(out['plain']), 'WEBP', quality=84, method=4)
        p.thumbnail((1200, 1200), Image.LANCZOS)
        p.save(c(out['plain_s']), 'WEBP', quality=82, method=4)
    for u in out.values():
        shutil.copyfile(c(u), os.path.join(b.out, 'media', os.path.basename(u)))
    out['w'], out['h'] = Image.open(plain).size
    return out


def _city_picture(b, m, city):
    """Vraki Atlas's picture of a city from above (content/city-views/, a copy): {'src', 'w', 'h', 'draft'}, or None. Its
    dots are made three times as big, sharp, so that it fills the photo viewer."""
    view = os.path.join(m.CONTENT, 'city-views', f'{city}.json')
    if not os.path.exists(view):
        return None
    it = json.load(open(view, encoding='utf-8'))
    src = os.path.join(m.CONTENT, 'city-views', it['pictures']['pixel']['file'])
    with open(src, 'rb') as f:
        key = hashlib.sha1(VERSION.encode() + f.read()).hexdigest()[:12]
    im = Image.open(src).convert('RGB')
    out = {'src': f'/media/city-{city}-{key}.webp', 'w': im.width * 3, 'h': im.height * 3, 'draft': it.get('status') != 'official'}
    kept = os.path.join(b.media.cache, os.path.basename(out['src']))
    if not os.path.exists(kept):
        im.resize((out['w'], out['h']), Image.NEAREST).save(kept, 'WEBP', lossless=True, method=6)
    shutil.copyfile(kept, os.path.join(b.out, 'media', os.path.basename(kept)))
    return out


def city_map_html(pic, alt):
    """The city's picture on its card, which opens in the photo viewer; under it, that it is a draft while it is one."""
    if not pic:
        return ''
    note = f'<p class="layer-map__caption">{esc(CITY_WORDS["draft"])}</p>' if pic['draft'] else ''
    return (f'<h4>{esc(CITY_WORDS["title"])}</h4><a class="img-link map-card__city" href="{pic["src"]}" data-full="{pic["src"]}">'
            f'<img src="{pic["src"]}" alt="{esc(alt)}" width="{pic["w"]}" height="{pic["h"]}" loading="lazy" decoding="async"></a>{note}')


# --------------------------------------------------------------------------- lore links

class Lore:
    """Finds the World Lore entry a place on the map points at, and whether that entry is only in Behind The Scenes."""
    ORDER = {'city': ('Cities', 'Kingdoms', 'Lands', 'Villages'), 'village': ('Villages', 'Lands', 'Cities'),
             'poi': ('Lands', 'Cities', 'Villages'), 'faction': ('Factions', 'Villages'), 'life': ('Fauna', 'Flora', 'Beasts')}

    def __init__(self, b, m):
        self.m = m
        self.pages = {p.url: p for p in b.pages if p.url.startswith('/lore/')}
        self.items = {}
        for p in self.pages.values():
            for s in p.search:
                if not s.get('sub'):
                    self.items.setdefault(m.norm(s['t']), []).append(s)
        self._sections = {}
        self.differ = []   # (city, number, the map's name, the World Lore's name)

    def entry(self, name, kind):
        found = self.items.get(self.m.norm(name), [])
        order = self.ORDER.get(kind, ())
        found = sorted((s for s in found if s['s'] in order), key=lambda s: order.index(s['s']))
        if not found:
            return None
        s = found[0]
        return {'url': s['u'], 'label': f'{s["s"]} › {s["t"]}', 'bts': bool(s.get('b'))}

    def by_url(self, url, name=''):
        """A link the map file names itself ("lore"): the entry's label, and public only when the page's public text names it."""
        page_url, _, anchor = url.partition('#')
        p = self.pages.get(page_url)
        if not p:
            return None
        for s in p.search:
            if s['u'] == url:
                return {'url': url, 'label': f'{s["s"]} › {s["t"]}', 'bts': bool(s.get('b'))}
        parent = next((s for s in p.search if s['u'] == page_url + '#' + anchor.split('--')[0]), None)
        public = bool(name) and self.m.norm(name) in self.m.norm(p.md_public)
        return {'url': url, 'label': f'{parent["s"]} › {parent["t"]}' if parent else p.title, 'bts': not public}

    def _chunks(self, url):
        """[(anchor, text)] for an entry: its own text, then each sub-heading's."""
        if url not in self._sections:
            page_url, _, anchor = url.partition('#')
            p = self.pages.get(page_url)
            chunks = []
            if p:
                sec = re.search(rf'<section class="entry[^"]*" id="{re.escape(anchor)}">(.*?)</section>', p.html, re.S)
                if sec:
                    parts = re.split(r'<h[3-6][^>]*\bid="([^"]+)"[^>]*>', sec.group(1))
                    chunks.append((anchor, parts[0]))
                    chunks += [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]
            self._sections[url] = (p, [(a, self.m.norm(re.sub(r'<[^>]+>', ' ', t)), re.sub(r'<[^>]+>', ' ', t)) for a, t in chunks])
        return self._sections[url]

    def inside(self, name, city_entry, city_name, number=None):
        """A landmark: the part of its city's entry that names it. When the map and the World Lore spell it differently,
        the number on the city map ("#4") finds it, and the difference is kept in self.differ for the author."""
        if not city_entry:
            return None
        p, chunks = self._chunks(city_entry['url'])
        short = re.sub(rf'^(the\s+)?{re.escape(city_name)}\s+', '', name, flags=re.I)
        names = {name, short, re.sub(r'^the\s+', '', name, flags=re.I)}
        keys = [k for k in (self.m.norm(n) for n in names) if len(k) > 4]
        base = city_entry['url'].split('#')[0]
        for anchor, text, _ in chunks[1:] + chunks[:1]:
            if any(k in text for k in keys):
                public = p is not None and any(k in self.m.norm(p.md_public) for k in keys)
                return {'url': base + '#' + anchor, 'bts': not public}
        if number:
            for anchor, _, raw in chunks[1:] + chunks[:1]:
                for mt in re.finditer(rf'([^.:;()\n]{{3,60}}?)\s*\(#\s*{re.escape(number)}\)', raw):
                    theirs = mt.group(1).strip()
                    if self.m.name_score(theirs, short) >= 0.5 or set(self.m.norm(x) for x in theirs.split() if len(x) > 3) & set(self.m.norm(x) for x in short.split() if len(x) > 3):
                        self.differ.append((city_name, number, name, theirs))
                        return {'url': base + '#' + anchor, 'bts': not (p is not None and self.m.norm(theirs) in self.m.norm(p.md_public))}
        return None


# --------------------------------------------------------------------------- the page

def _more(link, words_more, words_bts):
    """The link to a point's World Lore entry, with the warning when the entry is only in Behind The Scenes."""
    if not link:
        return ''
    if link['bts']:
        page, _, anchor = link['url'].partition('#')
        return (f'<p class="layer-map__warn">{esc(words_bts)}</p>'
                f'<p><a class="layer-map__more" href="{page}?mode=bts#{anchor}">{esc(words_more)}: {esc(link.get("label", ""))}</a></p>')
    return f'<p><a class="layer-map__more" href="{link["url"]}">{esc(words_more)}: {esc(link.get("label", ""))}</a></p>'


def build(b, m):
    path = os.path.join(m.CONTENT, 'world-map.json')
    if not os.path.exists(path):
        return None
    # every border is a zone's (content/zones.json, 2026-12-24): the other files name zones, and expand() gives them shapes
    files = zones.load(m.CONTENT)
    bad = zones.check(*files)
    if bad:
        raise SystemExit('content/zones.json: ' + '; '.join(bad))
    data, water, hab, zfile = zones.expand(*files)
    published = [json.dumps(f, ensure_ascii=False, separators=(',', ':')) for f in (data, water, hab, zfile)]
    W, H = data['size']
    pics = b.map_pics = _pictures(b, m, data)    # The Writers' Room shows the seasons over the same copy
    lore = Lore(b, m)
    T = {'more': 'Read more', 'bts': 'Heads-up: this place\'s notes are only in Behind The Scenes, the author\'s full notes, with spoilers.',
         'pop': 'Population', 'ruins': 'Ruins', 'no_pop': 'None: only ruins are left', 'inside': 'Inside', 'no_notes': 'No notes on the website yet.',
         'zoom': 'The world map, zoomed in on this place.',
         'bts_tag': 'Behind The Scenes',
         'danger': 'Danger', 'faction': 'Faction', 'faction_gone': 'Faction, gone now', 'where': 'Where', 'by': 'by',
         'danger_note': 'How dangerous the land is for travellers, as the author rules it: 1 Low, 2 Watch out, 3 High.',
         'factions_note': 'Where each bandit and black-market faction works. Factions share ground, so their colours overlap; '
                          'hatched ground is a faction\'s old ground. Press an area for the faction.',
         'off_map_kind': 'Off the map', 'band': 'band',
         'lane_to': 'It leads to', 'lane_nature': 'nature past the edge', 'lanes_here': 'Lanes off the map to here', 'districts': 'Districts',
         'hash_note': 'Each zone of the map has one band; a few places and road circles have their own, as the author ruled.',
         'life_note': 'Where each creature and plant of the World Lore lives, as the author rules it: where it lives is solid, where it is also found (fewer, sometimes) is fainter and dashed.',
         'lives': 'Where it lives', 'also': 'Also found', 'edge': 'Past the map\'s edge', 'habitat': 'Habitat, in the World Lore:',
         'lives_here': 'Lives here', 'also_here': 'Also found here', 'drawn': 'Drawn', 'none': 'None',
         'bts_life': 'Heads-up: its notes are only in Behind The Scenes, the author\'s full notes, with spoilers.',
         'drawn_deo': 'By the author.', 'drawn_claude': 'By Claude, corrected by the author.', 'drawn_data': 'From what the map already had: the water regions, the economic regions, the cliffs and mountains.'}
    danger = data.get('danger') or {}
    d_types = danger.get('types', [])
    d_levels = {lv['n']: lv for lv in danger.get('levels', [])}
    w_bands = {x['n']: x for x in water.get('bands', [])}

    def hash_band(kind, key):
        """A city's or road circle's Hash band: its zone's, or its own when the author ruled one (tools/zones.py)."""
        return danger['hash']['bands'][kind].get(str(key))

    def levels(kind, key):
        """{type id: level or band} for a place or a road circle. Stored: bandits and nature; Hash is worked out."""
        if kind == 'places':
            dp = danger['places'][key]
            out = {'bandits': dp.get('bandits'), 'nature': dp.get('nature')}
            out['hash'] = hash_band('places', key)
        else:
            v = danger['circles'][str(key)]
            out = {'bandits': v[0], 'nature': v[1], 'hash': hash_band('circles', key)}
        return out

    def danger_text(lv):
        """'Bandits: 2 Watch out · Hash: band 4 Rare · Nature: 1 Low'."""
        parts = []
        for ty in d_types:
            n = lv.get(ty['id'])
            if n is None:
                continue
            if ty.get('bands'):
                parts.append(f'{ty["title"]}: {T["band"]} {n} {w_bands[n]["name"]}' if n in w_bands else '')
            else:
                parts.append(f'{ty["title"]}: {n} {d_levels[n]["title"]}')
        return ' · '.join(x for x in parts if x)

    def danger_grid(lv):
        """A card's danger (#470, the author's layout): a row per type, Bandits [] [] [], Hash [] [] [], Nature [] [] [],
        boxes green, yellow and red, with an X in the box of the level, and no numbers on screen. Hash's five bands go on
        the three boxes by BAND_BOX. A screen reader hears the type and the level's word ("Bandits: Low", "Hash: Rare")."""
        rows = ''
        for ty in d_types:
            n, band = lv.get(ty['id']), bool(ty.get('bands'))
            box = BAND_BOX.get(n) if band else n
            if box not in (1, 2, 3):
                continue
            words = {b: w['name'] for b, w in w_bands.items()} if band else {k: v['title'] for k, v in d_levels.items()}
            on = lambda v, want: ' is-picked' if v == want else ''
            boxes = ''.join(f'<span class="layer-map__danger-box layer-map__danger-box--{k}{on(k, box)}" data-value="{k}"></span>' for k in (1, 2, 3))
            said = ''.join(f'<span class="layer-map__danger-word{on(k, n)}" data-value="{k}">{esc(w)}</span>' for k, w in words.items())
            rows += (f'<li class="layer-map__danger-row"><span class="layer-map__danger-type">{esc(ty["title"])}</span>'
                     f'<span class="layer-map__danger-boxes" aria-hidden="true">{boxes}</span>'
                     f'<span class="layer-map__danger-said">{said}</span></li>')
        return f'<ul class="layer-map__danger-grid">{rows}</ul>' if rows else ''

    places = data['places']
    by_id = {p['id']: p for p in places}
    # the cities whose card shows them from above: those with a city map of their own in the map file (#219), so far Sanbi
    drawings = {c['city']: _city_picture(b, m, c['city']) for c in data.get('city_maps', [])}
    landmarks = {}
    for p in places:
        if p['kind'] == 'landmark':
            landmarks.setdefault(p['in'], []).append(p)

    panels, lists = {}, []
    parts = city_districts.read()   # the kingdoms' districts, from the city views (World Lore Q&A › World Map, M38)
    md = [f'# {data["title"]}', '', data['blurb'], '']
    links = {}
    for p in places:
        if p['kind'] != 'landmark':
            links[p['id']] = lore.by_url(p['lore'], p['name']) if p.get('lore') else lore.entry(p['name'], p['kind'])

    def xy(p):
        """A place's X/Y beside its name, in small type, the way the author writes it: {x:1760;y:820} (#206)."""
        return f' <small class="layer-map__xy" translate="no">{{x:{p["x"]};y:{p["y"]}}}</small>'

    zw, zh = (data.get('zoom') or {}).get('w', 200), (data.get('zoom') or {}).get('h', 140)

    def zoom(p):
        """A close-up of the map around a place (#206): one picture of the map for all of them, moved and enlarged inside a
        small window. The window is zw x zh of the map's own pixels, centred on the place (pushed back inside the map at
        its edges)."""
        if not pics:
            return ''
        x0 = min(max(p['x'] - zw / 2, 0), W - zw)
        y0 = min(max(p['y'] - zh / 2, 0), H - zh)
        return (f'<div class="layer-map__closeup" style="aspect-ratio:{zw}/{zh}"><img src="{pics["plain"]}" alt="{esc(T["zoom"])}" loading="lazy" decoding="async" '
                f'style="width:{W / zw * 100:.2f}%;left:{-x0 / zw * 100:.2f}%;top:{-y0 / zh * 100:.2f}%"></div>')

    def lane_text(l):
        """A lane off the map, in words; with 'to', the land it leads to and that land's nature, which marks the lane (#471)."""
        text = (f'Off the map from {by_id[l["from"]]["name"]}, {l["heading"]}: {l["circles"]} circles to the edge' if l.get('from')
                else f'A lane {l["heading"]}: {l["circles"]} circles')
        if l.get('to') in by_id:
            n = ((danger.get('off_map') or {}).get(l['to']) or {}).get('nature')
            text += f'. {T["lane_to"]} {by_id[l["to"]]["name"]}' + (f', {T["lane_nature"]}: {d_levels[n]["title"]}' if n in d_levels else '')
        return text
    lanes_to = {}   # each land past the edge: the lanes that lead to it, listed in its dialog (#471)
    for l in data.get('lanes', []):
        if l.get('to'):
            lanes_to.setdefault(l['to'], []).append(lane_text(l))

    for kind, heading in (('city', 'Cities'), ('village', 'Villages'), ('poi', 'Points of interest')):
        rows = []
        md += [f'## {heading}', '']
        for p in sorted((p for p in places if p['kind'] == kind), key=lambda p: m.alpha_key(p['name'])):
            link = links[p['id']]
            facts = f'<div><dt>{esc(T["pop"])}</dt><dd>{p["pop"]:,}</dd></div>' if p.get('pop') else ''
            if p.get('ruins') and not p.get('pop'):   # a city that is only ruins now, with nobody left
                facts = f'<div><dt>{esc(T["pop"])}</dt><dd>{esc(T["no_pop"])}</dd></div>'
            dp = danger.get('places', {}).get(p['id'])
            edge = (danger.get('off_map') or {}).get(p['id']) if p.get('off_map') else None
            if edge and edge.get('nature') in d_levels:   # a land past the edge (#439): its nature level, in its dialog only
                facts += f'<div><dt>{esc(T["danger"])}</dt><dd>{danger_grid({"nature": edge["nature"]})}</dd></div>'
            if dp:   # the Danger types layer (#426): the city's own levels, as boxes (#470)
                facts += f'<div><dt>{esc(T["danger"])}</dt><dd>{danger_grid(levels("places", p["id"]))}</dd></div>'
            inside = ''
            md_line = (f'- **{p["name"]}** (X {p["x"]}, Y {p["y"]})' + (f', population {p["pop"]:,}' if p.get('pop') else '')
                       + ((', ruins' if p.get('pop') else ', ruins, no population') if p.get('ruins') else '')
                       + (f'; danger: {danger_text(levels("places", p["id"]))}' if dp else '')
                       + (f', off the map to the {p["off_map"]}' if p.get('off_map') else '')
                       + (f'; danger: {danger_text({"nature": edge["nature"]})}' if edge and edge.get('nature') in d_levels else ''))
            if link:
                md_line += f'. [{link["label"]}]({link["url"]})' + (' (Behind The Scenes)' if link['bts'] else '')
            md.append(md_line)
            if p['id'] in parts:
                md.append(f'  - {T["districts"]}: {", ".join(d["name"] for d in parts[p["id"]])}')
            marks = sorted(landmarks.get(p['id'], []), key=lambda l: (not l.get('n'), l.get('n', '').zfill(3), m.alpha_key(l['name'])))
            if marks:
                lis, shown = '', set()
                same = {}   # the landmarks that share a line, for the map's links (tools/map_page.py)
                for l in marks:
                    same.setdefault((l.get('n'), l['name']), []).append(f'places/{l["id"]}')
                for l in marks:
                    md.append(f'  - {"#" + l["n"] + " " if l.get("n") else ""}{l["name"]} (X {l["x"]}, Y {l["y"]}'')')
                    if (l.get('n'), l['name']) in shown:   # several buildings under one name (six Crossing Buildings): one line
                        continue
                    shown.add((l.get('n'), l['name']))
                    hit = lore.by_url(l['lore'], l['name']) if l.get('lore') else lore.inside(l['name'], link, p['name'], l.get('n'))
                    num = f'<span class="layer-map__num" translate="no">#{esc(l["n"])}</span> ' if l.get('n') else ''
                    on_map = esc(' '.join(same[(l.get('n'), l['name'])]))
                    if hit:
                        page, _, anchor = hit['url'].partition('#')
                        href = f'{page}?mode=bts#{anchor}' if hit['bts'] else hit['url']
                        tag = f' <span class="layer-map__tag">{esc(T["bts_tag"])}</span>' if hit['bts'] else ''
                        lis += f'<li data-key="{on_map}">{num}<a href="{href}">{esc(l["name"])}</a>{tag}</li>'
                    else:
                        lis += f'<li data-key="{on_map}">{num}{esc(l["name"])}</li>'
                inside = f'<h4>{esc(T["inside"])} {esc(p["name"])}</h4><ul class="layer-map__inside">{lis}</ul>'
            city_map = ''
            if drawings.get(p['id']):
                alt = m.ALT.get(f'content/city-views/pixel/{p["id"]}.png', {}).get('alt') or f'{p["name"]} from above'
                city_map = city_map_html(drawings[p['id']], alt)
                md.append(f'  - {CITY_WORDS["title"]}: ![{alt}]({drawings[p["id"]]["src"]})' + (f' {CITY_WORDS["draft"]}' if drawings[p['id']]['draft'] else ''))
            kind_label = f'{KIND[kind]} · {T["ruins"]}' if p.get('ruins') else KIND[kind]
            if p.get('off_map'):
                kind_label = f'{KIND[kind]} · {T["off_map_kind"]}'
            panels[p['id']] = (f'<h3><span>{esc(p["name"])}</span>{xy(p)}</h3><p class="layer-map__kind">{esc(kind_label)}</p>{zoom(p)}'
                               + (f'<dl class="layer-map__facts">{facts}</dl>' if facts else '') + city_map
                               + (f'<h4>{esc(T["districts"])}</h4><ul class="layer-map__routes">' + ''.join(f'<li>{esc(d["name"])}</li>' for d in parts[p['id']])
                                  + '</ul>' if p['id'] in parts else '') + inside
                               + (f'<h4>{esc(T["lanes_here"])}</h4><ul class="layer-map__routes">'
                                  + ''.join(f'<li>{esc(t)}</li>' for t in lanes_to[p['id']]) + '</ul>' if p['id'] in lanes_to else '')
                               + (_more(link, T['more'], T['bts']) if link else f'<p class="layer-map__none">{esc(T["no_notes"])}</p>'))
            rows.append((p['id'], p['name']))
        md.append('')
        lists.append((heading, rows))

    # ---- roads
    names = {p['id']: p['name'] for p in places}
    route_rows = []
    md += ['## Roads and sea lanes', '', 'Counted in the circles of the Vraki West March travel map.', '']
    for i, r in enumerate(data['routes']):
        rid = f'r{i + 1}'
        road = f'{names[r["from"]]} to {names[r["to"]]}' + (f' {T["by"]} {names[r["via"]]}' if r.get('via') else '')   # a second road (#426)
        text = f'{road}: {r["circles"]} circle' + ('' if r["circles"] == 1 else 's')
        md.append(f'- {text} ({r["look"]})')
        panels[rid] = (f'<h3>{esc(road)}</h3><p class="layer-map__kind">Road or sea lane</p>'
                       f'<dl class="layer-map__facts"><div><dt>Circles</dt><dd>{r["circles"]}</dd></div>'
                       f'<div><dt>On the map</dt><dd>{esc(r["look"])}</dd></div></dl>')
        route_rows.append((rid, f'{road} ({r["circles"]})'))
    md += [f'- {lane_text(l)}' for l in data.get('lanes', [])] + ['']

    # ---- water regions and economic regions
    bands = {x['n']: x for x in water.get('bands', [])}
    groups = {g['id']: g for g in water['groups']}

    water_rows = []
    md += ['## Water regions', '']
    if water.get('status') != 'approved' and water.get('note'):
        md += [f'*{water["note"]}*', '']
    for r in water['regions']:
        band = bands.get(r.get('band'))
        pid = f'w-{r["id"]}'
        pills = f'<li>{esc(groups[r["group"]]["label"])}</li><li>Name: {esc(r["origin"])}</li>' + (
            f'<li>{esc(water.get("band_label", "Band"))} {band["n"]}: {esc(band["name"])}</li>' if band else '')
        facts = f'<div><dt>Where</dt><dd>{esc(r["where"])}</dd></div><div><dt>Known from the lore</dt><dd>{esc(r["lore"])}</dd></div>'
        if r.get('band_note'):
            facts += f'<div><dt>{esc(water.get("band_label", "Band"))}</dt><dd>{esc(r["band_note"])}</dd></div>'
        note = f'<p class="layer-map__warn layer-map__warn--soft">{esc(water["note"])}</p>' if water.get('status') != 'approved' and water.get('note') else ''
        panels[pid] = (f'<h3><span class="layer-map__code" translate="no">{esc(r["id"])}</span> {esc(r["name"])}</h3>'
                       f'<p class="layer-map__kind">Water region</p><ul class="layer-map__pills">{pills}</ul>'
                       f'<dl class="layer-map__facts">{facts}</dl>{note}')
        water_rows.append((pid, f'{r["id"]} {r["name"]}'))
        md.append(f'- **{r["id"]} {r["name"]}** ({groups[r["group"]]["label"].lower()}; name: {r["origin"]}). {r["where"]} {r["lore"]}'
                  + (f' {water.get("band_label", "Band")} {band["n"]}: {band["name"]}.' if band else ''))
    md.append('')
    eco_rows = []
    eco_link = next((s for p in lore.pages.values() for s in p.search if m.norm(s['t']).startswith('economicalregion') or m.norm(s['t']).startswith('economicregion')), None)
    md += ['## Economic regions', '']
    for e in data.get('economy', []):
        pid = f'e-{e["id"]}'
        link = {'url': eco_link['u'], 'label': f'{eco_link["s"]} › {eco_link["t"]}', 'bts': bool(eco_link.get('b'))} if eco_link else None
        panels[pid] = (f'<h3>{esc(e["name"])}</h3><p class="layer-map__kind">Economic region</p>'
                       '<p>As outlined on the author\'s tracking map. The regions overlap around Forway.</p>' + _more(link, T['more'], T['bts']))
        eco_rows.append((pid, e['name']))
        md.append(f'- {e["name"]}')
    md.append('')
    # ---- factions (#426): where each bandit and black-market faction works, A to Z as in the map file
    fac_rows = []
    if data.get('factions'):
        md += ['## Factions', '', T['factions_note'], '']
    for f in data.get('factions', []):
        pid = f'f-{f["id"]}'
        base = re.sub(r'\s*\([^)]*\)', '', f['name'])   # "Beer Balls (and alike)" is the Beer Balls entry
        link = lore.entry(f['name'], 'faction') or lore.entry(f.get('lore', base).split(' › ')[-1], 'faction')
        kind = T['faction_gone'] if f.get('gone') else T['faction']
        panels[pid] = (f'<h3>{esc(f["name"])}</h3><p class="layer-map__kind">{esc(kind)}</p>'
                       f'<dl class="layer-map__facts"><div><dt>{esc(T["where"])}</dt><dd>{esc(f["where"])}</dd></div></dl>' + _more(link, T['more'], T['bts']))
        fac_rows.append((pid, f['name']))
        md.append(f'- **{f["name"]}**: {f["where"]}.' + (f' [{link["label"]}]({link["url"]})' + (' (Behind The Scenes)' if link['bts'] else '') if link else ''))
    if data.get('factions'):
        md.append('')
    # ---- Fauna, Flora and Beasts and the land regions (#445)
    habs = None
    if hab:
        import habitats
        habs = habitats.build(hab, water, lore, esc, lambda link: _more(link, T['more'], T['bts_life']), T,
                              os.path.join(m.ROOT, 'Legacy', 'Behind The Scenes', 'World Lore'))
        panels.update(habs['panels'])
        md += habs['md']
    # ---- danger types (#426): the levels of every road circle and city
    circ_lv = {int(cid): levels('circles', cid) for cid in danger.get('circles', {})}
    place_lv = {pid: levels('places', pid) for pid in danger.get('places', {}) if pid in by_id}
    if danger:
        md += ['## Danger types', '', T['danger_note'], '']
        for pid in sorted(place_lv, key=lambda k: m.alpha_key(by_id[k]['name'])):
            md.append(f'- {by_id[pid]["name"]}: {danger_text(place_lv[pid])}')
        md += ['', 'Each road circle has its own levels: its zone\'s (`/data/zones.json`), or its own where the author ruled one. All of them '
               'are in `/data/world-map.json` (`danger`).', '']
    sc = data.get('scale', {})
    lists += [('Roads and sea lanes', route_rows), ('Water regions', water_rows), ('Economic regions', eco_rows)]
    if fac_rows:
        lists.append(('Factions', fac_rows))
    if habs:
        lists.append(('Fauna, Flora and Beasts', habs['rows']))
        for kid, title in habitats.REGIONS:
            lists.append((title, habs['region_rows'][kid]))
    key = ''.join(f'<li><span class="layer-map__swatch" style="--band:{x["color"]}"></span>{esc(water.get("band_label", "Band"))} {x["n"]}: {esc(x["name"])}</li>'
                  for x in water.get('bands', []))
    scale = (f'<p class="layer-map__scale">Scale, from the author\'s tracking map: one grid square is <span translate="no">{esc(sc.get("grid", ""))}</span> '
             f'(<span translate="no">{esc(sc.get("grid_area", ""))}</span>, <span translate="no">{esc(sc.get("grid_pop", ""))}</span>), so the whole map is about '
             f'{W * sc["km_per_px"]:,.0f} by {H * sc["km_per_px"]:,.0f} Km. {esc(sc.get("note", ""))}</p>') if sc.get('km_per_px') else ''

    import travel   # /data/travel.json (#519)
    travel.build(b, m, data, {'circles': circ_lv, 'places': place_lv} if danger.get('circles') else {})

    # What the page shows: the shared map and trip planner of Vraki Atlas, and everything above as cards under it.
    import map_page
    import shared_map
    shared_map.publish(b.out)
    key_list = ''
    if d_levels:
        key_list += ('<ul class="layer-map__key">' + ''.join(f'<li><span class="layer-map__swatch" style="--band:{lv["color"]}"></span>{lv["n"]} {esc(lv["title"])}</li>'
                     for lv in d_levels.values()) + f'</ul><p class="layer-map__caption">{esc(T["danger_note"])}</p>')
        if key:
            key_list += f'<ul class="layer-map__key">{key}</ul><p class="layer-map__caption">{esc((water.get("bands_note", "") + " " + T["hash_note"]).strip())}</p>'
    travel_note = (f'<p class="map-note">To travel, count the circles between two places. The rules are the Vraki West March campaign\'s: '
                   f'<a href="{esc(m.CFG["dnd_url"])}">Travel by Circles</a>.</p>')
    body = map_page.build('world', data['title'], lists, panels, {f'r{i + 1}': r['ids'] for i, r in enumerate(data['routes']) if r['ids']},
                          {'Factions': T['factions_note'], 'Fauna, Flora and Beasts': T['life_note']}, key_list,
                          '/lore/economy/?mode=bts#cat-travel')

    p = m.Page('/lore/map/', data['title'], 'World Lore', desc=data['blurb'])
    src_note = (f'<p class="src">Points, roads and regions: <a href="{m.GH_BLOB}{quote("content/world-map.json")}" translate="no">content/world-map.json</a> and '
                f'<a href="{m.GH_BLOB}{quote("content/" + data["water"])}" translate="no">content/{esc(data["water"])}</a>, with the borders in <a href="{m.GH_BLOB}content/zones.json" translate="no">content/zones.json</a>, drawn over '
                + ' and '.join(f'<a href="{m.GH_BLOB}{quote(data["pictures"][k])}" translate="no">{esc(os.path.basename(data["pictures"][k]))}</a>' for k in ('plain', 'names'))
                + '. The same data for other projects: <a href="/data/world-map.json" translate="no">/data/world-map.json</a>. '
                '<a href="/about/ai-disclosure/">AI disclosure</a></p>')
    p.html = f'<p class="lead">{esc(data["blurb"])}</p>{body}{travel_note}{scale}{src_note}'
    p.md_public = '\n'.join(md)
    p.extra_css = ['/css/world-map.css']
    p.extra_js = ['/js/world-map.js']
    p.sources = [data['pictures']['plain'], data['pictures']['names']]
    p.card = data['blurb']
    p.body_class = 'page-map'
    p.search.append({'t': data['title'], 'u': '/lore/map/', 's': 'World Lore', 'x': data['blurb'], 'b': False})
    for r in water['regions']:
        p.search.append({'t': r['name'], 'u': f'/lore/map/#w-{r["id"]}', 's': data['title'], 'x': f'{r["where"]} {r["lore"]}', 'b': False})
    os.makedirs(os.path.join(b.out, 'data'), exist_ok=True)
    # published with every zone name turned back into shapes and lists, so other projects need nothing but these files
    for name, text in zip(('world-map.json', data['water'], 'habitats.json', 'zones.json'), published):
        with open(os.path.join(b.out, 'data', name), 'w', encoding='utf-8') as f:
            f.write(text + '\n')
    map_page.share(b.out, m.CFG['base_url'], body, [(l['code'], m.i18n.load_meta(l['code']), m.i18n.load_store(l['code'])) for l in m.i18n.languages(m.CFG)])
    b.add(p)
    b.world_map = True    # the World Lore page then links to it (tools/build.py)
    if os.environ.get('WORLD_MAP_REPORT'):
        for row in lore.differ:
            print('world map: name differs', row)
    return p
