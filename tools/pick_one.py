"""PickOne (reusable component): a row of buttons where one is pressed, and only what belongs to it shows (script
site/js/pick-one.js, which explains it). For a switch between two versions of a text, tabs, or a picture and its thumbnails.

    pick_html('version', [('short', 'Short version'), ('raw', 'Raw notes')], label='Which version to read')
    f'<div {show("version", "short", True)}>…</div><div {show("version", "raw")}>…</div>'

The first choice is the one showing. A choice may hold HTML (a thumbnail) when it comes with a name for screen readers:
('01', '<img …>', 'Map 01'). The page styles .pick and the class it passes in cls.
"""
import html

esc = lambda s: html.escape(str(s), quote=True)


def pick_html(name, choices, label, cls=''):
    def button(k, c):
        named = f' aria-label="{esc(c[2])}"' if len(c) > 2 else ''
        return (f'<button type="button" data-value="{esc(c[0])}" aria-pressed="{"false" if k else "true"}"{named}>'
                f'{c[1] if named else esc(c[1])}</button>')
    return (f'<div class="pick{" " + cls if cls else ""}" role="group" aria-label="{esc(label)}" data-pick="{esc(name)}">'
            + ''.join(button(k, c) for k, c in enumerate(choices)) + '</div>')


def show(name, value, first=False):
    """The attributes of a part that shows only while its button is pressed."""
    return f'data-pick-show="{esc(name)}:{esc(value)}"' + ('' if first else ' hidden')
