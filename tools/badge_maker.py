"""The Badge Maker (/badge-maker/): readers make their own Forway badge and save it (Deovandski, 2026-12-26: "build the
system for people to create their own badge. New Page. Allow export in multiple format etc.").

One source for everything: the words, ranks and book badges are content/badge-maker.json; the pictures and the letters'
outlines are content/badge-maker/, cut from the illustrators' badges by tools/badge_art.py; the places are the world map's
(content/world-map.json); the guilds are the public characters' (tools/families.py). The build publishes the pictures at
/data/badge-maker/.

The Playground has the same badge maker in a FastTab (Deovandski, 2026-12-26: "on the playground, you need to actually
make it a fast tab"): maker() writes both.

badge_maker_html() is the reusable component (script site/js/badge-maker.js, which explains it, and styles
site/css/badge-maker.css). It doesn't need the rest of this site.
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


def badge_maker_html(t, art, places=(), guilds=(), uid='badge', version='', page=''):
    """The badge maker. t: ranks, presets, start and words, as in content/badge-maker.json. art: the address of the
    folder with the pictures and glyphs.json; version: added to their addresses, so a browser never keeps old ones.
    places, guilds: what the two fields suggest. uid: keeps ids apart when there are several on a page.
    page: on any page but its own, the address of its own page: it is linked there, and "Copy a link" opens it."""
    w = t['words']
    first = next(p for p in t['presets'] if p['id'] == t['start'])
    k = lambda key: f'<span data-k="{key}">{esc(w[key])}</span>'
    options = lambda d: ''.join(f'<option value="{esc(v)}">{esc(x)}</option>' for v, x in d.items())
    sides = ''.join(f'<button type="button" value="{v}" aria-pressed="{on}">{esc(w[v])}</button>' for v, on in (('front', 'true'), ('back', 'false')))

    def field(name, max_, ideas=(), help_=''):
        about = f' aria-describedby="{uid}-{name}-help"' if help_ else ''
        listed = f' list="{uid}-{name}-list"' if ideas else ''
        return (f'<p class="badge-maker__field"><label for="{uid}-{name}">{esc(w[name])}</label>'
                f'<input id="{uid}-{name}" name="{name}" type="text" maxlength="{max_}" value="{esc(first[name])}" autocomplete="off" autocapitalize="words" spellcheck="false" translate="no"{listed}{about}>'
                + (f'<datalist id="{uid}-{name}-list">{"".join(f"<option>{esc(x)}</option>" for x in ideas)}</datalist>' if ideas else '')
                + (f'<small id="{uid}-{name}-help">{esc(help_)}</small>' if help_ else '') + '</p>')

    ball = lambda r, i: f'<img src="{art}ball-{r["balls"][i]}.webp{version}" alt="" width="22" height="22" loading="lazy">'
    ranks = ''.join(
        f'<label><input type="radio" name="{uid}-rank" value="{esc(r["id"])}"{" checked" if r["id"] == first["rank"] else ""}>'
        f'<span class="badge-maker__balls" aria-hidden="true">{"".join(ball(r, i) for i in (range(4) if len(set(r["balls"])) > 1 else (0,)))}</span>'
        f'<span data-label>{esc(r["label"])}</span></label>' for r in t['ranks'])
    presets = ''.join(f'<button type="button" class="badge-maker__btn" data-preset="{esc(p["id"])}" translate="no">{esc(p["name"])}</button>' for p in t['presets'])
    select = lambda name, d: (f'<p class="badge-maker__field" data-row="{name}"><label for="{uid}-{name}">{esc(w["what" if name == "part" else name])}</label>'
                              f'<select id="{uid}-{name}" name="{name}">{options(d)}</select></p>')
    data = {'ranks': {r['id']: {x: r[x] for x in ('wood', 'ink', 'balls')} for r in t['ranks']},
            'presets': {p['id']: {x: p[x] for x in ('name', 'place', 'guild', 'rank', 'energy') if x in p} for p in t['presets']}}
    script_words = ('letters', 'working', 'saved', 'copied', 'linked', 'failed', 'broken', 'alt_front', 'alt_back')
    return f'''<div class="badge-maker" data-badge-maker data-art="{art}" data-version="{esc(version)}">
<div class="badge-maker__show">
<div class="badge-maker__pick" role="group" aria-label="{esc(w['side'])}" data-side>{sides}</div>
<canvas width="1083" height="834" role="img" hidden></canvas>
<noscript><p>{esc(w['noscript'])}</p><img src="{art}front-green.webp{version}" alt="{esc(w['blank'])}" width="1003" height="754"></noscript>
<p class="badge-maker__said" data-said hidden><span>{esc(w['said'])}</span> <strong translate="no"></strong></p>
<p class="badge-maker__note" data-letters hidden>{esc(w['letters'])}</p>
</div>
<form class="badge-maker__form" autocomplete="off">
<div class="badge-maker__presets" role="group" aria-labelledby="{uid}-presets"><span id="{uid}-presets">{esc(w['presets'])}</span>{presets}</div>
{field('name', 24)}
{field('place', 24, places, w['place_help'])}
{field('guild', 32, guilds, w['guild_help'])}
<fieldset class="badge-maker__ranks"><legend>{esc(w['rank'])}</legend>{ranks}</fieldset>
<p class="badge-maker__field"><label for="{uid}-energy">{esc(w['energy'])} <output for="{uid}-energy" translate="no">{first['energy']}</output></label>
<input id="{uid}-energy" name="energy" type="range" dir="ltr" min="0" max="10" step="0.1" value="{first['energy']}" aria-describedby="{uid}-energy-help">
<small id="{uid}-energy-help">{esc(w['energy_help'])}</small></p>
</form>
<form class="badge-maker__save" aria-labelledby="{uid}-save"><h2 id="{uid}-save">{esc(w['save'])}</h2>
<div class="badge-maker__options">
{select('part', {'front': w['front'], 'back': w['back'], 'both': w['both']})}
{select('format', w['formats'])}
{select('size', w['sizes']).replace('value="1"', 'value="1" selected')}
<p class="badge-maker__check" data-row="clear"><label><input type="checkbox" name="clear" checked> {esc(w['clear'])}</label></p>
</div>
<p class="badge-maker__note" data-row="pdf" hidden>{esc(w['pdf_help'])}</p>
<div class="badge-maker__actions"><button type="submit" class="badge-maker__btn badge-maker__btn--main">{esc(w['download'])}</button>
<button type="button" class="badge-maker__btn" data-do="copy" hidden>{esc(w['copy'])}</button>
<button type="button" class="badge-maker__btn" data-do="link">{esc(w['link'])}</button>
<button type="button" class="badge-maker__btn" data-do="share" hidden>{esc(w['share'])}</button></div>
<p class="badge-maker__status" role="status"></p>{f'<p><a href="{page}" data-badge-page>{esc(w["own_page"])}</a></p>' if page else ''}
</form>
<div hidden>{''.join(k(x) for x in script_words)}</div>
<script type="application/json">{json.dumps(data).replace('</', '<\\/')}</script>
</div>'''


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


def maker(b, m, own_page=True):
    """The badge maker with its link to the lore and its credit, for its own page or for a FastTab on another page."""
    seen = hashlib.sha1()
    for f in files():
        seen.update(open(f, 'rb').read())
    places, guilds = suggestions(b, m)
    L, w = T['lore'], T['words']
    return (badge_maker_html(T, DATA, places, guilds, version='?v=' + seen.hexdigest()[:10], page='' if own_page else URL)
            + f'<p><a href="{L["url"]}">{esc(L["text"])}</a></p>'
              f'<p class="muted">{esc(w["credit"])}</p><p class="muted">{esc(w["private"])}</p>')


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
    p.html = f'<h1>{esc(T["title"])}</h1><p class="lede">{esc(T["intro"])}</p>{maker(b, m)}'
    rows = '\n'.join(f'- **{r["label"]}**: {r["wood"]} wood, corner balls: {", ".join(dict.fromkeys(r["balls"]))}' for r in T['ranks'])
    books = '\n'.join(f'- {x["name"]} {x["place"]}{", " + x["guild"] if x["guild"] else ""} ({next(r["label"] for r in T["ranks"] if r["id"] == x["rank"])})' for x in T['presets'])
    p.md_public = (f'# {T["title"]}\n\n{T["intro"]}\n\nThe page has a form: name, place, guild, who holds the badge, and Soul Energy from 0 to 10. '
                   f'It saves the front, the back or both as {", ".join(w["formats"].values())}, and copies a link that opens the same badge.\n\n'
                   f'## {w["rank"]}\n\n{rows}\n\n## Badges from the books\n\n{books}\n\n[{L["text"]}]({L["url"]})\n\n{w["credit"]}\n\n{w["private"]}\n')
    p.search.append({'t': T['title'], 'u': URL, 's': 'About', 'x': T['desc'], 'b': False})
    b.add(p)
    print(f'badge maker: {len(files()) - 1} pictures, {len(places)} places, {len(guilds)} guilds')
