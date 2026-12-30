"""The Badge Maker (/badge-maker/): readers make their own Forway badge and save it (Deovandski, 2026-12-26: "build the
system for people to create their own badge. New Page. Allow export in multiple format etc.").

One source for everything: the words, ranks and book badges are content/badge-maker.json; the pictures and the letters'
outlines are content/badge-maker/, cut from the illustrators' badges by tools/badge_art.py; the places are the world map's
(content/world-map.json); the guilds are the public characters' (tools/families.py). The build publishes the pictures at
/data/badge-maker/.

The Playground has the same badge maker in a FastTab (Deovandski, 2026-12-26: "on the playground, you need to actually
make it a fast tab"): badge() gives both pages the same data, and src/components/BadgeMaker.astro draws it (script
site/js/badge-maker.js, which explains it, and styles site/css/badge-maker.css). That component doesn't need the rest of this
site.
"""
import hashlib, html, json, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'content', 'badge-maker')
URL = '/badge-maker/'
DATA = '/data/badge-maker/'
T = json.load(open(os.path.join(ROOT, 'content', 'badge-maker.json'), encoding='utf-8'))
esc = lambda s: html.escape(str(s), quote=True)


def link_html():
    return f'<p class="play-link"><a href="{URL}">▶ {esc(T["lore"]["link"])}</a></p>'


def with_link(section, url):
    """A World Lore entry's HTML with the link to the page under its text about badges; any other entry as it is."""
    page, anchor = T['lore']['url'].split('#')
    at = section.find(f' id="{anchor}"') if url == page else -1
    after = re.compile(r'<h[2-6]\b|</section>|</div>').search(section, at + 1) if at >= 0 else None
    return section[:after.start()] + link_html() + section[after.start():] if after else section


def check_cites(m):
    """Every badge from the books cites the words that describe it: stop if they aren't in the published volume."""
    for p in T['presets']:
        vol, *lines = p['cite']
        src = next(v['source'] for v in m.CFG['volumes'] if v['slug'] == vol)
        text = re.sub(r'\\(.)', r'\1', open(os.path.join(m.BTS, src), encoding='utf-8').read())
        for line in lines:
            if line not in text:
                raise SystemExit(f'content/badge-maker.json: the badge of {p["name"]} cites words that aren\'t in {src}: "{line}"')


def files():
    return [os.path.join(ART, 'art', f) for f in sorted(os.listdir(os.path.join(ART, 'art')))] + [os.path.join(ART, 'glyphs.json')]


def suggestions(b, m):
    """The places and guilds the two fields suggest."""
    # a place's name on a badge is one word (Arukia is from Long-Bridge)
    world = json.load(open(os.path.join(m.CONTENT, 'world-map.json'), encoding='utf-8'))
    places = sorted({p['name'].replace(' ', '-') for p in world['places'] if p.get('kind') in ('city', 'village')}, key=m.alpha_key)
    fam = b.families
    named = {t: fam.badges[t] for t in getattr(fam, 'public', ()) if t in fam.badges}
    guilds = sorted({x['full'].replace('-', ' ') if x.get('full') else x['guild'] for x in named.values() if x['guild']}, key=m.alpha_key)
    return places, guilds


def badge(b, m):
    """What the badge maker needs, on its own page and in a FastTab on another (BadgeMakerData in src/lib/views.ts)."""
    seen = hashlib.sha1()
    for f in files():
        seen.update(open(f, 'rb').read())
    places, guilds = suggestions(b, m)
    return {'words': T['words'], 'ranks': [{k: r[k] for k in ('id', 'label', 'wood', 'ink', 'balls')} for r in T['ranks']],
            'presets': [{k: p[k] for k in ('id', 'name', 'place', 'guild', 'rank', 'energy') if k in p} for p in T['presets']],
            'start': T['start'], 'art': DATA, 'version': '?v=' + seen.hexdigest()[:10], 'places': places, 'guilds': guilds,
            'lore': {k: T['lore'][k] for k in ('url', 'text')}}


def build(b, m):
    check_cites(m)
    to = os.path.join(b.out, DATA.strip('/'))
    shutil.rmtree(to, ignore_errors=True)
    os.makedirs(to)
    for f in files():
        shutil.copy(f, to)
    places, guilds = suggestions(b, m)

    p = m.Page(URL, T['title'], 'About', desc=T['desc'])
    p.body_class = 'page-badge-maker'
    p.sources += ['content/badge-maker.json', 'Legacy/Public/badges-embassies.md']
    p.extra_css, p.extra_js = ['/css/badge-maker.css'], ['/js/badge-maker.js']
    L, w = T['lore'], T['words']
    p.view = ('badge-maker', {'title': T['title'], 'intro': T['intro'], 'badge': badge(b, m)})
    rows = '\n'.join(f'- **{r["label"]}**: {r["wood"]} wood, corner balls: {", ".join(dict.fromkeys(r["balls"]))}' for r in T['ranks'])
    books = '\n'.join(f'- {x["name"]} {x["place"]}{", " + x["guild"] if x["guild"] else ""} ({next(r["label"] for r in T["ranks"] if r["id"] == x["rank"])})' for x in T['presets'])
    p.md_public = (f'# {T["title"]}\n\n{T["intro"]}\n\nThe page has a form: name, place, guild, who holds the badge, and Soul Energy from 0 to 10. '
                   f'It saves the front, the back or both as {", ".join(w["formats"].values())}, and copies a link that opens the same badge.\n\n'
                   f'## {w["rank"]}\n\n{rows}\n\n## Badges from the books\n\n{books}\n\n[{L["text"]}]({L["url"]})\n\n{w["credit"]}\n\n{w["private"]}\n')
    p.search.append({'t': T['title'], 'u': URL, 's': 'About', 'x': T['desc'], 'b': False})
    b.add(p)
    print(f'badge maker: {len(files()) - 1} pictures, {len(places)} places, {len(guilds)} guilds')
