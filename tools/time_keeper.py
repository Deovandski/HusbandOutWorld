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
                     words={…})                    # the interface words (WORDS below has them all)
"""
import html, io, re

WORDS = {
    'title': 'Time Keeper', 'open': 'Time Keeper: what time is it in half timehunks?', 'close': 'Close',
    'now': 'Right now it is', 'picked': 'Half timehunk', 'back': 'Back to the time right now',
    'name': 'Half Timehunk', 'compare': 'Comparison',
    'note': 'It goes by your device’s clock. Nothing is saved or sent.',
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


def time_keeper_html(hunks, picture, dial, start=360, more=None, words=None):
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
    more_html = f'<a class="time-keeper__more" href="{esc(more[0])}">{esc(more[1])}</a>' if more else ''
    return (f'<div class="time-keeper" data-time-keeper-root data-start="{int(start)}" '
            f'data-dial="{dial["cx"]},{dial["cy"]},{dial["inner"]},{dial["outer"]}" data-no-zoom>'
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
            f'<p class="time-keeper__note">{esc(w["note"])}</p>'
            '</div></div>')
