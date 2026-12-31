"""Today's Bahyum-meter (issue #464): the mood meter of Bahyum's Moody Castle, in the bottom left corner of every page,
a reusable component like the Time Keeper. It was called Today's Castle Mood until 2026-12-23, when Deovandski renamed
it; its files, classes and addresses keep the old name (castle-mood), because other sites load them.

The lore (Legacy/Behind The Scenes/World Lore/Land.md › Bahyum › Moody Castle): "In the nearby village (of the same
name), a tracker is updated daily with how moody the castle is", "Today's Bahyum-meter", pictured as a sign like a
fire danger sign. Deovandski's look (#464): a green wood board and a black metal pointer, a simple UV-like meter.

The same meter for everyone, everywhere: the mood is worked out from the Vraki date alone, and the Vraki date from
the UTC date (never the reader's own clock or time zone), so it changes at midnight UTC. Under the Vraki date the panel
shows today's date on Earth, also in UTC (Deovandski, 2026-12-31), except where the sign follows a map's day.

UTC date to Vraki date (#464: "Line up 1093 A.G. to 2019, the year the story was created"): the author's workbook
lines the year up day by day with 2019 (Legacy/Behind The Scenes/Spreadsheets/World Calendar & UOM.xlsx, sheet
"Gregorian Calendar Comparison": Asa 1 is January 1, Adrian 85 is December 31; a Vraki year is 365 days, 73 weeks of
five). Earth year Y is Vraki year 1093 + (Y - 2019). Leap days are left out: February 29 is the same Vraki day as
February 28, and the days after it line up as in a common year.

The mood (one number from 0, calmest, to 1, the worst): smooth noise over the days. Every Vraki week (each Freeday,
counted from 0 A.G. Asa 1) gets a value from a fixed hash of its number, and the days between ease from one week's
value to the next, so a bad mood builds and lingers over a few days (Arc #5: "The castle mood went to maximum a few
days ago"). The meter shows it as one of 5 bands, as on the sign: band = min(5, floor(mood * 5) + 1).
    day   = year * 365 + (day of the year - 1)                    the day's number from 0 A.G. Asa 1 (years before
                                                                  0 A.G. are negative)
    week  = floor(day / 5), f = (day - week * 5) / 5
    mood  = h(week) + (h(week + 1) - h(week)) * f * f * (3 - 2 * f)
    h(k)  = lowbias32(k mod 2^32) / 2^32, where lowbias32(x): x ^= x >> 16; x *= 0x7feb352d; x ^= x >> 15;
            x *= 0x846ca68b; x ^= x >> 16 (32-bit unsigned arithmetic)
The same steps are in site/js/castle-mood.js and in /data/castle-mood.json, so a game or another site works out the
same mood for the same day.

Called from tools/build.py: castle_mood_html() writes the markup on every page; share() publishes it under /data/;
build() writes the page that explains the five statuses (/lore/bahyum-meter/), which today's status links to.

Reusable component: castle_mood_html() (script site/js/castle-mood.js, styles site/css/castle-mood.css). Usage:

    castle_mood_html(months=[{'name': 'Asa', 'days': 85}, …],       # the Vraki year, in order (365 days)
                     weekdays=['Freeday', …],                         # in order; Asa 1 of 0 A.G. is the first
                     colors=['#3aa655', '#2f7fd8', '#f2d02e', '#f08a24', '#d8342c'],   # the bands, calmest first
                     names=['Good Mood', 'Restless', 'Moody', 'Bad Mood', 'Furious'],  # their names, the statuses: each has a lettering of its own in castle-mood.css
                     epoch=(2019, 1093),                              # the Earth year that lines up with that Vraki year
                     about=('/lore/bahyum-meter/', 'What each mood means'),   # the page that explains the statuses: the status links to its #status-<n> (left out: no link)
                     words={…},                                       # the interface words (WORDS below has them all)
                     place='inline',                                  # where it is written, not in the corner
                     layer='bts',                                     # data-layer on the root: the site hides a bts one in Public (left out: shown in both)
                     credit='<a href="…">…</a>')                      # one more small line at the foot of the panel

Other sites: share() below publishes the finished meter under /data/ (castle-mood.html, castle-mood.<code>.html,
castle-mood.json, castle-mood-example.html), the same way as the Time Keeper (#216). How to use it there: "ON ANOTHER
SITE" at the top of site/js/castle-mood.js.
"""
import datetime, html, json, os, re

WORDS = {
    'title': 'Today’s Bahyum-meter',
    'open': 'Today’s Bahyum-meter, the mood of the Moody Castle',
    'close': 'Close',
    'date': '{weekday}, {year} A.G. {month} {day}',
}
COLORS = ['#3aa655', '#2f7fd8', '#f2d02e', '#f08a24', '#d8342c']
NAMES = ['Good Mood', 'Restless', 'Moody', 'Bad Mood', 'Furious']   # Deovandski's names, calmest first (#464)


def esc(s):
    return html.escape(str(s), quote=True)


# --------------------------------------------------------------------------- the converter and the mood (one source of the steps: the top of this file)

def vraki_date(when, months, epoch=(2019, 1093)):
    """A UTC date or datetime as a Vraki date: {'year', 'month' (1-based), 'name', 'day', 'doy'}."""
    d = when.date() if isinstance(when, datetime.datetime) else when
    doy = d.timetuple().tm_yday
    leap = d.year % 4 == 0 and (d.year % 100 != 0 or d.year % 400 == 0)
    if leap and doy >= 60:   # February 29 (day 60) is February 28's day; the days after it line up as in a common year
        doy -= 1
    year = epoch[1] + (d.year - epoch[0])
    left = doy
    for i, m in enumerate(months, 1):
        if left <= m['days']:
            return {'year': year, 'month': i, 'name': m['name'], 'day': left, 'doy': doy}
        left -= m['days']
    raise ValueError(f'the Vraki months add up to {sum(m["days"] for m in months)} days, not 365')


def _lowbias32(x):
    x &= 0xffffffff
    x ^= x >> 16
    x = (x * 0x7feb352d) & 0xffffffff
    x ^= x >> 15
    x = (x * 0x846ca68b) & 0xffffffff
    x ^= x >> 16
    return x


def mood(year, doy, length=365, week=5, bands=5):
    """The castle's mood on a Vraki day: (mood from 0 to 1, band from 1 to `bands`)."""
    day = year * length + (doy - 1)
    k = day // week
    f = (day - k * week) / week
    a, b = _lowbias32(k) / 2 ** 32, _lowbias32(k + 1) / 2 ** 32
    m = a + (b - a) * f * f * (3 - 2 * f)
    return m, min(bands, int(m * bands) + 1)


# --------------------------------------------------------------------------- the markup

def _dial(colors, uid):
    """The meter's face: a half circle of bands, calmest on the left, and the black metal pointer (pointing up until
    the script turns it)."""
    import math
    n = len(colors)
    cx, cy, ro, ri = 100, 100, 86, 30
    def pt(a, r):
        t = math.radians(180 + 180 * a)
        return f'{cx + r * math.cos(t):.1f} {cy + r * math.sin(t):.1f}'
    wedges = ''.join(f'<path d="M{pt(i / n, ri)}L{pt(i / n, ro)}A{ro} {ro} 0 0 1 {pt((i + 1) / n, ro)}L{pt((i + 1) / n, ri)}'
                     f'A{ri} {ri} 0 0 0 {pt(i / n, ri)}Z" fill="{esc(c)}" style="--cm-band:{esc(c)}" data-cm-band="{i + 1}"/>' for i, c in enumerate(colors))
    return (f'<svg class="castle-mood__dial" viewBox="0 0 200 112" aria-hidden="true" focusable="false">'
            f'<defs><linearGradient id="{uid}-metal" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" stop-color="#050505"/><stop offset=".45" stop-color="#3b3b3b"/><stop offset=".55" stop-color="#1c1c1c"/>'
            '<stop offset="1" stop-color="#000"/></linearGradient>'
            f'<radialGradient id="{uid}-hub" cx=".35" cy=".35" r=".7"><stop offset="0" stop-color="#8a8a8a"/>'
            '<stop offset=".35" stop-color="#2a2a2a"/><stop offset="1" stop-color="#050505"/></radialGradient></defs>'
            f'<path d="M{cx - ro - 5} {cy}A{ro + 5} {ro + 5} 0 0 1 {cx + ro + 5} {cy}Z" class="castle-mood__rim"/>'
            f'<g class="castle-mood__bands">{wedges}</g>'
            f'<g class="castle-mood__pointer" style="transform:rotate(0deg)">'
            f'<path d="M{cx - 5} {cy}L{cx - 1.6} {cy - 80}L{cx} {cy - 84}L{cx + 1.6} {cy - 80}L{cx + 5} {cy}Z" fill="url(#{uid}-metal)" stroke="#000" stroke-width=".8"/>'
            f'</g><circle cx="{cx}" cy="{cy}" r="9" fill="url(#{uid}-hub)" stroke="#000" stroke-width="1"/>'
            f'<circle cx="{cx - 2.5}" cy="{cy - 2.5}" r="2" fill="#bdbdbd" opacity=".55"/></svg>')


def castle_mood_html(months, weekdays, colors=COLORS, epoch=(2019, 1093), about=None, words=None, place=None, layer=None, credit='', uid='castle-mood',
                     names=NAMES):
    """Reusable component: Today's Bahyum-meter, its small sign in the corner and its panel. See the top of this file
    and of site/js/castle-mood.js."""
    w = dict(WORDS, **(words or {}))
    if sum(m['days'] for m in months) != 365:
        raise SystemExit(f'castle mood: the Vraki months add up to {sum(m["days"] for m in months)} days, not 365')
    month_list = ''.join(f'<li data-days="{int(m["days"])}">{esc(m["name"])}</li>' for m in months)
    day_list = ''.join(f'<li>{esc(d)}</li>' for d in weekdays)
    if len(names) != len(colors):
        raise SystemExit(f'castle mood: {len(names)} band names for {len(colors)} bands')
    name_list = f'<ol class="castle-mood__names" hidden>' + ''.join(f'<li>{esc(n)}</li>' for n in names) + '</ol>'
    status = (f'<a class="castle-mood__status" data-cm-name href="{esc(about[0])}" title="{esc(about[1])}" rel="noopener"></a>' if about
              else '<strong class="castle-mood__status" data-cm-name></strong>')
    attrs = (f' data-epoch="{int(epoch[0])},{int(epoch[1])}"' + (f' data-place="{esc(place)}"' if place else '')
             + (f' data-layer="{esc(layer)}"' if layer else ''))
    return (f'<div class="castle-mood" data-castle-mood-root{attrs} data-no-zoom>'
            f'<button type="button" class="castle-mood__btn" aria-expanded="false" aria-controls="{uid}-panel" '
            f'aria-label="{esc(w["open"])}" title="{esc(w["title"])}">'
            f'<span class="castle-mood__board castle-mood__board--small">{_dial(colors, uid + "-s")}</span></button>'
            f'<div class="castle-mood__panel" id="{uid}-panel" role="dialog" aria-label="{esc(w["title"])}" hidden>'
            f'<div class="castle-mood__top"><button type="button" class="castle-mood__close" aria-label="{esc(w["close"])}">'
            '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M6.4 5 12 10.6 17.6 5 19 6.4 13.4 12l5.6 5.6-1.4 1.4-5.6-5.6L6.4 19 5 17.6l5.6-5.6L5 6.4 6.4 5Z"/></svg></button></div>'
            f'<div class="castle-mood__board"><h2 class="castle-mood__title">{esc(w["title"])}</h2>{_dial(colors, uid + "-b")}'
            '</div>'
            '<p class="castle-mood__say" aria-live="polite">' + status + ' <span data-cm-date></span></p>'
            '<p class="castle-mood__earth" hidden><time data-cm-earth></time> <span translate="no">(UTC)</span></p>'
            + (f'<p class="castle-mood__from">{credit}</p>' if credit else '')
            + f'<div data-cm-words hidden><span data-w="date">{esc(w["date"])}</span></div>'
            f'{name_list}<ol class="castle-mood__months" hidden>{month_list}</ol><ol class="castle-mood__weekdays" hidden>{day_list}</ol>'
            '</div></div>')


# --------------------------------------------------------------------------- the page that explains the statuses

def _entry(b, url):
    """(the public text, the Behind The Scenes text) of a World Lore entry, as its own page shows them (HTML)."""
    page_url, _, anchor = url.partition('#')
    p = next((p for p in b.pages if p.url == page_url), None)
    sec = re.search(rf'<section class="entry[^"]*" id="{re.escape(anchor)}">(.*?)</section>', p.html, re.S) if p else None
    public = re.search(r'<div class="layer public">(.*?)<p class="src src-pub">', sec.group(1), re.S) if sec else None
    if not public:
        raise SystemExit(f'castle mood: no World Lore entry with a public text at {url} (content/site.json › castle_mood › guide)')
    bts = re.search(r'<div class="layer bts"><p class="bts-label">.*?</p>(.*?)<p class="abridged-note">', sec.group(1), re.S)
    return public.group(1).strip(), bts.group(1).strip() if bts else ''


def _castle(b, C):
    """What the page tells about the castle: the World Lore's text, never a copy of it."""
    public, bts = _entry(b, C['entry'])
    # of the notes, the entry's opening and the castle's own part, up to the pictures it was inspired by
    opening = bts.split('<h4')[0]
    part = re.search(rf'<h4 id="{re.escape(C["part"])}">.*?</h4>(.*?)(?=<p><strong>Visual reference|<h4|$)', bts, re.S)
    if not part:
        raise SystemExit(f'castle mood: no part "{C["part"]}" in the notes of {C["entry"]} (content/site.json › castle_mood › guide)')
    return {'title': C['title'], 'html': public, 'btsHtml': (opening + part.group(1)).strip(), 'abridged': C['abridged'],
            'url': C['entry'], 'more': C['more'], 'insideTitle': C['inside_title'],
            'inside': [{'name': x['name'], 'url': x['entry'], 'html': _entry(b, x['entry'])[0], 'more': C['inside_more'].replace('{name}', x['name'])}
                       for x in C['inside']]}


def _plain(text):
    """HTML paragraphs as plain ones, for the Markdown twin."""
    paragraphs = (html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<p>(.*?)</p>', text, re.S))
    return '\n\n'.join(x for x in paragraphs if x)


def build(b, m):
    """/lore/bahyum-meter/: each status in its own lettering, and what it means ("guide" in "castle_mood", content/site.json),
    then the past weeks as a graph, and the castle itself in the World Lore's own words (Deovandski, 2026-12-31: "It
    should give more details about castle as well rather than just the status"). Today's status is marked, and the graph
    drawn, in the browser (site/js/castle-mood.js, site/js/mood-history.js), so the page is the same for everyone."""
    C = m.CFG.get('castle_mood') or {}
    G = C.get('guide')
    if not G:
        return
    p = m.Page(C['about'], G['title'], 'World Lore', desc=G['lede'])
    p.sources = ['Legacy/Behind The Scenes/World Lore/Land.md', 'Legacy/Public/beasts.md', 'Legacy/Behind The Scenes/World Lore/Beasts.md',
                 'content/site.json']   # the castle, the tracker and its names; who is inside; what each status means
    md = [f'# {G["title"]}', G['lede']]
    castle = _castle(b, G['castle'])
    if len(G['means']) != len(C['names']):
        raise SystemExit(f'castle mood: {len(G["means"])} meanings for {len(C["names"])} statuses (content/site.json)')
    for i, (name, means) in enumerate(zip(C['names'], G['means']), 1):
        md.append(f'{i}. **{name}**: {means}')
        p.search.append({'t': name, 'u': f'{p.url}#status-{i}', 's': G['title'], 'x': means, 'b': False})
    p.view = ('mood-guide', {'lede': G['lede'], 'today': G['today'], 'statuses': [{'name': n, 'means': x} for n, x in zip(C['names'], G['means'])],
                               'history': {**G['history'], 'colors': C['colors'], 'names': C['names']}, 'castle': castle})
    p.extra_css = ['/css/mood-history.css']
    p.extra_js = ['/js/mood-history.js']
    md += [f'## {G["history"]["title"]}',
           f'The page draws a graph of the castle\'s mood on each of the past {G["history"]["days"]} days. It changes every day, so it isn\'t written here: '
           'the mood of any day is worked out from its date, with the steps in [castle-mood.json](/data/castle-mood.json).',
           f'## {castle["title"]}', _plain(castle['html']), f'[{castle["more"]}]({castle["url"]})', f'## {castle["insideTitle"]}']
    for x in castle['inside']:
        md += [f'### {x["name"]}', _plain(x['html']), f'[{x["more"]}]({x["url"]})']
    p.md_public = '\n\n'.join(md) + '\n'
    p.md_bts = f'## {castle["title"]}\n\n{_plain(castle["btsHtml"])}\n\n{castle["abridged"]}\n'
    p.search.append({'t': G['title'], 'u': p.url, 's': 'World Lore', 'x': p.desc, 'b': False})
    b.add(p)


# --------------------------------------------------------------------------- the meter for other sites (as the Time Keeper's share(), #216)

def share(out, base, months, weekdays, colors=COLORS, epoch=(2019, 1093), about=None, words=None, langs=(), source='', names=NAMES, bad_from=None):
    """Publishes Today's Bahyum-meter for other sites, from the same markup as the pages' (one source):
      /data/castle-mood.html           the finished meter with full addresses, for <div data-castle-mood-src="…">
      /data/castle-mood.<code>.html    the same in each of the website's languages (langs: [(code, meta, store)])
      /data/castle-mood.json           the calendar, the colours and the steps, for a game or another site's build
      /data/castle-mood-example.html   a bare page showing it"""
    # bad_from: the first band of a bad mood day, when the Good Mood Inn shuts; only in the data file, for games
    from world_map import absolute
    from time_keeper import localized
    data = os.path.join(out, 'data')
    os.makedirs(data, exist_ok=True)
    credit = '<a href="/" translate="no">#HusbandOutWorld</a>'
    markup = castle_mood_html(months, weekdays, colors, epoch, about=about, words=words, credit=credit, names=names)
    with open(os.path.join(data, 'castle-mood.html'), 'w', encoding='utf-8') as f:
        f.write(absolute(markup, base) + '\n')
    examples = []
    for day in ('2019-01-01', '2019-12-31', '2024-02-28', '2024-02-29', '2024-03-01', '2026-12-21'):
        d = datetime.date.fromisoformat(day)
        v = vraki_date(d, months, epoch)
        m, band = mood(v['year'], v['doy'], bands=len(colors))
        examples.append({'utc': day, 'vraki': {k: v[k] for k in ('year', 'month', 'name', 'day', 'doy')}, 'mood': round(m, 6), 'band': band,
                         'name': names[band - 1]})
    w = dict(WORDS, **(words or {}))
    info = {
        '_about': ['Today’s Bahyum-meter of #HusbandOutWorld (Today’s Castle Mood until 2026-12-23) as data (issue #464), for other sites and games. Written by the build (tools/castle_mood.py), never by hand.',
                   f'The calendar comes from {source or "the author’s workbook"}: the months in order, 365 days, lined up day by day with Earth’s year (the first month starts on January 1).',
                   "UTC date to Vraki date: Earth year Y is Vraki year epoch.vraki + (Y - epoch.earth); the day of the year is Earth's, with February 29 counted as February 28 and the days after it as in a common year.",
                   'The mood (0 calmest to 1 worst) and its band: the steps in "mood", the same as tools/castle_mood.py and js/castle-mood.js. "examples" are worked out by the build, for checking a port.',
                   "It goes by the UTC date, so everyone sees the same meter on the same day; it changes at midnight UTC. 'files' are what a website needs to show the same meter (how: the top of the script)."],
        'title': w['title'], 'epoch': {'earth': int(epoch[0]), 'vraki': int(epoch[1])},
        'months': [{'name': m['name'], 'days': int(m['days'])} for m in months], 'weekdays': list(weekdays),
        'colors': list(colors), 'names': list(names), 'bad_from': bad_from,
        'mood': {'day': 'year * 365 + (day of the year - 1)', 'week': 'floor(day / 5)', 'f': '(day - week * 5) / 5',
                 'h': 'lowbias32(k mod 2^32) / 2^32; lowbias32(x): x ^= x >> 16; x *= 0x7feb352d; x ^= x >> 15; x *= 0x846ca68b; x ^= x >> 16 (32-bit unsigned)',
                 'mood': 'h(week) + (h(week + 1) - h(week)) * f * f * (3 - 2 * f)',
                 'band': f'min({len(colors)}, floor(mood * {len(colors)}) + 1)'},
        'examples': examples,
        'about': {'url': base + about[0], 'label': about[1]} if about else None,
        'words': w,
        'files': {'html': f'{base}/data/castle-mood.html', 'script': f'{base}/js/castle-mood.js',
                  'styles': f'{base}/css/castle-mood.css', 'example': f'{base}/data/castle-mood-example.html'},
        'languages': {},
    }
    for code, meta, store in langs:
        local = localized(markup, code, meta, store)
        with open(os.path.join(data, f'castle-mood.{code}.html'), 'w', encoding='utf-8') as f:
            f.write(absolute(local, base) + '\n')
        info['languages'][code] = {'html': f'{base}/data/castle-mood.{code}.html'}
    with open(os.path.join(data, 'castle-mood.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
        f.write('\n')
    title = esc(w['title'])
    with open(os.path.join(data, 'castle-mood-example.html'), 'w', encoding='utf-8') as f:
        f.write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{title}: the meter by itself, for other sites</title>
<link rel="stylesheet" href="../css/castle-mood.css">
<style>body {{ margin: 1rem; font: 1rem/1.5 system-ui, sans-serif; }}</style>
</head>
<body>
<!-- All another site needs: castle-mood.css, castle-mood.js and this one tag (the meter goes to the bottom left corner;
     data-place="inline" keeps it where the tag is). How to use it: the top of castle-mood.js. -->
<div data-castle-mood-src="castle-mood.html"></div>
<p><a href="{base}/">{title}</a>: press the sign in the corner.</p>
<script src="../js/castle-mood.js"></script>
</body>
</html>
''')
