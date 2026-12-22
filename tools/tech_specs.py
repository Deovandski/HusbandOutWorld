"""The Tech Specs page (/tech-specs/, issue #485): how the website and its gadgets work, and why, one spec per topic,
each opening with a flowchart. Modelled on Sinoi the Fisherman's Tech Specs page (#314 there) and Deovandski.com's
/tech-specs/.

One source: content/tech-specs.json holds the words, the charts and which stats to show (its _about explains the
blocks). The page reads as a formal spec: a document table at the top (purpose, scope, status, conventions), then each
spec numbered, with its flowchart, its spec sheet (sources, code, what it publishes, what it saves) and its reasons. It is
linked from the header's main menu and the footer. The stats are counted here at every build (stats()), never typed, so the text stays free of numbers that
change. The flowcharts are the reusable FlowChart (tools/flow_chart.py, site/css/flow-chart.css); the page's own look
is site/css/tech-specs.css.

Called from tools/build.py: tech_specs.build(builder, build_module), after the other pages, so the page count is whole.
"""
import glob, json, os, re

import flow_chart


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


def _sheet(rows, esc, cls):
    """A spec sheet (and the document table): a label and its value per row. Values may hold HTML (<code>, <a>)."""
    return (f'<table class="{cls}"><tbody>'
            + ''.join(f'<tr><th scope="row">{esc(t)}</th><td>{d}</td></tr>' for t, d in rows) + '</tbody></table>')


def _md_text(html):
    """HTML allowed in a paragraph or a sheet's value, as Markdown: links and code kept, other tags dropped."""
    html = re.sub(r'<code[^>]*>([^<]*)</code>', r'`\1`', html)
    return re.sub(r'<a href="([^"]+)">([^<]+)</a>', r'[\2](\1)', re.sub(r'<(?!/?a\b)[^>]+>', '', html))


def _block(blk, esc):
    if 'chart' in blk:
        return flow_chart.render(blk['chart'])
    if 'p' in blk:
        return f'<p>{blk["p"]}</p>'
    if 'code' in blk:
        return f'<pre class="spec__code" translate="no"><code>{esc(blk["code"])}</code></pre>'
    if 'why' in blk:
        return '<dl class="spec__why">' + ''.join(f'<dt>{esc(t)}</dt><dd>{esc(d)}</dd>' for t, d in blk['why']) + '</dl>'
    if 'sheet' in blk:
        return _sheet(blk['sheet'], esc, 'spec__sheet')
    raise SystemExit(f'content/tech-specs.json: a block with none of chart, p, code, why or sheet: {sorted(blk)}')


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
    return '\n'.join(f'- **{t}**: {d}' for t, d in blk['why'])


def build(b, m):
    path = os.path.join(m.ROOT, 'content', 'tech-specs.json')
    if not os.path.exists(path):
        return
    T = json.load(open(path, encoding='utf-8'))
    esc = m.esc
    n = stats(b, m)
    p = m.Page('/tech-specs/', T['title'], 'About', desc=re.sub(r'<[^>]+>', '', T['lede']))
    p.sources.append('content/tech-specs.json')
    stat_html = ''.join(f'<li><b translate="no">{n[k]:,}</b><span>{esc(label)}</span></li>' for k, label in T['stats'] if k in n)
    body = [f'<section class="specs"><header class="specs__head"><p class="specs__kicker">{esc(T["kicker"])}</p>'
            f'<h1>{esc(T["title"])}</h1><p class="specs__lede">{esc(T["lede"])}</p><p>{T["intro"]}</p>'
            + (_sheet(T['doc'], esc, 'specs__doc') if T.get('doc') else '') + '</header>',
            f'<ul class="specs__stats">{stat_html}</ul>']   # the specs sheet is the page's own "On this page" list
    md = [f'# {T["title"]}', T['lede'], _md({'p': T['intro']})] + ([_md({'sheet': T['doc']})] if T.get('doc') else [])
    for i, s in enumerate(T['specs'], 1):
        body.append(f'<section class="spec" id="{esc(s["id"])}"><p class="spec__n" translate="no">SPEC {i:02d}</p>'
                    f'<h2>{esc(s["title"])}</h2>' + ''.join(_block(x, esc) for x in s['body']) + '</section>')
        md.append(f'## {s["title"]}')
        md += [_md(x) for x in s['body']]
        p.toc.append((s['id'], s['title'], 'public', 'entry'))
    body.append('</section>')
    p.html = ''.join(body)
    p.md_public = '\n\n'.join(md) + '\n'
    p.search.append({'t': T['title'], 'u': p.url, 's': 'About', 'x': p.desc, 'b': False})
    p.extra_css = ['/css/flow-chart.css', '/css/tech-specs.css']
    b.add(p)
