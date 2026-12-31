"""Two calendars side by side, day by day: the Vraki year and the Gregorian one. A reusable component, used in the
FastTab "Vraki and Gregorian calendars" on the Vraki Calendar page (tools/vraki_calendar.py), in Behind The Scenes.

It shows, from top to bottom: a converter that works both ways (pick a Gregorian date or a Vraki one), the months of
both laid over each other to scale, a table of where each Vraki month starts and ends, and every day of the year with
its match under it, as in the author's workbook (World Calendar & UOM.xlsx, sheet "Gregorian Calendar Comparison").

How the two line up is the steps at the top of tools/castle_mood.py, the same ones as the Bahyum-meter's: a Vraki
year is 365 days, its first day is January 1, 2019 is 1093 A.G., and February 29 is February 28's day.

Usage:

    calendar_match_html(uid='gregorian-match',
        months=[{'name': 'Asa', 'note': 'Spring', 'days': 85, 'earth': '01-01'}, …],   # in order, 365 days; 'earth' is MM-DD
        weekdays=['Freeday', 'Tollday', 'Sannday', 'Gannday', 'Forrday'], rest=[4],     # rest: the weekend's columns
        epoch=(2019, 1093),                   # the Gregorian year that lines up with that Vraki year
        eras=('A.G.', 'B.G.'), words={…})     # the interface words (WORDS below has them all)

The page also loads site/js/calendar-match.js and site/css/calendar-match.css. Without JavaScript the table is shown.
"""
import datetime, html

WORDS = {
    'earth': 'Gregorian date', 'vraki': 'Vraki date', 'year': 'Year', 'era': 'Era', 'month': 'Month', 'day': 'Day',
    'today': 'Today', 'over': 'The months over each other', 'over_note': 'The line marks the date picked above.',
    'days': 'Days', 'first': 'First day', 'last': 'Last day', 'every': 'Every day of the year',
    'every_note': 'The Vraki day is in bold, and its Gregorian day is under it in blue. Press one to pick it.',
    'leap': 'In a leap year, February 28 and 29 share this Vraki day.',
}


def esc(s):
    return html.escape(str(s), quote=True)


def _date(doy):
    """A day of the year (1 to 365) in 2019, a year without a leap day."""
    return datetime.date(2019, 1, 1) + datetime.timedelta(days=doy - 1)


def spans(months):
    """Each month with the Gregorian dates of its first and last day. Stops the build when the months aren't a whole
    365-day year from January 1, or when the workbook's own first day of a month isn't the one the count gives."""
    out, at = [], 1
    for mo in months:
        first, last = _date(at), _date(at + mo['days'] - 1)
        if mo.get('earth') and mo['earth'] != first.strftime('%m-%d'):
            raise SystemExit(f'calendar match: {mo["name"]} 1 is {mo["earth"]} in the workbook, but the count gives {first:%m-%d}')
        out.append((mo, first, last))
        at += mo['days']
    if at != 366:
        raise SystemExit(f'calendar match: the Vraki months add up to {at - 1} days, not 365')
    return out


def english(d):
    return f'{d:%B} {d.day}'


def calendar_match_html(uid, months, weekdays, rest=(), epoch=(2019, 1093), eras=('A.G.', 'B.G.'), words=None):
    w = {k: esc(v) for k, v in dict(WORDS, **(words or {})).items()}
    rows = spans(months)
    def when(d):   # the script writes it in the page's language, so it is no text to translate
        return f'<time datetime="{d:%m-%d}" data-cx-date translate="no">{english(d)}</time>'
    out = [f'<div class="calendar-match" id="{esc(uid)}" data-calendar-match data-epoch="{epoch[0]},{epoch[1]}" '
           f'data-rest="{esc(",".join(str(r) for r in rest))}" data-eras="{esc("|".join(eras))}">']
    out.append('<div class="calendar-match__pick" data-cx-live hidden>'
               f'<label class="calendar-match__side calendar-match__side--earth"><span class="calendar-match__name">{w["earth"]}</span>'
               '<input type="date" min="0001-01-01" max="9999-12-31" data-cx-earth></label>'
               '<svg class="calendar-match__swap" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M7 7h12m-3-3 3 3-3 3M17 17H5m3 3-3-3 3-3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
               f'<fieldset class="calendar-match__side calendar-match__side--vraki"><legend class="calendar-match__name">{w["vraki"]}</legend><div class="calendar-match__fields">'
               f'<label><span>{w["year"]}</span><input type="number" inputmode="numeric" min="0" step="1" data-cx-year></label>'
               f'<label><span>{w["era"]}</span><select data-cx-era translate="no" dir="ltr">' + ''.join(f'<option value="{i}">{esc(e)}</option>' for i, e in enumerate(eras)) + '</select></label>'
               f'<label><span>{w["month"]}</span><select data-cx-month>' + ''.join(f'<option value="{i}">{esc(mo["name"])}</option>' for i, mo in enumerate(months)) + '</select></label>'
               f'<label><span>{w["day"]}</span><input type="number" inputmode="numeric" min="1" step="1" data-cx-day></label>'
               '</div></fieldset>'
               f'<button type="button" class="calendar-match__today" data-cx-today>{w["today"]}</button></div>')
    out.append('<p class="calendar-match__say" data-cx-live role="status" translate="no" hidden><span data-cx-say="earth"></span>'
               '<span aria-hidden="true">=</span><span data-cx-say="vraki"></span></p>'
               f'<p class="calendar-match__leap" data-cx-leap hidden>{w["leap"]}</p>')
    out.append(f'<h3 class="calendar-match__h">{w["over"]}</h3><p class="calendar-match__note" data-cx-live hidden>{w["over_note"]}</p>')
    greg = [(datetime.date(2019, m, 1), ((datetime.date(2019 + m // 12, m % 12 + 1, 1)) - datetime.date(2019, m, 1)).days) for m in range(1, 13)]
    out.append('<div class="calendar-match__band" aria-hidden="true"><div class="calendar-match__row">'
               + ''.join(f'<span data-cx-m="{i}" style="flex-grow:{mo["days"]}"><span data-cx-name>{esc(mo["name"])}</span></span>' for i, mo in enumerate(months))
               + '</div><div class="calendar-match__row calendar-match__row--earth" translate="no">'
               + ''.join(f'<span style="flex-grow:{n}"><span data-cx-name data-cx-earth-month>{d:%b}</span></span>' for d, n in greg)
               + '</div><span class="calendar-match__mark" data-cx-mark hidden></span></div>')
    out.append(f'<table class="calendar-match__months"><thead><tr><th scope="col">{w["month"]}</th><th scope="col">{w["days"]}</th>'
               f'<th scope="col">{w["first"]}</th><th scope="col">{w["last"]}</th></tr></thead><tbody>')
    for i, (mo, first, last) in enumerate(rows):
        note = f' <span class="calendar-match__season">{esc(mo["note"])}</span>' if mo.get('note') else ''
        out.append(f'<tr data-cx-m="{i}"><th scope="row"><span class="calendar-match__name-row"><span class="calendar-match__dot"></span><span>{esc(mo["name"])}</span></span>{note}</th>'
                   f'<td>{mo["days"]}</td><td>{when(first)}</td><td>{when(last)}</td></tr>')
    out.append('</tbody></table>')
    out.append(f'<div data-cx-live hidden><h3 class="calendar-match__h">{w["every"]}</h3><p class="calendar-match__note">{w["every_note"]}</p>'
               '<div class="calendar-match__grids">')
    for i, mo in enumerate(months):
        heads = ''.join(f'<th scope="col"{" data-rest" if k in rest else ""} data-cx-weekday>{esc(d)}</th>' for k, d in enumerate(weekdays))
        out.append(f'<section data-cx-grid="{i}" data-days="{mo["days"]}" data-cx-m="{i}"><h4 class="calendar-match__h"><span class="calendar-match__dot"></span><span data-cx-month-name>{esc(mo["name"])}</span></h4>'
                   f'<table><thead><tr>{heads}</tr></thead><tbody></tbody></table></section>')
    out.append('</div></div></div>')
    return ''.join(out)


def markdown(months, words=None):
    """The table of the months, for the page's Markdown twin."""
    w = dict(WORDS, **(words or {}))
    out = [f'| {w["month"]} | {w["days"]} | {w["first"]} | {w["last"]} |', '|---|---|---|---|']
    out += [f'| {mo["name"]} ({mo["note"]}) | {mo["days"]} | {english(a)} | {english(z)} |' for mo, a, z in spans(months)]
    return '\n'.join(out)
