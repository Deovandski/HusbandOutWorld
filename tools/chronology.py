"""The Story Chronology (issue #202) and its reusable tree grid component.

One source: the author's workbook, Legacy/Behind The Scenes/Light Novel/Story Chronology.xlsx, one sheet per volume
("Vol 1" … "Vol 4"). Each sheet has a legend on top (two coloured notes: Soul Realm and Memory), a header row
(Chapter, Sub, Year, Day, Time, Location, Perspective, Participants), one row per sub, and a "# of Subs" total. A sub
whose date cells carry a legend's colour is that kind of sub. Nothing is copied into content/: the build reads the
workbook every time, so a date changed in the workbook is the date on the website.

Called from tools/build.py: chronology.read(path) gives the volumes, chronology.tabs(volumes, titles) turns them into
tabs for the grid, and chronology.markdown(volume) is the same volume as a Markdown table (for the Markdown twins).

Reusable component: tree_grid_html() (script site/js/tree-grid.js, styles site/css/tree-grid.css). Usage:

    tree_grid_html(uid='chrono', current='vol-2', label='Volume',
                   tabs=[{'id': 'vol-1', 'tab': 'Vol 1', 'title': 'Vol 1 - Failed Experiment', 'note': '28 subs',
                          'columns': ['Sub', 'Year', 'Day', 'Time', 'Location', 'Perspective', 'Participants'],
                          'groups': [{'title': 'Prologue', 'summary': ['2 subs', 'Paulin 14th'],
                                      'rows': [{'cells': ['1', '1039 A.G.', 'Paulin 14th', …]},
                                               {'cells': ['2', {'text': 'Soul Realm', 'span': 4}, 'Harry', '--'],
                                                'kind': 'dark'}]}]}],
                   legend=[{'kind': 'dark', 'title': 'Soul Realm.', 'text': '…'}],   # what a row's kind means
                   words={'expand': 'Expand all', 'collapse': 'Collapse all'},      # the interface words
                   open=True)                                                        # groups start open

- tabs: one grid per tab; `current` is the tab shown first. With one tab there is no tab row. A tab with 'html'
  in place of 'columns' and 'groups' shows that markup instead of a grid (the Vraki Calendar tab).
- groups: the tree. A group's title row opens and closes its rows; `summary` is shown beside the title.
- a cell is text, {'text', 'span'} to stretch over several columns, or {'text', 'attrs'} for a button carrying those
  attributes (for another script to act on: the Time cells carry data-time-keeper, which opens the Time Keeper).
  A row's `kind` ('dark' or 'muted') shades it the way the legend entry of that kind is shaded.
Everything is in the markup (so the translations reach it), it works several times on one page, and without JavaScript
every tab's grid is shown, one after the other, fully open.
"""
import html, re

WORDS = {'expand': 'Expand all', 'collapse': 'Collapse all'}
CHEVRON = ('<svg class="tree-grid__chevron" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">'
           '<path d="M3 6l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def esc(s):
    return html.escape(str(s), quote=True)


def tree_grid_html(uid, tabs, current='', label='', legend=(), words=None, open=True):
    """Reusable component: a grid with a tree (rows grouped under a title row that opens and closes them) and, when
    there is more than one, tabs above it. See the top of this file and of site/js/tree-grid.js."""
    w = dict(WORDS, **(words or {}))
    ids = [t['id'] for t in tabs]
    current = current if current in ids else (ids[0] if ids else '')
    out = [f'<div class="tree-grid" id="{esc(uid)}" data-tree-grid data-current="{esc(current)}"{"" if open else " data-start=\"closed\""}>']
    # the tab row and the tools are for the script: hidden until it is running
    bar = []
    if len(tabs) > 1:
        bar.append(f'<div class="tree-grid__tabs" role="tablist" aria-label="{esc(label)}">' + ''.join(
            f'<button type="button" role="tab" class="tree-grid__tab" id="{esc(uid)}-tab-{esc(t["id"])}" '
            f'aria-controls="{esc(uid)}-panel-{esc(t["id"])}" aria-selected="{"true" if t["id"] == current else "false"}" '
            f'data-tab="{esc(t["id"])}">{esc(t.get("tab") or t["title"])}</button>' for t in tabs) + '</div>')
    bar.append('<div class="tree-grid__tools">'
               f'<button type="button" class="tree-grid__tool" data-tree-grid-all="open">{esc(w["expand"])}</button>'
               f'<button type="button" class="tree-grid__tool" data-tree-grid-all="close">{esc(w["collapse"])}</button></div>')
    out.append(f'<div class="tree-grid__bar" hidden>{"".join(bar)}</div>')
    if legend:
        out.append('<ul class="tree-grid__legend">' + ''.join(
            f'<li class="tree-grid__key" data-kind="{esc(k["kind"])}"><span><strong>{esc(k["title"])}</strong> {esc(k.get("text", ""))}</span></li>'
            for k in legend) + '</ul>')
    for t in tabs:
        cols = t.get('columns', [])
        labelled = f' role="tabpanel" aria-labelledby="{esc(uid)}-tab-{esc(t["id"])}"' if len(tabs) > 1 else ''
        out.append(f'<section class="tree-grid__panel" id="{esc(uid)}-panel-{esc(t["id"])}" data-tab="{esc(t["id"])}"{labelled}>')
        note = f' <span class="tree-grid__note">{esc(t["note"])}</span>' if t.get('note') else ''
        out.append(f'<h3 class="tree-grid__title"><span>{esc(t["title"])}</span>{note}</h3>')
        if 'html' in t:   # a tab of its own making (the Vraki Calendar): no grid, so no tree
            out.append(f'<div class="tree-grid__free">{t["html"]}</div></section>')
            continue
        out.append('<div class="tree-grid__scroll"><table class="tree-grid__table"><thead><tr>'
                   + ''.join(f'<th scope="col">{esc(c)}</th>' for c in cols) + '</tr></thead>')
        for g in t['groups']:
            summary = ''.join(f'<span class="tree-grid__sum">{esc(s)}</span>' for s in g.get('summary', []) if s)
            out.append(f'<tbody class="tree-grid__group"><tr class="tree-grid__parent"><th scope="rowgroup" colspan="{len(cols)}">'
                       f'<span class="tree-grid__head"><span class="tree-grid__toggle" data-tree-grid-toggle>{CHEVRON}'
                       f'<span class="tree-grid__name">{esc(g["title"])}</span></span>{summary}</span></th></tr>')
            for r in g['rows']:
                tds = []
                for c in r['cells']:
                    if isinstance(c, dict) and c.get('attrs'):
                        attrs = ''.join(f' {esc(k)}="{esc(v)}"' for k, v in c['attrs'].items())
                        tds.append(f'<td><button type="button" class="tree-grid__cell-btn"{attrs}>{esc(c.get("text", ""))}</button></td>')
                    elif isinstance(c, dict):
                        tds.append(f'<td colspan="{int(c.get("span", 1))}" class="tree-grid__flag">{esc(c.get("text", ""))}</td>')
                    else:
                        tds.append(f'<td>{esc(c)}</td>')
                kind = f' data-kind="{esc(r["kind"])}"' if r.get('kind') else ''
                out.append(f'<tr class="tree-grid__row"{kind}>{"".join(tds)}</tr>')
            out.append('</tbody>')
        out.append('</table></div></section>')
    out.append('</div>')
    return ''.join(out)


# ---------------------------------------------------------------- the workbook

HEADER = ['Chapter', 'Sub', 'Year', 'Day', 'Time', 'Location', 'Perspective', 'Participants']


def _text(v):
    """A cell as the author typed it: whole numbers without '.0', no stray spaces."""
    if v is None:
        return ''
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return re.sub(r'\s+', ' ', str(v)).strip()


def _fill(cell):
    f = cell.fill
    if not f or f.fill_type != 'solid' or f.fgColor is None or f.fgColor.type != 'rgb':
        return ''
    return str(f.fgColor.rgb)[-6:].upper()


def _is_dark(rgb):
    r, g, b = (int(rgb[i:i + 2], 16) for i in (0, 2, 4))
    return (0.299 * r + 0.587 * g + 0.114 * b) < 96


def read(path):
    """The workbook as a list of volumes, in sheet order:
    {'sheet': 'Vol 1', 'legend': [{'kind', 'title', 'text'}], 'chapters': [{'title', 'subs': [{'sub', 'year', 'day',
    'time', 'location', 'perspective', 'participants', 'kind'}]}]}.
    `kind` is 'dark' (Soul Realm: the sub's date cells carry the dark legend colour), 'muted' (Memory: the lighter
    one) or ''. Stops with a clear message if a sheet doesn't have the expected header row."""
    import openpyxl  # only the build's chronology needs it
    wb = openpyxl.load_workbook(path)
    vols = []
    for ws in wb.worksheets:
        rows = list(ws.iter_rows())
        head = next((i for i, r in enumerate(rows) if [_text(c.value) for c in r[:len(HEADER)]] == HEADER), None)
        if head is None:
            raise SystemExit(f'{path}: sheet "{ws.title}" has no "{" | ".join(HEADER)}" header row')
        # the legend: coloured notes above the header (merged cells, so the text is in the first one)
        legend, colours = [], {}
        for r in rows[:head]:
            for c in r:
                t, rgb = _text(c.value), _fill(c)
                if t and rgb and rgb not in colours:
                    kind = 'dark' if _is_dark(rgb) else 'muted'
                    title, _, rest = t.partition('. ')
                    colours[rgb] = kind
                    legend.append({'kind': kind, 'title': title + '.' if rest else title, 'text': rest})
        chapters = []
        for r in rows[head + 1:]:
            v = [_text(c.value) for c in r[:len(HEADER)]]
            if not v[0] or v[0].lower().startswith('# of subs'):
                break
            kind = colours.get(_fill(r[2]), '')
            if kind == 'muted' and not any(v[2:6]):
                kind = ''
            sub = dict(zip(['sub', 'year', 'day', 'time', 'location', 'perspective', 'participants'], v[1:]), kind=kind)
            if not chapters or chapters[-1]['title'] != v[0]:
                chapters.append({'title': v[0], 'subs': []})
            chapters[-1]['subs'].append(sub)
        vols.append({'sheet': ws.title.strip(), 'legend': legend, 'chapters': chapters})
    return vols


def count(vol):
    return sum(len(c['subs']) for c in vol['chapters'])


def subs_word(n):
    return f'{n} sub' if n == 1 else f'{n} subs'


def _days(subs):
    """A chapter's days, each once, in the order the subs give them."""
    seen = []
    for s in subs:
        if s['day'] and s['day'] not in seen:
            seen.append(s['day'])
    return ', '.join(seen)


def tabs(vols, titles=None, times=()):
    """The volumes as tabs for tree_grid_html(): `titles` maps a sheet name ("Vol 1") to (id, full title). A Time that
    is one of `times` (the Time Keeper's half timehunks) becomes a button that opens the Time Keeper on it."""
    when = lambda t: {'text': t, 'attrs': {'data-time-keeper': t}} if t in times else t
    out = []
    for v in vols:
        tid, title = (titles or {}).get(v['sheet'], (re.sub(r'[^a-z0-9]+', '-', v['sheet'].lower()).strip('-'), v['sheet']))
        flags = {k['kind']: k['title'].rstrip('.') for k in v['legend']}
        groups = []
        for ch in v['chapters']:
            rows = []
            for s in ch['subs']:
                if s['kind'] == 'dark' and not any([s['year'], s['day'], s['time'], s['location']]):
                    cells = [s['sub'], {'text': flags.get('dark', ''), 'span': 4}, s['perspective'], s['participants']]
                else:
                    cells = [s['sub'], s['year'], s['day'], when(s['time']), s['location'], s['perspective'], s['participants']]
                rows.append({'cells': cells, 'kind': s['kind']})
            groups.append({'title': ch['title'], 'summary': [subs_word(len(ch['subs'])), _days(ch['subs'])], 'rows': rows})
        out.append({'id': tid, 'tab': v['sheet'], 'title': title, 'note': subs_word(count(v)), 'columns': HEADER[1:], 'groups': groups})
    return out


def markdown(vol, title=''):
    """One volume as a Markdown table, a row per sub, for the Markdown twins and llms files."""
    flags = {k['kind']: k['title'].rstrip('.') for k in vol['legend']}
    cell = lambda s: (s or '').replace('|', '\\|')
    lines = [f'### {title or vol["sheet"]}', '', '| ' + ' | '.join(HEADER) + ' |', '|' + '---|' * len(HEADER)]
    for ch in vol['chapters']:
        for s in ch['subs']:
            where = s['location'] or (flags.get('dark', '') if s['kind'] == 'dark' else '')
            note = f' ({flags["muted"]})' if s['kind'] == 'muted' and flags.get('muted') else ''
            lines.append('| ' + ' | '.join(cell(x) for x in [ch['title'], s['sub'], s['year'], s['day'], s['time'], where + note,
                                                             s['perspective'], s['participants']]) + ' |')
    lines += ['', f'{subs_word(count(vol))}.']
    if vol['legend']:
        lines += [''] + [f'- **{k["title"]}** {k["text"]}' for k in vol['legend']]
    return '\n'.join(lines)
