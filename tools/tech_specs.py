"""The Tech Specs page (/tech-specs/, issue #485): how the website and its gadgets work, and why, one spec per topic,
each opening with a flowchart. Modelled on Sinoi the Fisherman's Tech Specs page (#314 there) and Deovandski.com's
/tech-specs/.

One source: content/tech-specs.json holds the words, the charts and which stats to show (its _about explains the
blocks). The page reads as a formal spec: a document table at the top (purpose, scope, status, conventions), then each
spec numbered, with its flowchart, its spec sheet (sources, code, what it publishes, what it saves) and its reasons. It is
linked from the header's main menu and the footer. The stats are counted here at every build (stats()), never typed, so the text stays free of numbers that
change. The flowcharts are the reusable FlowChart (src/components/FlowChart.astro, site/css/flow-chart.css); the page's own look
is src/views/TechSpecs.astro and site/css/tech-specs.css.

Called from tools/build.py: tech_specs.build(builder, build_module), after the other pages, so the page count is whole.
"""
import glob, json, os, re


def stats(b, m):
    """The numbers over the specs, worked out from this build."""
    import i18n
    wm = json.load(open(os.path.join(m.ROOT, 'content', 'world-map.json'), encoding='utf-8'))
    return {
        'languages': len(i18n.languages(m.CFG)) + 1,
        'pages': sum(1 for p in b.pages if m.listed(p)) + 1,   # + this one
        'places': len(wm.get('places', [])),
        'circles': len(wm.get('circles', [])),
        'gadgets': len(glob.glob(os.path.join(b.out, 'data', '*-example.html'))),
        'zero': 0,
    }


def _md_text(html):
    """HTML allowed in a paragraph or a sheet's value, as Markdown: links and code kept, other tags dropped."""
    html = re.sub(r'<code[^>]*>([^<]*)</code>', r'`\1`', html)
    return re.sub(r'<a href="([^"]+)">([^<]+)</a>', r'[\2](\1)', re.sub(r'<(?!/?a\b)[^>]+>', '', html))


def _md(blk):
    """The same block in the page's Markdown twin."""
    def chain(steps, depth=0):
        out = []
        for s in steps:
            line = s['title'] + (f': {s["text"]}' if s.get('text') else '') + (f' (`{s["code"]}`)' if s.get('code') else '')
            out.append('  ' * depth + '1. ' + line)
            for br in s.get('branches', []):
                out.append('  ' * (depth + 1) + f'- {br["label"]}:')
                out += chain(br['steps'], depth + 2)
        return out
    if 'chart' in blk:
        c = blk['chart']
        return (f'**{c["title"]}**\n\n' if c.get('title') else '') + '\n'.join(chain(c['steps']))
    if 'p' in blk:
        return _md_text(blk['p'])
    if 'code' in blk:
        return '```\n' + blk['code'] + '\n```'
    if 'sheet' in blk:
        return '\n'.join(f'- **{t}**: {_md_text(d)}' for t, d in blk['sheet'])
    if 'why' in blk:
        return '\n'.join(f'- **{t}**: {d}' for t, d in blk['why'])
    raise SystemExit(f'content/tech-specs.json: a block with none of chart, p, code, why or sheet: {sorted(blk)}')


def build(b, m):
    path = os.path.join(m.ROOT, 'content', 'tech-specs.json')
    if not os.path.exists(path):
        return
    T = json.load(open(path, encoding='utf-8'))
    n = stats(b, m)
    p = m.Page('/tech-specs/', T['title'], 'About', desc=re.sub(r'<[^>]+>', '', T['lede']))
    p.sources.append('content/tech-specs.json')
    p.view = ('tech-specs', {**{k: T[k] for k in ('kicker', 'title', 'lede', 'intro', 'specs')}, 'doc': T.get('doc', []),
                             'stats': [{'n': n[k], 'label': label} for k, label in T['stats'] if k in n]})
    md = [f'# {T["title"]}', T['lede'], _md({'p': T['intro']})] + ([_md({'sheet': T['doc']})] if T.get('doc') else [])
    for s in T['specs']:
        md.append(f'## {s["title"]}')
        md += [_md(x) for x in s['body']]
        p.toc.append((s['id'], s['title'], 'public', 'entry'))
    p.md_public = '\n\n'.join(md) + '\n'
    p.search.append({'t': T['title'], 'u': p.url, 's': 'About', 'x': p.desc, 'b': False})
    p.extra_css = ['/css/flow-chart.css', '/css/tech-specs.css']
    b.add(p)
