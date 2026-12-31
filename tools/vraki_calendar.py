"""The Vraki Calendar (issue #204): /lore/calendar/, the fifth tab of the Story Chronology, and the reusable year
calendar component behind both.

What is on it, all in Behind The Scenes and all gathered by the build, never typed into content/:
- the story: every sub of the Story Chronology workbook that has a date (tools/chronology.py);
- birthdays: the "Birthday" line of each Characters entry, shown every year from the year of birth on;
- every other date written in the World Lore docs (a month and a day; with no year it is shown every year);
- every date said inside the novels' text (a sub's own heading date is left to the story row above it);
- the years: every World Lore line that names a year but no day, listed above the calendar when that year is picked.
Each item carries the author's own line and a link back to where it is written.

The calendar itself (the months, how long each is, the weekdays, and the Earth date each month starts on) is read from
the author's workbook, Legacy/Behind The Scenes/Spreadsheets/World Calendar & UOM.xlsx, sheet "Gregorian Calendar
Comparison". Earth dates are counted on from each month's first day (one day per day). A year is exactly 73 weeks of
five days, so a date falls on the same weekday every year; when a doc names a weekday beside a date and it isn't the
one the count gives, the build prints a warning.

Called from tools/build.py: vraki_calendar.build(builder, build_module), after the World Lore pages are built.
content/site.json › "calendar" has the workbook, the page's words and the docs to read.

Reusable component: year_calendar_html() (script site/js/year-calendar.js, styles site/css/year-calendar.css). Usage:

    year_calendar_html(uid='vraki-calendar', year=1039,
        months=[{'name': 'Asa', 'note': 'Spring', 'days': 85, 'earth': '01-01'}, …],   # in order; 'earth' is MM-DD
        weekdays=['Freeday', 'Tollday', 'Sannday', 'Gannday', 'Forrday'], rest=[4],     # rest: the weekend's columns
        kinds=[('story', 'Story'), ('birthday', 'Birthday'), ('lore', 'World Lore'), ('said', 'Said in the story')],
        items=[{'kind': 'story', 'y': 1039, 'm': 2, 'd': 14, 'when': '1039 A.G. Paulin 14th', 'html': '…'},
               {'kind': 'birthday', 'y': 1023, 'm': 1, 'd': 33, 'repeat': True, 'when': …, 'html': …},   # every year from 1023
               {'kind': 'lore', 'y': None, 'm': 1, 'd': 1, 'repeat': True, …}],                          # every year
        years=[{'y': -5215, 'label': '~5,215 B.G.', 'html': '…'}],     # a year with no day: listed above the months
        eras=('A.G.', 'B.G.'), words={…})                              # the interface words (WORDS below)

Years are whole numbers: 1039 is 1039 A.G., 0 is 0 A.G., -855 is 855 B.G. Everything is in the markup (so the
translations reach it); without JavaScript both lists are shown in full, in date order.
"""
import datetime, html, os, re
from collections import Counter

import calendar_match
import chronology
import fast_tab

WORDS = {
    'prev': 'Previous year', 'next': 'Next year', 'jump': 'Jump to a year with something written on it',
    'legend': 'What the dots mean', 'year_title': 'In this year', 'list_year': 'Everything dated in this year',
    'list_all': 'Everything, in date order', 'whole': 'Show the whole year', 'earth': 'On Earth’s calendar:',
    'none_day': 'Nothing is written for this day.', 'none_year': 'Nothing is dated in this year.',
    'every': 'every year', 'count': 'things written',
}
MONTH_DAY = r'\b({months})\s+(\d{{1,3}})(?:st|nd|rd|th)?\b'
YEAR = re.compile(r'(~\s?)?(\d{1,3}(?:,\d{3})+|\d{1,5})\s*(A\.G\.?|B\.G\.?|B\.C\.?)')


def esc(s):
    return html.escape(str(s), quote=True)


# ---------------------------------------------------------------- the component

def year_calendar_html(uid, year, months, weekdays, items, years=(), kinds=(), rest=(), eras=('A.G.', 'B.G.'), words=None):
    """Reusable component: one year of a calendar with its own months and week, what is written on each day, and the
    years that only have a year. See the top of this file and of site/js/year-calendar.js."""
    w = dict(WORDS, **(words or {}))
    def era(y):
        return f'{y} {eras[0]}' if y >= 0 else f'{-y:,} {eras[1]}'
    notable = sorted({i['y'] for i in items if i.get('y') is not None} | {y['y'] for y in years})
    out = [f'<div class="year-calendar" id="{esc(uid)}" data-year-calendar data-year="{int(year)}" '
           f'data-eras="{esc("|".join(eras))}" data-rest="{esc(",".join(str(r) for r in rest))}">']
    out.append('<div class="year-calendar__bar" hidden>'
               f'<button type="button" class="year-calendar__step" data-yc-step="-1" aria-label="{esc(w["prev"])}" title="{esc(w["prev"])}">'
               '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M10 3L5 8l5 5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'
               f'<strong class="year-calendar__year" data-yc-year aria-live="polite" translate="no">{esc(era(year))}</strong>'
               f'<button type="button" class="year-calendar__step" data-yc-step="1" aria-label="{esc(w["next"])}" title="{esc(w["next"])}">'
               '<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M6 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'
               f'<label class="year-calendar__jump"><span>{esc(w["jump"])}</span><select data-yc-jump translate="no">'
               + ''.join(f'<option value="{y}"{" selected" if y == year else ""}>{esc(era(y))}</option>' for y in notable)
               + '</select></label></div>')
    if kinds:
        out.append(f'<ul class="year-calendar__legend" aria-label="{esc(w["legend"])}" hidden>'
                   + ''.join(f'<li><span class="year-calendar__dot" data-kind="{esc(k)}"></span><span>{esc(t)}</span></li>' for k, t in kinds) + '</ul>')
    names = dict(kinds)
    out.append(f'<section class="year-calendar__yearbox" data-yc-yearbox><h3 class="year-calendar__h">{esc(w["year_title"])}</h3>'
               '<ul class="year-calendar__years">'
               + ''.join(f'<li class="year-calendar__item" data-kind="year" data-y="{int(y["y"])}">'
                         f'<span class="year-calendar__when" translate="no">{esc(y["label"])}</span><div class="year-calendar__body">{y["html"]}</div></li>' for y in years)
               + '</ul></section>')
    cols = len(weekdays)
    grids = []
    for n, mo in enumerate(months, 1):
        note = f' <span class="year-calendar__note">{esc(mo["note"])}</span>' if mo.get('note') else ''
        grids.append(f'<section class="year-calendar__month" data-yc-month="{n}" data-days="{int(mo["days"])}" data-earth="{esc(mo.get("earth", ""))}">'
                     f'<h3 class="year-calendar__h"><span data-yc-month-name>{esc(mo["name"])}</span>{note}</h3>'
                     '<table class="year-calendar__grid"><thead><tr>'
                     + ''.join(f'<th scope="col"{" data-rest" if i in rest else ""}><span class="year-calendar__ab" aria-hidden="true" translate="no">{esc(d[:2])}</span><span class="year-calendar__wd" data-yc-weekday>{esc(d)}</span></th>' for i, d in enumerate(weekdays))
                     + f'</tr></thead><tbody data-cols="{cols}"></tbody></table></section>')
    out.append(f'<div class="year-calendar__months" data-yc-months hidden>{"".join(grids)}</div>')
    lis = []
    for i in items:
        y = '' if i.get('y') is None else f' data-y="{int(i["y"])}"'
        rep = ' data-repeat' if i.get('repeat') else ''
        tag = f'<span class="year-calendar__tag"><span class="year-calendar__dot" data-kind="{esc(i["kind"])}"></span>{esc(names.get(i["kind"], i["kind"]))}</span>'
        lis.append(f'<li class="year-calendar__item" data-kind="{esc(i["kind"])}"{y} data-m="{int(i["m"])}" data-d="{int(i["d"])}"{rep}>'
                   f'<span class="year-calendar__when">{esc(i["when"])}</span>{tag}<div class="year-calendar__body">{i["html"]}</div></li>')
    out.append('<section class="year-calendar__list" data-yc-list>'
               f'<h3 class="year-calendar__h" data-yc-title tabindex="-1"><span data-yc-title-all>{esc(w["list_all"])}</span>'
               f'<span data-yc-title-year hidden>{esc(w["list_year"])}</span><span data-yc-title-day hidden translate="no"></span></h3>'
               f'<p class="year-calendar__earth" data-yc-earth hidden><span>{esc(w["earth"])}</span> <strong data-yc-earth-date></strong></p>'
               f'<p class="year-calendar__tools" hidden data-yc-tools><button type="button" class="year-calendar__whole" data-yc-whole>{esc(w["whole"])}</button></p>'
               f'<ol class="year-calendar__items">{"".join(lis)}</ol>'
               f'<p class="year-calendar__none" data-yc-none="day" hidden>{esc(w["none_day"])}</p>'
               f'<p class="year-calendar__none" data-yc-none="year" hidden>{esc(w["none_year"])}</p>'
               f'<span data-yc-word="count" hidden>{esc(w["count"])}</span></section>')
    out.append('</div>')
    return ''.join(out)


# ---------------------------------------------------------------- the calendar, from the workbook

def spec(path, sheet='Gregorian Calendar Comparison'):
    """The year as the workbook lays it out: ({'name', 'note', 'days', 'earth': 'MM-DD'} per month, in order through
    the year; the weekdays, in order; the columns that are the weekend, by their fill)."""
    import openpyxl
    ws = openpyxl.load_workbook(path, data_only=True)[sheet]
    months, weekdays, rest = [], [], []
    for row in ws.iter_rows():
        for c in row:
            m = re.match(r'^\s*(\w+)\s*\(([^)]+)\)\s*$', str(c.value)) if isinstance(c.value, str) else None
            if not m or not isinstance(ws.cell(c.row + 2, c.column).value, (int, float)):
                continue
            heads = [str(ws.cell(c.row + 1, c.column + k).value or '').strip() for k in range(0, 40, 2)]
            heads = heads[:heads.index('')] if '' in heads else heads
            if not weekdays:
                weekdays = heads
            first, r, days = ws.cell(c.row + 2, c.column + 1).value, c.row + 2, 0
            while isinstance(ws.cell(r, c.column).value, (int, float)):
                for k in range(len(heads)):
                    v = ws.cell(r, c.column + 2 * k).value
                    if isinstance(v, (int, float)):
                        days = max(days, int(v))
                        fill = ws.cell(r, c.column + 2 * k).fill
                        if (fill is not None and fill.fill_type == 'solid' and isinstance(fill.fgColor.rgb, str)
                                and fill.fgColor.rgb[-6:].upper() not in ('FFFFFF', '000000') and k not in rest):
                            rest.append(k)
                r += 1
            if not isinstance(first, (datetime.date, datetime.datetime)):
                raise SystemExit(f'{path} › {sheet}: no Earth date beside day 1 of {m.group(1)}')
            months.append({'name': m.group(1), 'note': m.group(2).strip(), 'days': days, 'earth': first.strftime('%m-%d'), '_at': first.timetuple().tm_yday})
    months.sort(key=lambda mo: mo['_at'])
    if not months or len(weekdays) < 2:
        raise SystemExit(f'{path} › {sheet}: could not read the months and weekdays')
    return months, weekdays, rest


class Cal:
    """Dates in the docs' own words: 'Paulin 14th' <-> (month number, day), its day of the year and its weekday."""
    def __init__(self, months, weekdays):
        self.months, self.weekdays = months, weekdays
        self.num = {m['name'].lower(): i for i, m in enumerate(months, 1)}
        self.day = re.compile(MONTH_DAY.format(months='|'.join(re.escape(m['name']) for m in months)))
        # a year written right before the month: "1039 A.G. Paulin 14th", "1039 A.G Paulin 14th", "1023 Asa 39"
        self.dated = re.compile(r'(?:(~\s?)?(\d{1,3}(?:,\d{3})+|\d{1,5})\s*(A\.G\.?|B\.G\.?)?,?\s+)?' + self.day.pattern
                                + r'(?:,?\s+(\d{1,3}(?:,\d{3})+|\d{1,5})\s*(A\.G\.?|B\.G\.?))?')   # … or right after it: "Paulin 25 769 A.G"

    def doy(self, m, d):
        return sum(x['days'] for x in self.months[:m - 1]) + d

    def weekday(self, m, d):
        return self.weekdays[(self.doy(m, d) - 1) % len(self.weekdays)]

    def valid(self, m, d):
        return 1 <= d <= self.months[m - 1]['days']

    def find(self, text):
        """Every date in a text: (match, year or None, month, day). A bare number before the month is a year only
        when it has three digits or more (so "sub 2 Paulin 5th" doesn't become the year 2)."""
        out = []
        for mt in self.dated.finditer(text):
            num, era_, mo, day = mt.group(2), mt.group(3), mt.group(4), int(mt.group(5))
            y = None
            if not (num and (era_ or len(num.replace(',', '')) >= 3)) and mt.group(6):
                num, era_ = mt.group(6), mt.group(7)
            if num and (era_ or len(num.replace(',', '')) >= 3):
                y = int(num.replace(',', ''))
                if era_ and era_.upper().startswith('B'):
                    y = -y
            m = self.num[mo.lower()]
            if self.valid(m, day):
                out.append((mt, y, m, day))
        return out

    def weekday_named(self, text, mt):
        """The weekday a doc writes right beside a date ("Paulin 14th, Gannday", "a Gannday, Paulin 84th"), if any."""
        around = text[max(0, mt.start() - 22):mt.start()] + ' | ' + text[mt.end():mt.end() + 14]
        for wd in self.weekdays:
            if re.search(rf'\b{re.escape(wd)}\b', around, re.I):
                return wd
        return None


def plain(md):
    """A Markdown line as plain text, in the author's words: no bullets, emphasis marks, escapes, pictures or link targets."""
    s = re.sub(r'!\[[^\]]*\](\([^)]*\)|\[[^\]]*\])', '', md)
    s = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', s)
    s = re.sub(r'^\s*(?:[*\-+]|#+|\d+\.)\s+', '', s)
    s = re.sub(r'\\([\\`*_{}\[\]()#+\-.!~>|])', r'\1', s)
    s = re.sub(r'(\*\*|__|\*|_(?=\w)|(?<=\w)_)', '', s)
    return re.sub(r'\s+', ' ', s).strip()


def sentence(text, start, end, limit=260):
    """The sentence around text[start:end], cut at sentence ends (or at `limit` characters, with …)."""
    a = max(text.rfind('. ', 0, start), text.rfind('! ', 0, start), text.rfind('? ', 0, start), text.rfind('” ', 0, start))
    a = 0 if a < 0 else a + 2
    ends = [x for x in (text.find('. ', end), text.find('! ', end), text.find('? ', end)) if x >= 0]
    b = min(ends) + 1 if ends else len(text)
    s = text[a:b].strip()
    if len(s) > limit:
        lo = max(a, start - limit // 2)
        if lo > a:
            lo = text.find(' ', lo) + 1 or lo   # start on a whole word
        hi = min(b, lo + limit)
        if hi < b:
            hi = text.rfind(' ', lo, hi) if text.rfind(' ', lo, hi) > end else hi
        s = ('…' if lo > a else '') + text[lo:hi].strip() + ('…' if hi < b else '')
    return s


def chapter_key(title, roman):
    t = title.strip().lower()
    m = re.match(r'chapter\s+([ivxlc]+|\d+)\b', t)
    if m:
        return ('ch', int(m.group(1)) if m.group(1).isdigit() else roman(m.group(1)))
    return ('x', re.sub(r'[^a-z]', '', t.split(' - ')[0]))


def docs(m, cfg):
    """The notes the calendar reads, from the patterns in content/site.json › "calendar" › "docs"."""
    import glob
    out = []
    for pattern in cfg.get('docs', []):
        for path in sorted(glob.glob(os.path.join(glob.escape(m.BTS), pattern))):
            if path not in out:
                out.append(path)
    return out


def gather(b, m, cal, cfg):
    """Everything dated: (items with a day, items with a year only, warnings)."""
    BTS, rel = m.BTS, m.rel
    items, years, warn = [], [], []
    era = lambda y: f'{y} A.G.' if y >= 0 else f'{-y:,} B.G.'
    when = lambda y, mo, d, src: src or ((f'{era(y)} ' if y is not None else '') + f'{cal.months[mo - 1]["name"]} {d}')
    def link(url, text):
        """A label like 'Characters › Harry Sanbi', linked. Each part is its own element, so a translation of a page,
        an entry or a chapter is written once and reused; a part that is only a number is left as it is."""
        def part(x):
            if x.startswith('\x00'):   # a heading inside the author's raw notes: kept in his words, like the notes
                return f'<span translate="no" lang="en">{esc(x[1:])}</span>'
            return f'<span translate="no">{esc(x)}</span>' if not re.search(r'[^\W\d_]', x) else f'<span>{esc(x)}</span>'
        parts = ' › '.join(part(x) for x in text.split(' › '))
        return f'<a href="{esc(url)}">{parts}</a>' if url else f'<span>{parts}</span>'

    def check(text, mt, mo, d, where):
        named = cal.weekday_named(text, mt)
        if named and named.lower() != cal.weekday(mo, d).lower():
            warn.append(f'{where}: "{mt.group(0)}" is written as a {named}, but the calendar makes it a {cal.weekday(mo, d)}')

    # the pages and entries of the World Lore, to link back to
    lore = {}
    for p in b.pages:
        if p.url.startswith('/lore/'):
            for src in p.sources:
                lore.setdefault(src, p)
    def entry_url(p, title):
        key = m.norm(title)
        hit = next((s for s in p.search if not s.get('sub') and m.norm(s['t']) == key), None) if key else None
        return hit['u'] if hit else p.url

    # 1. the story: the Story Chronology workbook
    c = b.chronology()
    toc = getattr(b, 'novel_toc', {})
    vol_year, sub_day = {}, {}
    for vol in c['vols']:
        slug, title = c['titles'].get(vol['sheet'], ('', vol['sheet']))
        ys = Counter()
        chapters = {chapter_key(t, m.roman): u for u, t, _ in toc.get(slug, [])}
        for ch in vol['chapters']:
            for s in ch['subs']:
                found = cal.find(f'{s["year"]} {s["day"]}')
                if not found:
                    continue
                _, y, mo, d = found[0]
                if y is None:
                    continue
                if s['kind'] != 'muted':
                    ys[y] += 1
                    sub_day[(slug, chapter_key(ch['title'], m.roman), s['sub'])] = (mo, d)
                url = chapters.get(chapter_key(ch['title'], m.roman))
                target = f'{url}#part-{s["sub"]}' if url else ''
                head = link(target, f'{title} › {ch["title"]} › {s["sub"]}')
                memory = next((k['title'].rstrip('.') for k in vol['legend'] if k['kind'] == 'muted'), '') if s['kind'] == 'muted' else ''
                time = (f'<button type="button" class="year-calendar__time" data-time-keeper="{esc(s["time"])}">{esc(s["time"])}</button>'
                        if s['time'] in m.TIME_HUNKS else esc(s['time']))
                facts = [f'<span>{time}</span>' if s['time'] else '', f'<span>{esc(s["location"])}</span>' if s['location'] else '']
                who = [f'<span><span>{esc(chronology.HEADER[6])}</span>: <span>{esc(s["perspective"])}</span></span>' if s['perspective'] else '',
                       f'<span><span>{esc(chronology.HEADER[7])}</span>: <span>{esc(s["participants"])}</span></span>' if s['participants'] and s['participants'] != '--' else '']
                items.append({'kind': 'story', 'y': y, 'm': mo, 'd': d, 'when': when(y, mo, d, f'{s["year"]} {s["day"]}'),
                              'html': f'<p class="year-calendar__line">{head}' + (f' <em class="year-calendar__flag">{esc(memory)}</em>' if memory else '') + '</p>'
                                      f'<p class="year-calendar__facts">{"".join(x for x in facts if x)}</p>'
                                      f'<p class="year-calendar__facts">{"".join(x for x in who if x)}</p>'})
        if ys:
            vol_year[slug] = ys.most_common(1)[0][0]

    # 2. the World Lore docs: birthdays, every other date, and the lines that only name a year
    skip_year = [re.compile(x, re.I) for x in cfg.get('skip_year_lines', [])]
    every = re.compile(cfg.get('yearly_words', r'\b(every|annual|annually|yearly|each year)\b'), re.I)
    for path in docs(m, cfg):
        p = lore.get(rel(path))
        blocks, _ = m.parse_lore(path)
        name = p.title if p else os.path.splitext(os.path.basename(path))[0]
        for blk in blocks:
            url = entry_url(p, blk['title']) if p else ''
            where = f'{name} › {blk["title"]}' if blk['title'] else name
            lines = blk['body'].split('\n')
            heads, parents = [], []
            head, stack = '', []
            for line in lines:
                hm = re.match(r'^\s*(?:[*\-+]\s+)?#{2,6}\s+(.*)$', line)
                if hm and plain(hm.group(1)):
                    head, stack = plain(hm.group(1)), []
                indent = len(line) - len(line.lstrip(' '))
                while stack and stack[-1][0] >= indent:
                    stack.pop()
                heads.append(head)
                parents.append(stack[-1][1] if stack else '')
                if re.match(r'^\s*[*\-+]\s+\S', line) and not hm:
                    stack.append((indent, plain(line)))
            def told(i):
                """A line in the author's words, with the bullet it hangs under when it is too short to stand alone."""
                text = plain(lines[i])
                up = parents[i].rstrip(':')
                return f'{up}: {text}' if up and len(text) < 60 and len(up) < 80 else text
            def spot(i):
                return f'{where} › \x00{heads[i]}' if heads[i] and m.norm(heads[i]) != m.norm(blk['title']) else where
            born = None
            for i, line in enumerate(lines):
                if re.search(r'\*\*Birthday\*\*', line):
                    for nxt in lines[i:i + 3]:
                        got = cal.find(plain(nxt))
                        if got and got[0][1] is not None:
                            _, y, mo, d = got[0]
                            born = (y, mo, d)
                            text = plain(nxt)
                            items.append({'kind': 'birthday', 'y': y, 'm': mo, 'd': d, 'repeat': True, 'when': when(y, mo, d, ''),
                                          'html': f'<p class="year-calendar__line">{link(url, blk["title"])}</p><p class="year-calendar__quote" translate="no" lang="en" dir="ltr">{esc(text)}</p>'})
                            break
                    break
            done = set()
            for i, line in enumerate(lines):
                text = plain(line)
                if not text or re.search(r'\*\*Birthday\*\*', line):
                    continue
                found = cal.find(text)
                full = told(i)
                for mt, y, mo, d in found:
                    if born and (mo, d) == born[1:] and (y is None or y == born[0]):
                        continue   # the birthday again, in the entry's own description
                    if (y, mo, d, full) in done:
                        continue
                    done.add((y, mo, d, full))
                    check(text, mt, mo, d, where)
                    yearly = y is None and bool(every.search(text))
                    note = ''
                    if y is None and not yearly:   # no year written and not a yearly thing: shown in the story's year, and said so
                        y, note = cfg.get('year', 1039), f' <em class="year-calendar__flag">{esc(cfg.get("no_year", "No year is written"))}</em>'
                    items.append({'kind': 'lore', 'y': y, 'm': mo, 'd': d, 'repeat': yearly, 'when': when(None if yearly or note else y, mo, d, ''),
                                  'html': f'<p class="year-calendar__line">{link(url, spot(i))}{note}</p><p class="year-calendar__quote" translate="no" lang="en" dir="ltr">{esc(full)}</p>'})
                if found or any(rx.search(text) for rx in skip_year):
                    continue
                seen = set()
                for ym in YEAR.finditer(text):
                    y = int(ym.group(2).replace(',', ''))
                    y = -y if ym.group(3).upper().startswith('B') else y
                    if y in seen or (y, full) in done:
                        continue
                    seen.add(y)
                    done.add((y, full))
                    years.append({'y': y, 'label': ('~' if ym.group(1) else '') + era(y),
                                  'html': f'<p class="year-calendar__line">{link(url, spot(i))}</p><p class="year-calendar__quote" translate="no" lang="en" dir="ltr">{esc(full)}</p>'})

    # 3. dates said inside the novels' text (a sub's own heading date is the story row above)
    for v in m.CFG['volumes']:
        if v['slug'] not in toc:
            continue
        urls = {chapter_key(t, m.roman): u for u, t, _ in toc[v['slug']]}
        _, _, _, _, chapters = b.parse_volume(v)
        for ch in chapters:
            key = chapter_key(ch['title'], m.roman)
            for s in ch['subs']:
                text = plain(' '.join(l for l in s['lines'] if l.strip()))
                own = sub_day.get((v['slug'], key, str(s['n'])))
                seen = set()
                for mt, y, mo, d in cal.find(text):
                    where = f'{v["title"]} › {ch["title"]} › {s["n"]}'
                    check(text, mt, mo, d, where)
                    if (mo, d) == own or (mo, d) in seen:
                        continue
                    seen.add((mo, d))
                    y = y if y is not None else vol_year.get(v['slug'])
                    if y is None:
                        continue
                    url = urls.get(key)
                    target = f'{url}#part-{s["n"]}' if url else ''
                    items.append({'kind': 'said', 'y': y, 'm': mo, 'd': d, 'when': when(y, mo, d, ''),
                                  'html': f'<p class="year-calendar__line">{link(target, where)}</p>'
                                          f'<p class="year-calendar__quote" translate="no" lang="en" dir="ltr">{esc(sentence(text, mt.start(), mt.end()))}</p>'})
    order = {'story': 0, 'birthday': 1, 'lore': 2, 'said': 3}
    items.sort(key=lambda i: (i['y'] if i['y'] is not None else -10**9, cal.doy(i['m'], i['d']), order.get(i['kind'], 9)))
    years.sort(key=lambda y: y['y'])
    return items, years, warn


def markdown(items, years, kinds):
    names = dict(kinds)
    text = lambda h: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
    out = ['## Dated', '']
    out += [f'- **{i["when"]}**' + (' (every year)' if i.get('repeat') else '') + f' · {names.get(i["kind"], i["kind"])}: {text(i["html"])}' for i in items]
    out += ['', '## Years', '']
    out += [f'- **{y["label"]}**: {text(y["html"])}' for y in years]
    return '\n'.join(out)


def build(b, m):
    cfg = m.CFG.get('calendar')
    if not cfg:
        return
    months, weekdays, rest = spec(os.path.join(m.ROOT, cfg['workbook']), cfg.get('sheet', 'Gregorian Calendar Comparison'))
    cal = Cal(months, weekdays)
    items, years, warn = gather(b, m, cal, cfg)
    for wline in warn:
        print('warning: Vraki Calendar:', wline)
    kinds = [(k, cfg['kinds'][k]) for k in ('story', 'birthday', 'lore', 'said') if k in cfg.get('kinds', {})]
    grid = year_calendar_html('vraki-calendar', cfg.get('year', 1039), months, weekdays, items, years, kinds=kinds, rest=rest,
                              words=cfg.get('words'))
    url = cfg.get('url', '/lore/calendar/')
    p = m.Page(url, cfg.get('title', 'Vraki Calendar'), 'World Lore')
    book = os.path.join(m.ROOT, cfg['workbook'])
    p.sources = [m.rel(book), m.rel(b.chronology()['path'])] + [m.rel(d) for d in docs(m, cfg)]
    lede = cfg.get('lede', '')
    match = cfg.get('match')   # the FastTab with the Gregorian calendar beside it, its years lined up as the Bahyum-meter's
    beside = match_md = ''
    if match:
        body = (f'<p>{esc(match["lede"])}</p>'
                + calendar_match.calendar_match_html(f'{match["id"]}-match', months, weekdays, rest, epoch=tuple(m.CFG['castle_mood']['epoch']))
                + f'<p class="src">{esc(match["source"])} <a href="{m.gh_link(book)}" translate="no">{esc(m.rel(book))}</a></p>')
        beside = fast_tab.fast_tab_html(match['title'], body, id=match['id'], summary=match['summary'])
        match_md = f'## {match["title"]}\n\n{match["lede"]}\n\n{calendar_match.markdown(months)}\n\n'
    p.html = (f'<p class="lede">{esc(lede)}</p>'
              f'<p class="layer public-only notice">{esc(cfg.get("public_note", ""))} <button class="linklike" data-go-bts>Behind The Scenes</button></p>'
              f'<div class="layer bts"><p class="bts-label">Behind the Scenes</p><p class="muted">{esc(cfg.get("hint", ""))}</p>{beside}{grid}'
              f'<p class="src">Gathered by the build from the author\'s workbooks and notes, in his own words: '
              f'<a href="{m.gh_link(b.chronology()["path"])}" translate="no">{esc(m.rel(b.chronology()["path"]))}</a>, '
              f'<a href="{m.gh_link(book)}" translate="no">{esc(m.rel(book))}</a> and the World Lore docs listed below.</p></div>')
    p.desc = cfg.get('desc', lede)
    p.md_public = f'# {p.title}\n\n{lede}\n\n{cfg.get("public_note", "")}\n'
    p.md_bts = match_md + markdown(items, years, kinds)
    p.search.append({'t': p.title, 'u': url, 's': 'World Lore', 'x': p.desc, 'b': False})
    if match:
        p.search.append({'t': match['title'], 'u': f'{url}#{match["id"]}', 's': 'World Lore', 'xb': match['lede'], 'b': True})
    p.extra_css = ['/css/year-calendar.css'] + (['/css/fast-tab.css', '/css/calendar-match.css'] if match else [])
    p.extra_js = ['/js/year-calendar.js'] + (['/js/fast-tab.js', '/js/calendar-match.js'] if match else [])
    b.add(p)
    b.vraki_calendar = {'url': url, 'items': len(items), 'years': len(years)}
    # linked from Time, Calendar & Units (the author's answer, #204)
    for page in b.pages:
        if page.url == cfg.get('link_from'):
            page.html = (f'<p class="calendar-open"><a href="{esc(url)}">{esc(cfg.get("link_text", "Open the Vraki Calendar"))}</a>'
                         f'{esc(cfg.get("link_note", ""))}</p>') + page.html
            page.md_public += f'\n\n[{cfg.get("link_text", "Open the Vraki Calendar")}]({url}index.md){cfg.get("link_note", "")}\n'
    counts = Counter(i['kind'] for i in items)
    print(f'vraki calendar: {len(items)} dated ({", ".join(f"{v} {k}" for k, v in counts.items())}), {len(years)} year lines, {len(warn)} warnings')
