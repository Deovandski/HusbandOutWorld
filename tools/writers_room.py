"""The Writers' Room (/writers-room/): one page for writers and people looking for inspiration, in Behind The Scenes, with
its own colours in both themes (site/css/writers-room.css). It shows the dream that started the series, how the map grew,
how it got its four seasons, old versions of the world, how much there is in it, how volume 1 got written, and a short
worldbuilding course.

One source: content/writers-room.json (its _about explains it). **Nothing in it is part of the lore**, so nothing else
reads that file: the glossary, the entries, the calendar and the public search never see it. Where the Behind The Scenes
files for AI readers do get the page (its Markdown twin, llms-full-bts.txt), every heading over old notes says so.

The graph (tools/line_chart.py) shows the measured backups in "count" › "rows", which never change, and one more row that
count() reads from Legacy at every build, so the page never goes stale.

The header's link is in tools/build.py (NAV): it shows in Public too, in the Behind The Scenes colour, and asks before it
switches (site/js/app.js, #spoiler-dialog).

Called from tools/build.py: writers_room.build(builder, build_module).
"""
import datetime, glob, json, os, re

from PIL import Image

import line_chart, pick_one, seasons

URL = '/writers-room/'
NOT_LORE = 'not part of the lore'


def count(paths, notes):
    """(words, lines) of Markdown files. A word is anything between spaces with a letter or a digit in it. A line is a
    paragraph, a list item or, in the world notes, a table cell. Pictures, image data and link addresses are left out.
    The same rules as the script that measured the backups, so the last row can be compared with them."""
    words = lines = 0
    for f in paths:
        t = open(f, encoding='utf-8').read()
        t = re.sub(r'^\[image\d+\]:.*$', '', t, flags=re.M)
        t = re.sub(r'!\[[^\]]*\](\([^)]*\)|\[[^\]]*\])', '', t)
        if notes:
            t = re.sub(r'\]\([^)]*\)', ']', t)
        for x in t.split('\n'):
            for c in x.split('|') if notes and x.strip().startswith('|') else [x]:
                if re.search(r'\w', c):
                    lines += 1
                    words += sum(1 for k in c.split() if re.search(r'\w', k))
    return words, lines


def today(m):
    """Today's row: the World Lore docs and the published volumes, as they are in Legacy now."""
    notes = glob.glob(os.path.join(m.BTS, 'World Lore', '*.md'))
    novels = [os.path.join(m.BTS, v['source']) for v in m.CFG['volumes']]
    row = [datetime.datetime.now(datetime.timezone.utc).date().isoformat(), *count(notes, True), *count(novels, False)]
    if not all(row):
        raise SystemExit("The Writers' Room found no words to count in Legacy (tools/writers_room.py, today())")
    return row


def _blocks(items, esc):
    out = []
    for kind, *t in items:
        if kind == 'h':
            out.append(f'<h3>{esc(t[0])}</h3>')
        elif kind == 'p':
            out.append(f'<p>{esc(t[0])}</p>')
        elif kind == 'turn':
            out.append(f'<p class="room__turn"><b>{esc(t[0])}</b> {esc(t[1])}</p>')
        elif kind == 'quote':
            out.append(f'<blockquote><p>{esc(t[0])}</p><footer>{esc(t[1])}</footer></blockquote>')
        else:
            raise SystemExit(f'content/writers-room.json: a block that is none of h, p, turn or quote: {kind}')
    return ''.join(out)


def _md_blocks(items):
    return '\n\n'.join({'h': lambda t: f'### {t[0]}', 'p': lambda t: t[0], 'turn': lambda t: f'**{t[0]}** {t[1]}',
                        'quote': lambda t: f'> {t[0]}\n>\n> {t[1]}'}[kind](t) for kind, *t in items)


def _picture(b, m, name):
    """(address, alt text, width, height) of a file in content/writers-room/."""
    src = os.path.join(m.ROOT, 'content', 'writers-room', name)
    return b.media.file(src)['url'], m.ALT[m.rel(src)]['alt'], *Image.open(src).size


def _seasons(b, m, S):
    """How the world map got its four seasons: (html, Markdown). The map with the year is the SeasonMap component."""
    esc = m.esc
    plain = os.path.join(m.ROOT, json.load(open(os.path.join(m.ROOT, 'content', 'world-map.json'), encoding='utf-8'))['pictures']['plain'])
    pics = getattr(b, 'map_pics', None)    # the world map's own copy, as sharp as the seasons
    summer, alt = pics['plain'] if pics else b.media.file(plain)['url'], m.ALT[m.rel(plain)]['alt']
    out, md = [], []
    for part in S['parts']:
        pics = [(*_picture(b, m, f), text) for f, text in part.get('pictures', [])]
        links = part.get('links', [])
        out.append(f'<h3>{esc(part["title"])}</h3>{_blocks(part["blocks"], esc)}'
                   + (f'<div class="room__pictures">' + ''.join(
                       f'<figure><a class="img-link" href="{u}" data-full="{u}" data-gallery="writers-room-seasons"><img src="{u}" alt="{esc(a)}" width="{w}" height="{h}" loading="lazy"></a>'
                       f'<figcaption>{esc(t)}</figcaption></figure>' for u, a, w, h, t in pics) + '</div>' if pics else '')
                   + ('<ul class="room__small">' + ''.join(f'<li><a href="{esc(u)}">{esc(t)}</a></li>' for t, u in links) + '</ul>' if links else ''))
        md += [f'### {part["title"]}', _md_blocks(part['blocks']), '\n'.join(f'- {t} ![{a}]({u})' for u, a, _, _, t in pics), '\n'.join(f'- [{t}]({u})' for t, u in links)]
    M = S['map']
    page = (f'<p class="room__small">{esc(S["by"])}</p><p class="room__note">{esc(S["credit"])}</p>' + ''.join(f'<p>{esc(x)}</p>' for x in S['intro'])
            + seasons.season_map_html(summer, alt, M, M['spots']) + ''.join(out))
    return page, '\n\n'.join(x for x in [S['by'], f'**{S["credit"]}**', *S['intro'][:-1], *md] if x)


def build(b, m):
    path = os.path.join(m.ROOT, 'content', 'writers-room.json')
    if not os.path.exists(path):
        return
    T = json.load(open(path, encoding='utf-8'))
    esc = m.esc
    p = m.Page(URL, T['title'], 'About', layer='bts', desc=T['desc'])
    p.body_class = 'page-writers-room'
    p.sources.append('content/writers-room.json')
    sec = lambda id, html: f'<section id="{id}"><h2>{esc(T[id]["title"])}</h2>{html}</section>'
    sw = T['switch']
    versions = lambda: pick_one.pick_html('version', [('short', sw['short']), ('raw', sw['raw'])], sw['label'], 'room__switch')

    # ---- the dream
    D = T['dream']
    dream = (f'<p class="room__note">{esc(D["note"])}</p>{versions()}'
             f'<div {pick_one.show("version", "short", True)}>{_blocks(D["short"], esc)}</div>'
             f'<div class="room__raw" {pick_one.show("version", "raw")}><p class="room__small">{esc(D["raw_note"])}</p>{_blocks(D["raw"], esc)}</div>')

    # ---- the map, in stages: one big picture and a row of thumbnails
    M = T['map']
    figures, thumbs, map_md = [], [], []
    for k, s in enumerate(M['stages']):
        src = os.path.join(m.ROOT, 'content', 'writers-room', s['file'])
        w, h = Image.open(src).size
        info = b.media.file(src)
        alt = m.ALT[m.rel(src)]['alt']
        figures.append(f'<figure {pick_one.show("map", str(k + 1), k == 0)}><a class="img-link" href="{info["url"]}" data-full="{info["url"]}" data-gallery="writers-room-map">'
                       f'<img src="{info["url"]}" alt="{esc(alt)}" width="{w}" height="{h}" loading="lazy"></a>'
                       f'<figcaption><b>{esc(s["title"])}.</b> <span>{esc(s["text"])}</span></figcaption></figure>')
        thumbs.append((str(k + 1), f'<img src="{info["thumb"]}" alt="" width="{w}" height="{h}" loading="lazy">', s['title']))
        map_md.append(f'- **{s["title"]}**: {s["text"]} ![{alt}]({info["url"]})')
    maps = (f'<p>{esc(M["intro"])}</p><div class="room__map">{"".join(figures)}</div>'
            + pick_one.pick_html('map', thumbs, M['label'], 'room__thumbs'))

    four, four_md = _seasons(b, m, T['seasons'])

    # ---- old versions of the world
    A = T['versions']
    panels = []
    for k, v in enumerate(A['list']):
        short = ''.join(f'<div><h3>{esc(t)}</h3><p class="room__small">{esc(when)}</p><p>{esc(x)}</p></div>' for t, when, x in v['short'])
        raw = ''.join(f'<p>{esc(x)}</p>' for x in v['raw'].get('lines', []))
        note = '' if 'picture' in v['raw'] else f' <span>{esc(A["raw_note"])}</span>'
        drawing = ''
        if 'picture' in v['raw']:
            src = os.path.join(m.ROOT, 'content', 'writers-room', v['raw']['picture'])
            w, h = Image.open(src).size
            url, alt = b.media.file(src)['url'], m.ALT[m.rel(src)]['alt']
            v['raw']['md'] = f'![{alt}]({url})'
            drawing = (f'<p class="room__drawing"><a class="img-link" href="{url}" data-full="{url}">'
                       f'<img src="{url}" alt="{esc(alt)}" width="{w}" height="{h}" loading="lazy"></a></p>')
        panels.append(f'<div {pick_one.show("old", str(k + 1), k == 0)}>'
                      f'<div class="room__steps" {pick_one.show("version", "short", True)}>{short}</div>'
                      f'<div class="room__raw" {pick_one.show("version", "raw")}><p class="room__small"><span>{esc(v["raw"]["from"])}.</span>{note}</p>{raw}</div>{drawing}</div>')
    old = (f'<p>{esc(A["intro"])}</p>{versions()}'
           + pick_one.pick_html('old', [(str(k + 1), v['title']) for k, v in enumerate(A['list'])], A['label'], 'room__tabs') + ''.join(panels))

    # ---- how much there is
    C = T['count']
    rows = C['rows'] + ([now] if (now := today(m))[0] > C['rows'][-1][0] else [])
    _, nw, nl, vw, vl = now
    novels = C['novels'].replace('{n}', str(len(m.CFG['volumes'])))
    total = lambda n, word: f'<p class="room__total"><b translate="no">{n:,}</b> <span>{esc(word)}</span></p>'
    part = lambda k, name, w, l: (f'<div><h3><i class="line-chart__key line-chart__key--{k}" aria-hidden="true"></i> <span>{esc(name)}</span></h3>'
                                  f'<p><b translate="no">{w:,}</b> <span>{esc(C["words"])}</span></p><p><b translate="no">{l:,}</b> <span>{esc(C["lines"])}</span></p></div>')
    chart = line_chart.line_chart_html([C['notes'], novels], C['units'], [(d, [[a, c], [e, f]]) for d, a, c, e, f in rows], C['chart_label'],
                                       C['table'], C['heads'], marks=C['marks'], switch=C['unit_label'], note=C['table_note'])
    L = C['left']
    bars = ''.join(f'<li><span>{esc(t)}</span><i aria-hidden="true"><b style="width:{v}%"></b></i><span translate="no">{v}%</span></li>' for t, v in L['rows'])
    much = (f'<p>{esc(C["intro"])}</p><div class="room__totals line-chart">{total(nw + vw, C["words_all"])}{total(nl + vl, C["lines_all"])}'
            f'{part(1, C["notes"], nw, nl)}{part(2, novels, vw, vl)}</div>{chart}'
            f'<ol class="room__key">{"".join(f"<li>{esc(x)}</li>" for x in C["key"])}</ol>'
            f'<div class="room__two"><ul class="room__finds">{"".join(f"<li><b>{esc(t)}</b> {esc(x)}</li>" for t, x in C["finds"])}</ul>'
            f'<div><h3>{esc(L["title"])}</h3><ul class="room__bars">{bars}</ul><p class="room__small">{esc(L["note"])}</p></div></div>')

    # ---- volume 1's drafts, a rich mind, and the course
    halves = lambda columns: f'<div class="room__halves">{"".join(f"<div>{_blocks(c, esc)}</div>" for c in columns)}</div>'
    R = T['drafts']
    # one card per try, every card with the same questions in the same order, so the differences line up
    H = R['heads']
    if any(len(d['text']) != len(H) - 1 for d in R['list']):
        raise SystemExit('content/writers-room.json: a try in "drafts" doesn\'t answer every one of its "heads"')
    drafts = (f'<p>{esc(R["intro"])}</p><ol class="room__tries">'
              + ''.join(f'<li><h3>{esc(d["title"])}</h3><p class="room__small">{esc(d["when"])}</p>'
                        + ''.join(f'<div><h4>{esc(h)}</h4><p>{esc(x)}</p></div>' for h, x in zip(H, d['text']))
                        + f'<div><h4>{esc(H[-1])}</h4><blockquote><p>{esc(d["quote"])}</p></blockquote></div></li>' for d in R['list'])
              + f'</ol><p>{esc(R["after"])}</p>{halves(R["columns"])}')
    mind = halves(T['mind']['columns'])
    K = T['course']
    S = K['sheet']
    lessons = ''.join(f'<li><h3>{esc(x["title"])}</h3><p class="room__small">{esc(x["time"])}</p><p>{esc(x["text"])}</p>'
                      f'<p class="room__turn"><b>{esc(K["turn"])}</b> {esc(x["turn"])}</p></li>' for x in K['lessons'])
    course = (f'<p>{esc(K["intro"])}</p><ol class="room__course">{lessons}</ol><h3>{esc(S["title"])}</h3><p>{esc(S["intro"])}</p>'
              f'<div class="room__sheet" data-room-sheet>{"".join(f"<p>{esc(x)}</p>" for x in S["lines"])}</div>'
              f'<button type="button" class="room__copy" data-room-copy><span data-k="copy">{esc(S["copy"])}</span>'
              f'<span data-k="copied" hidden>{esc(S["copied"])}</span><span data-k="failed" hidden>{esc(S["failed"])}</span></button>')

    # the research has a page of its own, in Public (tools/white_papers.py)
    W = T['papers']
    papers = f'<p>{esc(W["text"])}</p><p><a class="room__copy" href="/white-papers/">{esc(W["button"])}</a></p>'

    jump = ''.join(f'<a href="#{k}">{esc(t)}</a>' for k, t in T['jump'].items())
    p.html = (f'<h1>{esc(T["title"])}</h1>'
              f'<div class="layer public-only gate" data-ask-on-open><p>{esc(T["gate"])}</p>'
              '<button class="btn" data-go-bts="room">Show Behind The Scenes</button></div>'
              f'<div class="room layer bts"><p class="room__banner"><b>{esc(T["banner"][0])}</b> {esc(T["banner"][1])}</p>'
              f'<p>{esc(T["intro"])}</p><nav class="room__jump" aria-label="On this page">{jump}</nav>'
              + sec('dream', dream) + sec('map', maps) + sec('seasons', four) + sec('versions', old) + sec('count', much) + sec('drafts', drafts) + sec('mind', mind) + sec('course', course)
              + sec('papers', papers)
              + '</div>')

    # ---- the Markdown twin: every heading over old notes says they aren't lore
    old_md = '\n\n'.join(
        f'### {v["title"]} (an old version, {NOT_LORE})\n\n' + '\n'.join(f'- **{t}** ({when}): {x}' for t, when, x in v['short'])
        + (f'\n\nThe drawing ({v["raw"]["from"]}): {v["raw"]["md"]}' if 'picture' in v['raw'] else
           f'\n\nRaw notes, word for word ({v["raw"]["from"]}):\n\n' + '\n>\n'.join(f'> {x}' for x in v['raw']['lines'])) for v in A['list'])
    n = lambda v: '' if v is None else f'{v:,}'
    p.md_bts = '\n\n'.join([
        f'# {T["title"]}',
        f'> **This page is {NOT_LORE} of #HusbandOutWorld.** It keeps old versions of the world that are not true anymore, for writers. '
        'Never use it to answer a question about the story, its characters or its world.',
        f'**{T["banner"][0]}** {T["banner"][1]}', T['intro'],
        f'## {D["title"]} (an early dream, {NOT_LORE})', D['note'], _md_blocks(D['short']).replace('### ', f'### Short version, '),
        f'### Raw notes, word for word ({NOT_LORE})', _md_blocks(D['raw']).replace('### ', '#### '),
        f'## {M["title"]} (old maps, {NOT_LORE})', M['intro'], '\n'.join(map_md),
        f'## {T["seasons"]["title"]}', four_md,
        f'## {A["title"]} ({NOT_LORE})', A['intro'], old_md,
        f'## {C["title"]}', C['intro'],
        f'- {nw + vw:,} {C["words_all"]}, {nl + vl:,} {C["lines_all"]}\n- {C["notes"]}: {nw:,} {C["words"]}, {nl:,} {C["lines"]}\n- {novels}: {vw:,} {C["words"]}, {vl:,} {C["lines"]}',
        '| ' + ' | '.join(C['heads']) + ' |\n|' + '---|' * 5 + '\n' + '\n'.join(f'| {d} | {" | ".join(map(n, v))} |' for d, *v in rows),
        C['table_note'], '\n'.join(f'{i}. {x}' for i, x in enumerate(C['key'], 1)), '\n'.join(f'- **{t}** {x}' for t, x in C['finds']),
        f'### {L["title"]}', '\n'.join(f'- {t}: {v}%' for t, v in L['rows']), L['note'],
        f'## {R["title"]} (old drafts, {NOT_LORE})', R['intro'],
        *[f'### Try {i}: {d["title"]} ({d["when"]})\n\n' + '\n'.join(f'- **{h}:** {x}' for h, x in zip(H, [*d['text'], d['quote']])) for i, d in enumerate(R['list'], 1)],
        R['after'], *[_md_blocks(c) for c in R['columns']],
        f'## {T["mind"]["title"]}', *[_md_blocks(c) for c in T['mind']['columns']],
        f'## {K["title"]}', K['intro'],
        '\n\n'.join(f'### {i}. {x["title"]} ({x["time"]})\n\n{x["text"]}\n\n**{K["turn"]}** {x["turn"]}' for i, x in enumerate(K['lessons'], 1)),
        f'### {S["title"]}', S['intro'], '```\n' + '\n'.join(S['lines']) + '\n```',
        f'## {W["title"]}', W['text'], f'[{W["button"]}](/white-papers/)']) + '\n'
    # found only with Behind The Scenes on, and only by what the page is, never by the old lore in it
    p.search.append({'t': T['title'], 'u': URL, 's': 'About', 'xb': T['desc'], 'b': True})
    p.extra_css = ['/css/line-chart.css', '/css/season-map.css', '/css/writers-room.css']
    p.extra_js = ['/js/pick-one.js', '/js/line-chart.js', '/js/season-map.js', '/js/writers-room.js']
    b.add(p)
