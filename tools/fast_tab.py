"""A FastTab for the pages whose HTML is made in Python. The component is src/components/FastTab.astro (its script is
site/js/fast-tab.js, its styles site/css/fast-tab.css, which the page has to load); Python's pages reach Astro as
finished HTML, so they can't use it, and this writes the same markup. Change both.

    fast_tab_html('Vraki and Gregorian calendars', body_html, id='gregorian', summary='1093 A.G. is 2019')

id: /page/#id opens it. summary: the text on the right while it's closed. `body_html` is HTML, the rest is plain text."""
import html


def fast_tab_html(title, body_html, id='', summary=''):
    e = lambda s: html.escape(str(s), quote=True)
    return (f'<details class="fasttab"{f" id={chr(34)}{e(id)}{chr(34)}" if id else ""}><summary class="fasttab__header"><span class="fasttab__title">{e(title)}</span>'
            f'<span class="fasttab__summary" data-fasttab-summary>{e(summary)}</span>'
            '<svg class="fasttab__chevron" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M3 6l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
            f'</summary><div class="fasttab__body">{body_html}</div></details>')
