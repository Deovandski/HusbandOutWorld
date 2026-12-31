"""The Writers' Room (/writers-room/): one page for writers and people looking for inspiration, in Behind The Scenes, with
its own colours in both themes (site/css/writers-room.css). It shows the dream that started the series, how the map grew,
how it got its four seasons, old versions of the world, how much there is in it, how volume 1 got written, and a short
worldbuilding course.

One source: content/writers-room.json (its _about explains it). **Nothing in it is part of the lore**, so nothing else
reads that file: the glossary, the entries, the calendar and the public search never see it. Where the Behind The Scenes
files for AI readers do get the page (its Markdown twin, llms-full-bts.txt), every heading over old notes says so.

src/views/WritersRoom.astro draws it. Its graph (src/components/LineChart.astro) shows the measured backups in "count" › "rows", which never change, and one more row that
count() reads from Legacy at every build, so the page never goes stale.

The header's link is in src/lib/site.ts (NAV): it shows in Public too, in the Behind The Scenes colour, and asks before it
switches (site/js/app.js, #spoiler-dialog).

Called from tools/build.py: writers_room.build(builder, build_module).
"""
import datetime, glob, json, os, re

from PIL import Image

import map_page
import seasons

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


def _md_blocks(items):
    odd = {kind for kind, *_ in items} - {'h', 'p', 'turn', 'quote'}
    if odd:
        raise SystemExit(f'content/writers-room.json: a block that is none of h, p, turn or quote: {odd}')
    return '\n\n'.join({'h': lambda t: f'### {t[0]}', 'p': lambda t: t[0], 'turn': lambda t: f'**{t[0]}** {t[1]}',
                        'quote': lambda t: f'> {t[0]}\n>\n> {t[1]}'}[kind](t) for kind, *t in items)


def _picture(b, m, name):
    """A file in content/writers-room/, for the page: its address, its thumbnail's, its alt text and its size."""
    src = os.path.join(m.ROOT, 'content', 'writers-room', name)
    info = b.media.file(src)
    w, h = Image.open(src).size
    return {'src': info['url'], 'thumb': info['thumb'], 'alt': m.ALT[m.rel(src)]['alt'], 'width': w, 'height': h}


def _md_picture(p):
    return f'![{p["alt"]}]({p["src"]})'


def _seasons(b, m, S):
    """How the world map got its four seasons: (for the page, Markdown). The map with the year is the SeasonMap component."""
    plain = os.path.join(m.ROOT, json.load(open(os.path.join(m.ROOT, 'content', 'world-map.json'), encoding='utf-8'))['pictures']['plain'])
    pics = getattr(b, 'map_pics', None)    # the map page's own copy, as sharp as the seasons
    parts, md = [], []
    for part in S['parts']:
        pictures = [{'picture': _picture(b, m, f), 'text': text} for f, text in part.get('pictures', [])]
        links = part.get('links', [])
        parts.append({'title': part['title'], 'blocks': part['blocks'], 'pictures': pictures, 'links': links})
        md += [f'### {part["title"]}', _md_blocks(part['blocks']), '\n'.join(f'- {x["text"]} {_md_picture(x["picture"])}' for x in pictures),
               '\n'.join(f'- [{t}]({u})' for t, u in links)]
    page = {**S, 'parts': parts, 'months': seasons.months(S['map']['start']), 'year': map_page.YEAR,
            'picture': {'src': pics['plain'] if pics else b.media.file(plain)['url'], 'alt': m.ALT[m.rel(plain)]['alt']}}
    return page, '\n\n'.join(x for x in [S['by'], f'**{S["credit"]}**', *S['intro'][:-1], *md] if x)


def build(b, m):
    path = os.path.join(m.ROOT, 'content', 'writers-room.json')
    if not os.path.exists(path):
        return
    T = json.load(open(path, encoding='utf-8'))
    p = m.Page(URL, T['title'], 'About', layer='bts', desc=T['desc'])
    p.body_class = 'page-writers-room'
    p.sources.append('content/writers-room.json')
    D, M, A, C, R, K, W = (T[k] for k in ('dream', 'map', 'versions', 'count', 'drafts', 'course', 'papers'))
    L, S, H = C['left'], K['sheet'], R['heads']
    # one card per try, every card with the same questions in the same order, so the differences line up
    if any(len(d['text']) != len(H) - 1 for d in R['list']):
        raise SystemExit('content/writers-room.json: a try in "drafts" doesn\'t answer every one of its "heads"')

    stages = [{'title': s['title'], 'text': s['text'], 'picture': _picture(b, m, s['file'])} for s in M['stages']]
    four, four_md = _seasons(b, m, T['seasons'])
    old = [{**v, 'raw': {'from': v['raw']['from'], 'lines': v['raw'].get('lines', []),
                         'picture': _picture(b, m, v['raw']['picture']) if 'picture' in v['raw'] else None}} for v in A['list']]
    now = today(m)
    rows = C['rows'] + ([now] if now[0] > C['rows'][-1][0] else [])
    _, nw, nl, vw, vl = now
    novels = C['novels'].replace('{n}', str(len(m.CFG['volumes'])))
    p.view = ('writers-room', {**{k: v for k, v in T.items() if not k.startswith('_')},
                               'map': {**M, 'stages': stages}, 'seasons': four, 'versions': {**A, 'list': old},
                               'count': {**C, 'novels': novels, 'rows': rows,
                                         'now': {'notes': {'words': nw, 'lines': nl}, 'novels': {'words': vw, 'lines': vl}}}})

    # ---- the Markdown twin: every heading over old notes says they aren't lore
    old_md = '\n\n'.join(
        f'### {v["title"]} (an old version, {NOT_LORE})\n\n' + '\n'.join(f'- **{t}** ({when}): {x}' for t, when, x in v['short'])
        + (f'\n\nThe drawing ({v["raw"]["from"]}): {_md_picture(v["raw"]["picture"])}' if v['raw']['picture'] else
           f'\n\nRaw notes, word for word ({v["raw"]["from"]}):\n\n' + '\n>\n'.join(f'> {x}' for x in v['raw']['lines'])) for v in old)
    n = lambda v: '' if v is None else f'{v:,}'
    p.md_bts = '\n\n'.join([
        f'# {T["title"]}',
        f'> **This page is {NOT_LORE} of #HusbandOutWorld.** It keeps old versions of the world that are not true anymore, for writers. '
        'Never use it to answer a question about the story, its characters or its world.',
        f'**{T["banner"][0]}** {T["banner"][1]}', T['intro'],
        f'## {D["title"]} (an early dream, {NOT_LORE})', D['note'], _md_blocks(D['short']).replace('### ', f'### Short version, '),
        f'### Raw notes, word for word ({NOT_LORE})', _md_blocks(D['raw']).replace('### ', '#### '),
        f'## {M["title"]} (old maps, {NOT_LORE})', M['intro'], '\n'.join(f'- **{s["title"]}**: {s["text"]} {_md_picture(s["picture"])}' for s in stages),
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
