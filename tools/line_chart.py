"""LineChart (reusable component): one or more lines over time, with a switch between what is counted, drawn from a
table that is on the page too. Script site/js/line-chart.js, styles site/css/line-chart.css (theme it there).

    line_chart.line_chart_html(
        series=['World notes', 'Novels'],             # up to two lines, each with its own colour (--lc-1, --lc-2)
        measures=['Words', 'Lines'],                  # the switch; one measure shows no switch
        rows=[('2020-01-19', [[17135, 3742], [None, None]])],   # date, then per line one value per measure; None = no value
        marks=[('2020-06-10', 1, 1)],                 # numbered dots: date, which line, the number (explain them in a list)
        label='Words and lines …',                    # what the chart shows, for screen readers
        table='See the numbers as a table',           # the drop-down's label
        heads=['Date', 'Notes, words', …],            # the table's header row: the date, then every line's measures
        switch='What the graph counts',               # the switch's name for screen readers
        note='A line is …')                           # optional small print under the table

One source: the table is the chart's data, so the two can never disagree, and without JavaScript the table is still
there. Every word is in this markup, so translations cover it; the numbers and dates are translate="no" (the script
writes the dates in the page's language). It saves nothing and sends nothing.
"""
import html

esc = lambda s: html.escape(str(s), quote=True)


def _cell(v):
    return '<td></td>' if v is None else f'<td data-v="{v}" translate="no">{v:,}</td>'


def line_chart_html(series, measures, rows, label, table, heads, marks=(), switch='', note=''):
    last = rows[-1]
    units = lambda: ''.join(f'<span data-lc-unit="{k}"{" hidden" if k else ""}>{esc(m.lower())}</span>' for k, m in enumerate(measures))
    now = ''.join(f'<li><i class="line-chart__key line-chart__key--{i + 1}" aria-hidden="true"></i> <span>{esc(name)}</span> '
                  f'<b data-lc-value="{i}" translate="no">{"" if last[1][i][0] is None else format(last[1][i][0], ",")}</b> {units()}</li>'
                  for i, name in enumerate(series))
    buttons = '' if len(measures) < 2 else (
        f'<div class="line-chart__switch" role="group" aria-label="{esc(switch)}">'
        + ''.join(f'<button type="button" data-lc-measure="{k}" aria-pressed="{"false" if k else "true"}">{esc(m)}</button>' for k, m in enumerate(measures))
        + '</div>')
    body = ''.join(f'<tr data-date="{d}"><th scope="row" translate="no"><time datetime="{d}">{d}</time></th>'
                   + ''.join(_cell(v) for s in vals for v in s) + '</tr>' for d, vals in rows)
    return (f'<div class="line-chart" data-line-chart data-measures="{len(measures)}" data-marks="{" ".join(f"{d}:{s}:{n}" for d, s, n in marks)}">'
            f'{buttons}<div class="line-chart__now"><time data-lc-date datetime="{last[0]}" translate="no">{last[0]}</time><ul>{now}</ul></div>'
            f'<div class="line-chart__plot" role="img" tabindex="0" aria-label="{esc(label)}" dir="ltr"></div>'
            f'<details class="line-chart__table"><summary>{esc(table)}</summary><div class="line-chart__scroll"><table><thead><tr>'
            + ''.join(f'<th scope="col">{esc(h)}</th>' for h in heads) + f'</tr></thead><tbody>{body}</tbody></table></div>'
            + (f'<p>{esc(note)}</p>' if note else '') + '</details></div>')
