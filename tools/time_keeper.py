"""The Time Keeper (issue #202): the pocket watch in the bottom right corner of every page, a reusable component.

Pressing the watch opens a small panel: the author's Time Keeper picture with the half timehunk it is right now lit
up (by the reader's own clock), and every half timehunk with the hours it compares to. Anything on a page with
data-time-keeper="<half timehunk>" (the Time cells of the Story Chronology grid) opens it on that half timehunk.

One source: the half timehunks, what each compares to and their colours come from the author's workbook,
Legacy/Behind The Scenes/Spreadsheets/World Calendar & UOM.xlsx (sheet "UOM": the "Daytime" and "Nighttime" tables,
with the colour strip pictured beside each row). The picture is the Time Keeper from the blog's Time & Calendar page.
Where its dial sits inside that picture (centre and radii, in the picture's own pixels) is "time_keeper" › "dial" in
content/site.json. On the dial, sunrise is at 6 o'clock and the half timehunks run clockwise, Sunnalow first
(Legacy/Public/time-calendar.md).

Called from tools/build.py: time_keeper.read(path) gives the half timehunks; time_keeper_html() writes the markup.

Reusable component: time_keeper_html() (script site/js/time-keeper.js, styles site/css/time-keeper.css). Usage:

    time_keeper_html(hunks=[{'name': 'Sunnalow', 'compare': '~6am - ~7:30am', 'part': 'Daytime',
                             'colors': ('#f0f049', '#afaf36')}, …],       # 16, the first one starting at `start`
                     picture={'src': '/media/watch-t.webp', 'w': 1796, 'h': 2400, 'alt': 'The Time Keeper…'},
                     dial={'cx': 795, 'cy': 1267, 'inner': 300, 'outer': 739},   # in the picture's own pixels
                     start=360,                    # minutes after midnight when the first one begins (6am)
                     more=('/lore/the-world/', 'How to read a Time Keeper'),
                     how=('/tech-specs/#time-keeper', 'How it works'),   # a second link beside it (left out: none)
                     words={…},                    # the interface words (WORDS below has them all)
                     place='inline',               # the watch sits where it is written, not in the corner (left out: corner)
                     credit='<a href="…">…</a>')   # one more small line at the foot of the panel, as HTML (left out: none)

Other sites (issue #216: Deovandski.com, Sinoi the Fisherman, the Vraki West March campaign): share() below publishes the finished Time Keeper under /data/, from
the same markup as the pages', so another site shows it with time-keeper.js, time-keeper.css and one tag, or reads the
same facts as data. How to use it there: "ON ANOTHER SITE" at the top of site/js/time-keeper.js.
"""
import html, io, json, os, re

WORDS = {
    'title': 'Time Keeper', 'open': 'Time Keeper: what time is it in half timehunks?', 'close': 'Close',
    'now': 'Right now it is', 'picked': 'Half timehunk', 'back': 'Back to the time right now',
    'name': 'Half Timehunk', 'compare': 'Comparison',
}


def esc(s):
    return html.escape(str(s), quote=True)


def _text(v):
    return re.sub(r'\s+', ' ', str(v)).strip() if v is not None else ''


def read(path, sheet='UOM'):
    """The half timehunks, in order (the daytime ones, then the nighttime ones):
    [{'name', 'compare', 'part', 'colors': (left, right)}]. `part` is the table's own title ("Daytime"); `colors` are
    the two ends of the colour strip pictured in that row (None if the row has no picture). Also returns the
    column titles the workbook uses, as {'name': 'Half Timehunk', 'compare': 'Comparison'}."""
    import openpyxl
    from PIL import Image
    wb = openpyxl.load_workbook(path)
    ws = wb[sheet]
    strips = {}
    for im in getattr(ws, '_images', []):
        try:
            a = im.anchor._from
            p = Image.open(io.BytesIO(im._data())).convert('RGB')
        except Exception:
            continue
        w, h = p.size
        ends = [p.crop(box).resize((1, 1), Image.BOX).getpixel((0, 0)) for box in ((0, 0, max(1, w // 3), h), (w - max(1, w // 3), 0, w, h))]
        strips[(a.row + 1, a.col + 1)] = tuple('#%02x%02x%02x' % e for e in ends)
    hunks, titles = [], {}
    for row in ws.iter_rows():
        for c in row:
            if _text(c.value) != 'Half Timehunk' or _text(ws.cell(c.row, c.column - 1).value) != 'Color':
                continue
            titles = {'name': _text(c.value), 'compare': _text(ws.cell(c.row, c.column + 1).value)}
            part = _text(ws.cell(c.row - 1, c.column - 1).value)
            r = c.row + 1
            while _text(ws.cell(r, c.column).value):
                hunks.append({'name': _text(ws.cell(r, c.column).value), 'compare': _text(ws.cell(r, c.column + 1).value),
                              'part': part, 'colors': strips.get((r, c.column - 1))})
                r += 1
    if len(hunks) != 16:
        raise SystemExit(f'{path} › {sheet}: expected 16 half timehunks in the Daytime and Nighttime tables, found {len(hunks)}')
    return hunks, titles


def time_keeper_html(hunks, picture, dial, start=360, more=None, words=None, place=None, credit='', how=None):
    """Reusable component: the Time Keeper pocket watch and its panel. See the top of this file and of
    site/js/time-keeper.js."""
    w = dict(WORDS, **(words or {}))
    parts = []
    for h in hunks:
        if h['part'] not in parts:
            parts.append(h['part'])
    lists = []
    for part in parts:
        items = []
        for i, h in enumerate(hunks):
            if h['part'] != part:
                continue
            sw = f' style="background:linear-gradient(90deg,{h["colors"][0]},{h["colors"][1]})"' if h.get('colors') else ''
            items.append(f'<li><button type="button" class="time-keeper__pick" data-tk-pick="{i}" data-tk-en="{esc(h["name"])}">'
                         f'<span class="time-keeper__swatch"{sw}></span><span class="time-keeper__name">{esc(h["name"])}</span>'
                         f'<span class="time-keeper__range" translate="no">{esc(h["compare"])}</span></button></li>')
        lists.append(f'<section class="time-keeper__part"><h3>{esc(part)}</h3><ul>{"".join(items)}</ul></section>')
    img = (f'<img src="{esc(picture["src"])}" width="{int(picture["w"])}" height="{int(picture["h"])}" alt="{esc(picture.get("alt", ""))}" '
           'loading="lazy" decoding="async" data-no-zoom>')
    more_html = ' · '.join(([f'<a class="time-keeper__more" href="{esc(more[0])}">{esc(more[1])}</a>'] if more else [])
                           + ([f'<a class="time-keeper__how" href="{esc(how[0])}">{esc(how[1])}</a>'] if how else []))
    more_html = f'<span class="time-keeper__links">{more_html}</span>' if more_html else ''
    place_attr = f' data-place="{esc(place)}"' if place else ''
    credit_html = f'<p class="time-keeper__from">{credit}</p>' if credit else ''
    return (f'<div class="time-keeper" data-time-keeper-root data-start="{int(start)}" '
            f'data-dial="{dial["cx"]},{dial["cy"]},{dial["inner"]},{dial["outer"]}"{place_attr} data-no-zoom>'
            f'<button type="button" class="time-keeper__btn" aria-expanded="false" aria-controls="time-keeper-panel" '
            f'aria-label="{esc(w["open"])}" title="{esc(w["title"])}">'
            f'<img src="{esc(picture["src"])}" width="{int(picture["w"])}" height="{int(picture["h"])}" alt="" loading="lazy" decoding="async"></button>'
            f'<div class="time-keeper__panel" id="time-keeper-panel" role="dialog" aria-label="{esc(w["title"])}" hidden>'
            f'<div class="time-keeper__top"><h2 class="time-keeper__title">{esc(w["title"])}</h2>'
            f'<button type="button" class="time-keeper__close" aria-label="{esc(w["close"])}">'
            '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M6.4 5 12 10.6 17.6 5 19 6.4 13.4 12l5.6 5.6-1.4 1.4-5.6-5.6L6.4 19 5 17.6l5.6-5.6L5 6.4 6.4 5Z"/></svg></button></div>'
            f'<div class="time-keeper__main"><div class="time-keeper__face">{img}'
            f'<svg class="time-keeper__glow" viewBox="0 0 {int(picture["w"])} {int(picture["h"])}" aria-hidden="true">'
            '<path class="time-keeper__dim" fill-rule="evenodd"/><path class="time-keeper__lit"/></svg></div>'
            '<p class="time-keeper__say" aria-live="polite">'
            f'<span class="time-keeper__lead" data-tk-lead="now">{esc(w["now"])}</span>'
            f'<span class="time-keeper__lead" data-tk-lead="picked" hidden>{esc(w["picked"])}</span>'
            '<strong class="time-keeper__current" data-tk-name></strong>'
            '<span class="time-keeper__detail"><span data-tk-part></span> · <span data-tk-range></span></span></p></div>'
            f'<div class="time-keeper__lists">{"".join(lists)}</div>'
            f'<p class="time-keeper__foot"><button type="button" class="time-keeper__back" data-tk-now hidden>{esc(w["back"])}</button>{more_html}</p>'
            f'{credit_html}'
            '</div></div>')


# --------------------------------------------------------------------------- the Time Keeper for other sites

def localized(markup, code, meta, store):
    """The same markup in one of the website's languages: every piece the pages translate, with the translation the
    pages use (tools/i18n.py: the same segments, so nothing is translated twice). A piece with no translation yet
    stays English and says so (lang="en"). Links to the website's pages go to that language's pages."""
    import i18n
    from lxml import html as LH
    root = LH.fragment_fromstring(markup)
    rtl = meta.get('dir') == 'rtl'
    for el, attr, en in list(i18n.segments(root)):
        t = store.get(i18n.seg_hash(en))
        if not t:
            if attr is None:
                el.set('lang', 'en')
                if rtl:
                    el.set('dir', 'ltr')
        elif attr:
            el.set(attr, t)
        else:
            i18n.set_inner_html(el, t)
    for el in root.iter():
        if isinstance(el.tag, str) and (el.get('href') or '').startswith('/'):
            el.set('href', i18n.lang_url(el.get('href'), code))
    root.set('lang', meta.get('html_lang', code))
    root.set('dir', meta.get('dir', 'ltr'))
    return LH.tostring(root, encoding='unicode', method='html')


def _names(markup):
    """What a finished Time Keeper calls itself, its parts and its half timehunks (for the data file's languages)."""
    from lxml import html as LH
    root = LH.fragment_fromstring(markup)
    words = lambda cls: [re.sub(r'\s+', ' ', e.text_content()).strip() for e in root.find_class(cls)]
    return {'title': (words('time-keeper__title') or [''])[0], 'parts': [e.text_content().strip() for e in root.iter('h3')],
            'hunks': words('time-keeper__name')}


def share(out, base, hunks, picture, dial, start=360, more=None, words=None, langs=(), source='', how=None):
    """Publishes the Time Keeper for other sites (issue #216), from the same markup as the pages' (one source, never kept by hand):
      /data/time-keeper.html           the finished Time Keeper as one piece of HTML with full addresses, which
                                       site/js/time-keeper.js loads into a <div data-time-keeper-src="…"> on any site
      /data/time-keeper.<code>.html    the same in each of the website's languages (langs: [(code, meta, store)])
      /data/time-keeper.json           the same facts as data, for a game or another site's build
      /data/time-keeper-example.html   a bare page doing exactly that (what another site copies, and a way to see it alone)
    `picture` has the site's own addresses ('src' the small copy, 'full' the large one); `base` is the website's address."""
    from world_map import absolute   # the one place that writes this site's addresses in full
    data = os.path.join(out, 'data')
    os.makedirs(data, exist_ok=True)
    credit = '<a href="/" translate="no">#HusbandOutWorld</a>'
    markup = time_keeper_html(hunks, picture, dial, start=start, more=more, words=words, credit=credit, how=how)
    with open(os.path.join(data, 'time-keeper.html'), 'w', encoding='utf-8') as f:
        f.write(absolute(markup, base) + '\n')
    n = len(hunks)
    each = 1440 // n
    w = dict(WORDS, **(words or {}))
    info = {
        '_about': ('The Time Keeper of #HusbandOutWorld as data, for other sites and games (issue #216: Deovandski.com, Sinoi the Fisherman, the Vraki West March campaign). '
                   'Written by the build (tools/time_keeper.py), never by hand: the names, what each compares to and the colours '
                   f'come from {source or "the author’s workbook"}. A day is {n} half timehunks of {each} minutes; the first begins '
                   "'start' minutes after midnight and each one's 'from' is worked out from there (the workbook's own "
                   "'compare' is the author's wording, with its ~). 'colors' are the two ends of the row's colour strip. "
                   "'dial' is where the coloured ring is inside 'picture', in the picture's own pixels (centre, inner and outer "
                   'edge); on it the first half timehunk starts at 6 o’clock and they run clockwise. '
                   "'files' are what a website needs to show the same pocket watch (how: the top of the script). "
                   "'languages' are the same words in the website's other languages, in the same order."),
        'title': w['title'], 'start': int(start), 'minutes': each,
        'hunks': [{'n': i, 'name': h['name'], 'part': h['part'], 'compare': h['compare'],
                   'from': (int(start) + each * i) % 1440, 'colors': list(h['colors']) if h.get('colors') else None}
                  for i, h in enumerate(hunks)],
        'picture': {'src': base + picture['src'], 'full': base + picture.get('full', picture['src']),
                    'w': int(picture['w']), 'h': int(picture['h']), 'alt': picture.get('alt', '')},
        'dial': {k: dial[k] for k in ('cx', 'cy', 'inner', 'outer')},
        'more': {'url': base + more[0], 'label': more[1]} if more else None,
        'words': w,
        'files': {'html': f'{base}/data/time-keeper.html', 'script': f'{base}/js/time-keeper.js',
                  'styles': f'{base}/css/time-keeper.css', 'example': f'{base}/data/time-keeper-example.html'},
        'languages': {},
    }
    for code, meta, store in langs:
        local = localized(markup, code, meta, store)
        with open(os.path.join(data, f'time-keeper.{code}.html'), 'w', encoding='utf-8') as f:
            f.write(absolute(local, base) + '\n')
        info['languages'][code] = dict(_names(local), html=f'{base}/data/time-keeper.{code}.html')
    with open(os.path.join(data, 'time-keeper.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
        f.write('\n')
    title = esc(w['title'])
    first = esc(hunks[1]['name'] if n > 1 else hunks[0]['name'])
    with open(os.path.join(data, 'time-keeper-example.html'), 'w', encoding='utf-8') as f:
        f.write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{title}: the pocket watch by itself, for other sites</title>
<link rel="stylesheet" href="../css/time-keeper.css">
<style>body {{ margin: 1rem; font: 1rem/1.5 system-ui, sans-serif; }}</style>
</head>
<body>
<!-- All another site needs: time-keeper.css, time-keeper.js and this one tag (the watch goes to the bottom right corner;
     data-place="inline" keeps it where the tag is). How to use it: the top of time-keeper.js. -->
<div data-time-keeper-src="time-keeper.html"></div>
<p><a href="{base}/">{title}</a>: press the pocket watch in the corner, or open it on
<button type="button" data-time-keeper="{first}">{first}</button>.</p>
<script src="../js/time-keeper.js"></script>
</body>
</html>
''')
