"""The World Map page (/lore/map/, issues #171 and #176) and its reusable layer map component.

Everything on the map comes from one file, content/world-map.json (its "_about" explains every field), plus the water
regions it names (content/water-regions.json) and the zones that hold every border (content/zones.json, tools/zones.py).
All three are copies of Vraki Atlas's (its world/ folder, tools/atlas_data.py), never edited here. The
build also publishes both as /data/world-map.json and /data/water-regions.json for Sinoi the Fisherman and the Vraki
West March campaign to read.

The page shows the Legacy world map in layers the reader switches on and off: road circles (drawn from their X/Y, off by
default), the kingdom banners and city names, every place, the water regions, the economic regions, the distance and
height labels. Pressing a point opens a dialog with what the map file knows and a link to its World Lore entry. Every
point is public; when the entry it links to is only in Behind The Scenes, the dialog says so first.

Pictures: the two Legacy maps are never changed. The page stacks the map without names, then (as one more layer) only the
pixels where the map with names differs from it: the banners and names, cut out by the build, nothing drawn by the AI.

Called from tools/build.py: world_map.build(builder, build_module).

Reusable component: layer_map_html() (script site/js/layer-map.js, styles site/css/layer-map.css). Usage:

    layer_map_html(uid='world-map', size=(4000, 2000), title='World Map',
                   images=[{'src': '/media/map.webp', 'alt': 'The map'},                      # the picture underneath
                           {'src': '/media/names.webp', 'alt': '', 'layer': 'names'}],        # a picture that is a layer
                   layers=[{'id': 'names', 'title': 'Names', 'on': True}, ...],              # the switches, in order; groups with
                                                                                            # 'items' make the layer tree (#432)
                   svg='<g data-layer="roads">…</g>',      # shapes in the map's own pixels; data-open="<panel id>" opens a panel
                   pins=[{'id': 'sanbi', 'x': 2403, 'y': 1013, 'label': 'Sanbi', 'cls': 'city', 'layer': 'places'}],
                   panels={'sanbi': '<h3>Sanbi</h3>…'},    # what the dialog shows for each id
                   lists=[('Cities', [('sanbi', 'Sanbi')])],   # every point again as buttons, for keyboards and phones
                   words={...},                            # the interface words (WORDS below has them all)
                   extra_tools='', note='', after='',      # more markup: beside the zoom buttons, above the map, under it
                   picker_line='"cx": {x}, "cy": {y}',     # what the X/Y picker gives (default: a whole "places" line)
                   subs=[{'id': 'sanbi', 'title': 'Sanbi city map', 'html': layer_map_html(...)}],
                   start='0.47,0.5',                       # where a phone's first, closer view is centred (fractions)
                   remember='my-key')                      # keep the reader's layer tree in local storage under this key
                                                           # more maps, each in its own dialog: a panel opens one with
                                                           # <button data-sub-open="sanbi">; pins with 'n' show that number

A city map (issue #219) is the same component again, over the city's own picture, passed as a sub map: the world map's
city dialog gets a "City map" button, and the landmarks' second positions ("cx", "cy" in content/world-map.json, in the
city picture's own pixels) are its points. city_map_html() below builds one from "city_maps" in the map file.

Other sites (issue #196): the build also publishes the finished map as /data/world-map.html (_share() below), which the
script loads into <div data-layer-map-src="…"> on any site, with no build step; the top of site/js/layer-map.js says how.

Options live in the markup: data-layer on anything that belongs to a layer, data-open on anything that opens a panel,
data-x / data-y so the map can scroll to it. It works several times on one page, needs no page-specific code, shows every
panel as plain cards without JavaScript, and never animates under prefers-reduced-motion. A sub map (a city map) needs the script: without it, it stays closed.
"""
import hashlib, html, json, os, re, shutil
from urllib.parse import quote

from PIL import Image, ImageChops, ImageFilter

import districts as city_districts, gates as city_gates, zones

Image.MAX_IMAGE_PIXELS = None
VERSION = 'wm1'  # bump to re-make the pictures

WORDS = {
    'layers': 'Layers', 'zoom_in': 'Zoom in', 'zoom_out': 'Zoom out', 'fit': 'Whole map', 'close': 'Close',
    'picker': 'X/Y picker', 'picker_help': 'Press the map to read a spot\'s X and Y, ready to paste into content/world-map.json.',
    'picker_copy': 'Copy', 'picker_copied': 'Copied', 'map_help': 'Scroll or drag to move around. Press a point for what is known about it.',
    'all_points': 'Everything on the map', 'show_on_map': 'Show on the map',
    # the layer tree (#432)
    'find': 'Find a layer', 'find_hint': 'Bandits, Red Winga, water…', 'reset': 'Reset',
    'tree_help': 'Drag ⠿ to reorder: what sits higher is drawn on top. Groups and the layers inside them both move.',
    'move': 'Move {name}: Alt+Up or Alt+Down', 'open_group': 'Show the layers in {name}', 'more_for': 'More for {name}',
    'see_through': 'See-through', 'only_this': 'Only this', 'move_up': 'Move up', 'move_down': 'Move down',
    'sliders': 'Show a see-through slider on every layer', 'kept': 'Your order and switches are kept on this device for your next visit.',
    'handle': 'Layers', 'on_count': 'on', 'raise': 'Raise the layers', 'lower': 'Lower the layers', 'one_at_a_time': 'One at a time.',
}
CITY_WORDS = {
    'button': 'City map', 'button_note': 'The streets in detail, with the numbered places.',
    'places': 'Places', 'exits': 'Ways out', 'exit_kind': 'A way out of the city',
    'exit_note': 'Written in Vraki on the city map; here in plain letters.', 'number': 'Number on the city map',
    'picker_help': 'Press the city map to read a spot\'s X and Y on this picture, ready to paste into a landmark in content/world-map.json.',
    'map_help': 'Scroll or drag to move around. Press a number or a dot for the place.',
    'all_points': 'Everything on the city map', 'xy_note': 'On the city map',
}

def esc(s):
    return html.escape(str(s), quote=True)


EDGE_ARROWS = {'east': '▶', 'west': '◀', 'south': '▼', 'north': '▲', 'south-west': '↙', 'north-west': '↖', 'south-east': '↘', 'north-east': '↗'}   # #439
# The dialog's danger boxes (#470): Hash's five bands (1 Most … 5 Rarest) on the three boxes, 1 green, 2 yellow, 3 red,
# like bandits and nature. Band 1 is the most Hash, so bands 1 and 2 are red, 3 yellow, 4 and 5 green.
BAND_BOX = {1: 3, 2: 3, 3: 2, 4: 1, 5: 1}
KIND = {'city': 'City', 'village': 'Village', 'poi': 'Point of interest', 'landmark': 'Landmark'}


GRIP = ('<svg width="12" height="16" viewBox="0 0 12 16" aria-hidden="true" focusable="false" fill="currentColor"><circle cx="3" cy="3" r="1.6"/>'
        '<circle cx="9" cy="3" r="1.6"/><circle cx="3" cy="8" r="1.6"/><circle cx="9" cy="8" r="1.6"/><circle cx="3" cy="13" r="1.6"/><circle cx="9" cy="13" r="1.6"/></svg>')
CARET = ('<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true" focusable="false"><path d="M5 3l4 4-4 4" fill="none" stroke="currentColor" '
         'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')
DOTS = '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" focusable="false" fill="currentColor"><circle cx="3" cy="8" r="1.5"/><circle cx="8" cy="8" r="1.5"/><circle cx="13" cy="8" r="1.5"/></svg>'


def layer_tree_html(uid, layers, words):
    """The layer tree (#432): groups of layers the reader switches on and off, reorders (what sits higher is drawn on
    top), filters and makes see-through. A layer is {'id', 'title', 'on'} (its switch adds hide-<id> to the map when off;
    'target' is a CSS selector for what it shows, when that isn't [data-layer="<id>"]; 'swatch' a colour for the key), or
    {'class', 'title', 'on'} for an option (a class on the map, like show-numbers). A group is {'id', 'title', 'on',
    'open', 'items': [...]} ('pick': true makes its items one-at-a-time, like Bandits / Hash / Nature); a group's switch
    is a layer switch too. Under 1200px wide it leaves the page: on an upright phone a sheet that slides up from the bottom
    (to 80% of the screen), elsewhere a panel from the left with a tab."""
    w = words

    def node(it, group=None):
        name = esc(it['title'])
        if it.get('class'):
            kind = 'radio' if group and group.get('pick') else 'checkbox'
            box = (f'<input type="{kind}" data-class="{esc(it["class"])}"' + (f' name="{esc(uid)}-{esc(group["id"])}"' if kind == 'radio' else '')
                   + (' checked' if it.get('on') else '') + f' data-default="{1 if it.get("on") else 0}">')
            key, layer = it['class'], False
        else:
            box = (f'<input type="checkbox" data-layer-switch="{esc(it["id"])}"' + (' checked' if it.get('on') else '')
                   + f' data-default="{1 if it.get("on") else 0}"' + (f' data-target="{esc(it["target"])}"' if it.get('target') else '') + '>')
            key, layer = it['id'], True
        swatch = f'<span class="layer-map__swatch" style="--band:{esc(it["swatch"])}" aria-hidden="true"></span>' if it.get('swatch') else ''
        more = ''
        if layer:
            more = (f'<details class="layer-map__more"><summary aria-label="{esc(w["more_for"].format(name=it["title"]))}">{DOTS}</summary><div class="layer-map__more-box">'
                    f'<label class="layer-map__op">{esc(w["see_through"])} <output>100%</output>'
                    f'<input type="range" min="10" max="100" step="5" value="100" data-opacity="{esc(key)}"></label>'
                    f'<div class="layer-map__more-btns"><button type="button" data-solo>{esc(w["only_this"])}</button>'
                    f'<button type="button" data-step="-1">{esc(w["move_up"])}</button><button type="button" data-step="1">{esc(w["move_down"])}</button></div>'
                    '</div></details>')
        inline = (f'<label class="layer-map__op layer-map__op--inline"><output>100%</output><input type="range" min="10" max="100" step="5" value="100" '
                  f'data-opacity="{esc(key)}" aria-label="{esc(w["see_through"])}: {name}"></label>') if layer else ''
        return (f'<li class="layer-map__leaf" data-node="{esc(key)}"><div class="layer-map__node">'
                f'<button type="button" class="layer-map__grip" data-grip aria-label="{esc(w["move"].format(name=it["title"]))}">{GRIP}</button>'
                f'<label class="layer-map__name">{box}{swatch}<span>{name}</span></label>{more}</div>{inline}</li>')

    rows = ''
    for l in layers:
        if not l.get('items'):
            rows += node(l)
            continue
        kids = ''.join(f'<li class="layer-map__subhead" aria-hidden="true">{esc(it["heading"])}</li>' if it.get('heading') else node(it, l)
                       for it in l['items'])   # a heading is a quiet line between a group's layers (Fauna · Herbivores, #445)
        name = esc(l['title'])
        rows += (f'<li class="layer-map__group{" is-pick" if l.get("pick") else ""}" data-node="{esc(l["id"])}"' + (' data-open-default' if l.get('open') else ' data-shut') + '>'
                 f'<div class="layer-map__node layer-map__node--group">'
                 f'<button type="button" class="layer-map__grip" data-grip aria-label="{esc(w["move"].format(name=l["title"]))}">{GRIP}</button>'
                 f'<button type="button" class="layer-map__caret" data-caret aria-expanded="{"true" if l.get("open") else "false"}" '
                 f'aria-label="{esc(w["open_group"].format(name=l["title"]))}">{CARET}</button>'
                 f'<label class="layer-map__name"><input type="checkbox" data-layer-switch="{esc(l["id"])}" data-group'
                 + (' checked' if l.get('on') else '') + f' data-default="{1 if l.get("on") else 0}"><span>{name}</span></label>'
                 f'<span class="layer-map__tally" aria-hidden="true"></span></div>'
                 + (f'<p class="layer-map__pick-note">{esc(w["one_at_a_time"])}</p>' if l.get('pick') else '')
                 + f'<ul class="layer-map__kids">{kids}</ul></li>')
    return (f'<div class="layer-map__tree-wrap" data-sheet="peek">'
            f'<button type="button" class="layer-map__handle" data-handle aria-expanded="false" data-raise="{esc(w["raise"])}" data-lower="{esc(w["lower"])}">'
            f'<span class="layer-map__handle-bar" aria-hidden="true"></span><span>{esc(w["handle"])} <span class="layer-map__handle-n" data-on-word="{esc(w["on_count"])}"></span></span></button>'
            f'<div class="layer-map__treebox" role="group" aria-label="{esc(w["layers"])}">'
            f'<div class="layer-map__tree-head"><h2 class="layer-map__tree-title">{esc(w["layers"])}</h2>'
            f'<button type="button" class="layer-map__reset" data-tree-reset>{esc(w["reset"])}</button></div>'
            f'<label class="layer-map__find">{esc(w["find"])}<input type="search" data-tree-find placeholder="{esc(w["find_hint"])}" autocomplete="off"></label>'
            f'<p class="layer-map__tree-help">{esc(w["tree_help"])}</p>'
            f'<ul class="layer-map__tree">{rows}</ul>'
            f'<label class="layer-map__sliders"><input type="checkbox" data-sliders> {esc(w["sliders"])}</label>'
            f'<p class="layer-map__tree-help layer-map__kept" hidden>{esc(w["kept"])}</p></div></div>')


def layer_map_html(uid, size, title, images, layers, svg='', pins=(), panels=None, lists=(), words=None, extra_tools='', note='', after='',
                   picker_line='', subs=(), start='', remember=''):
    """A picture with layers the reader switches on and off, points that open a dialog, zoom, and an X/Y picker.
    See the top of this file for the options."""
    w, h = size
    words = dict(WORDS, **(words or {}))
    panels = panels or {}
    tree = any(l.get('items') for l in layers)   # groups: the layer tree (#432); a plain list: the switches in a row
    switches = '' if tree else ''.join(
        f'<label class="layer-map__switch"><input type="checkbox" data-layer-switch="{esc(l["id"])}"{" checked" if l.get("on") else ""}>'
        f'<span>{esc(l["title"])}</span></label>' for l in layers)
    flat = [x for l in layers for x in ([l] + list(l.get('items') or []))]
    off = ' '.join(f'hide-{l["id"]}' for l in flat if l.get('id') and not l.get('on'))
    off += ''.join(f' {l["class"]}' for l in flat if l.get('class') and l.get('on'))
    imgs = ''.join(
        f'<img class="layer-map__img" src="{i["src"]}"' + (f' srcset="{i["srcset"]}" sizes="{i.get("sizes", "100vw")}"' if i.get('srcset') else '')
        + f' alt="{esc(i.get("alt", ""))}" width="{w}" height="{h}" decoding="async"' + (f' data-layer="{esc(i["layer"])}"' if i.get('layer') else '')
        + ' data-no-zoom>' for i in images)
    pin_html = ''.join(
        f'<button type="button" class="layer-map__pin layer-map__pin--{esc(p.get("cls", "point"))}{" layer-map__pin--edge" if p.get("edge") else ""}" data-layer="{esc(p.get("layer", ""))}" '
        + (f'data-edge="{esc(p["edge"])}" ' if p.get('edge') else '')
        + f'data-open="{esc(p["id"])}" data-x="{p["x"]}" data-y="{p["y"]}" style="left:{p["x"] / w * 100:.3f}%;top:{p["y"] / h * 100:.3f}%"'
        + (f' data-n="{esc(p["n"])}"' if p.get('n') else '')
        + (f' aria-label="{esc(p["label"])}"' if p.get('label') else ' tabindex="-1" aria-hidden="true"')
        + '>' + (f'<span class="layer-map__pin-n" translate="no" aria-hidden="true">{esc(p["n"])}</span>' if p.get('n') else '')
        + (f'<span class="layer-map__pin-name">{esc(p["label"])}</span>' if p.get('label') and p.get('show_label', True) else '') + '</button>'
        for p in pins)
    panel_html = ''.join(f'<article class="layer-map__panel" id="{esc(uid)}-{esc(k)}" data-panel="{esc(k)}">{v}</article>' for k, v in panels.items())
    list_html = ''
    for heading, rows in lists:
        btns = ''.join(f'<li><button type="button" class="layer-map__row" data-open="{esc(i)}" data-goto>{esc(t)}</button></li>' for i, t in rows)
        list_html += f'<details class="layer-map__list"><summary>{esc(heading)} <span class="layer-map__count">{len(rows)}</span></summary><ul>{btns}</ul></details>'
    sub_html = ''.join(
        f'<dialog class="layer-map-sub" data-for="{esc(uid)}" data-sub="{esc(sb["id"])}" aria-label="{esc(sb["title"])}">'
        f'<div class="layer-map-sub__head"><h2 class="layer-map-sub__title">{esc(sb["title"])}</h2>'
        f'<form method="dialog"><button class="layer-map__close" aria-label="{esc(words["close"])}">×</button></form></div>'
        f'{sb["html"]}</dialog>' for sb in subs)
    return (
        f'<div class="layer-map{" is-tree" if tree else ""} {off}" id="{esc(uid)}" data-uid="{esc(uid)}" data-layer-map data-w="{w}" data-h="{h}"'
        + (f' data-picker-line="{esc(picker_line)}"' if picker_line else '') + (f' data-start="{esc(start)}"' if start else '')
        + (f' data-remember="{esc(remember)}"' if remember else '') + '>'
        f'{note}'
        + ('<div class="layer-map__bar">' if tree else f'<div class="layer-map__bar"><fieldset class="layer-map__layers"><legend>{esc(words["layers"])}</legend>{switches}</fieldset>')
        + f'<div class="layer-map__tools">{extra_tools}'
        f'<label class="layer-map__switch layer-map__switch--tool"><input type="checkbox" data-picker><span>{esc(words["picker"])}</span></label>'
        f'<span class="layer-map__zoom" role="group" aria-label="Zoom">'
        f'<button type="button" data-zoom="out" aria-label="{esc(words["zoom_out"])}">−</button>'
        f'<output class="layer-map__zoom-now" aria-live="polite">100%</output>'
        f'<button type="button" data-zoom="in" aria-label="{esc(words["zoom_in"])}">+</button>'
        f'<button type="button" data-zoom="fit">{esc(words["fit"])}</button></span></div></div>'
        + (f'<div class="layer-map__frame">{layer_tree_html(uid, layers, words)}<div class="layer-map__stage">' if tree else '')
        + f'<p class="layer-map__picked" hidden><span>{esc(words["picker_help"])}</span> <code class="layer-map__picked-line" translate="no"></code> '
        f'<button type="button" class="layer-map__copy" data-copied="{esc(words["picker_copied"])}" hidden>{esc(words["picker_copy"])}</button></p>'
        f'<div class="layer-map__scroll" tabindex="0" role="group" aria-label="{esc(title)}"><div class="layer-map__inner" style="aspect-ratio:{w}/{h}">'
        f'{imgs}<svg class="layer-map__svg" viewBox="0 0 {w} {h}" aria-hidden="true" focusable="false">{svg}</svg>'
        f'<div class="layer-map__pins">{pin_html}</div><span class="layer-map__cross" hidden></span></div></div>'
        f'<p class="layer-map__help">{esc(words["map_help"])}</p>{after}'
        + ('</div></div>' if tree else '')
        + f'<dialog class="layer-map__dialog" aria-label="{esc(title)}"><form method="dialog"><button class="layer-map__close" aria-label="{esc(words["close"])}">×</button></form>'
        f'<div class="layer-map__dialog-body"></div></dialog>'
        f'<h2 class="layer-map__all">{esc(words["all_points"])}</h2><div class="layer-map__lists">{list_html}</div>'
        f'<div class="layer-map__panels">{panel_html}</div></div>{sub_html}')


# --------------------------------------------------------------------------- the map for other sites

def absolute(markup, base):
    """The same markup with every address that starts at this site's root ("/media/…", "/lore/…") written in full, so it
    works on any site. Covers src, href, data-full and each address in a srcset."""
    markup = re.sub(r'\b(src|href|data-full)="/(?!/)', lambda x: f'{x.group(1)}="{base}/', markup)
    return re.sub(r'\bsrcset="([^"]*)"', lambda x: 'srcset="' + ', '.join(
        (base + u if u.startswith('/') and not u.startswith('//') else u) for u in (s.strip() for s in x.group(1).split(','))) + '"', markup)


def _share(b, m, data, markup):
    """Publishes the finished map for other sites (issue #196): /data/world-map.html is the map as one piece of HTML with
    full addresses, which site/js/layer-map.js loads into a <div data-layer-map-src="…"> on any site, and
    /data/world-map-example.html is a bare page doing exactly that (what another site copies, and a way to see it alone).
    One source: both are written from the same markup as the World Map page, never kept by hand."""
    base = m.CFG['base_url']
    credit = (f'<p class="layer-map__from">From the <a href="{base}/lore/map/">{esc(data["title"])}</a> of '
              f'<span translate="no">#HusbandOutWorld</span>.</p>')
    with open(os.path.join(b.out, 'data', 'world-map.html'), 'w', encoding='utf-8') as f:
        markup = re.sub(r'<div class="layer bts">.*?</div>', '', markup, flags=re.S)   # Behind The Scenes text stays on this site (#445)
        f.write(absolute(re.sub(r' data-remember="[^"]*"', '', markup), base) + credit + '\n')   # another site decides whether to remember (#432)
    title = esc(data['title'])
    with open(os.path.join(b.out, 'data', 'world-map-example.html'), 'w', encoding='utf-8') as f:
        f.write(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{title}: the map by itself, for other sites</title>
<link rel="stylesheet" href="../css/layer-map.css">
<style>body {{ margin: 1rem; font: 1rem/1.5 system-ui, sans-serif; }}</style>
</head>
<body>
<!-- All another site needs: layer-map.css, layer-map.js and this one tag. How to use it: the top of layer-map.js. -->
<div data-layer-map-src="world-map.html"><a href="{base}/lore/map/">{title}</a></div>
<script src="../js/layer-map.js"></script>
</body>
</html>
''')


# --------------------------------------------------------------------------- pictures

def _pictures(b, m, data):
    """Web copies of the two Legacy maps: the map without names, and only the banners and names of the map with them
    (the pixels where the two differ, on a see-through picture). Cached by the sources' sizes."""
    plain, names = (os.path.join(m.ROOT, data['pictures'][k]) for k in ('plain', 'names'))
    if not (os.path.exists(plain) and os.path.exists(names)):
        return None
    key = hashlib.sha1(f'{VERSION}:{os.path.getsize(plain)}:{os.path.getsize(names)}'.encode()).hexdigest()[:12]
    out = {'plain': f'/media/world-map-{key}.webp', 'plain_s': f'/media/world-map-{key}-s.webp', 'names': f'/media/world-map-{key}-names.webp'}
    todo = [u for u in out.values() if not os.path.exists(os.path.join(b.media.cache, os.path.basename(u)))]
    if todo:
        a = Image.open(names).convert('RGB')
        p = Image.open(plain).convert('RGB')
        if a.size != p.size:
            a = a.resize(p.size, Image.LANCZOS)
        r, g, bl = ImageChops.difference(a, p).split()
        mask = ImageChops.lighter(ImageChops.lighter(r, g), bl).point(lambda v: 255 if v > 14 else 0)
        mask = mask.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
        over = a.convert('RGBA')
        over.putalpha(mask)
        c = lambda u: os.path.join(b.media.cache, os.path.basename(u))
        p.save(c(out['plain']), 'WEBP', quality=84, method=4)
        s = p.copy(); s.thumbnail((1200, 1200), Image.LANCZOS); s.save(c(out['plain_s']), 'WEBP', quality=82, method=4)
        over.save(c(out['names']), 'WEBP', quality=88, method=4)
    for u in out.values():
        shutil.copyfile(os.path.join(b.media.cache, os.path.basename(u)), os.path.join(b.out, 'media', os.path.basename(u)))
    out['w'], out['h'] = Image.open(plain).size
    return out


def _city_picture(b, m, path):
    """A web copy of a city map (issue #219), put on white so its black lines show on a dark page. The Legacy picture is
    never changed. Cached by the source's size."""
    src = os.path.join(m.ROOT, path)
    if not os.path.exists(src):
        return None
    key = hashlib.sha1(f'{VERSION}:{path}:{os.path.getsize(src)}'.encode()).hexdigest()[:12]
    out = {'src': f'/media/city-map-{key}.webp', 'small': f'/media/city-map-{key}-s.webp'}
    c = lambda u: os.path.join(b.media.cache, os.path.basename(u))
    im = Image.open(src)
    out['w'], out['h'] = im.size
    if not all(os.path.exists(c(u)) for u in (out['src'], out['small'])):
        flat = Image.new('RGB', im.size, '#ffffff')
        flat.paste(im.convert('RGBA'), mask=im.convert('RGBA').getchannel('A'))
        flat.save(c(out['src']), 'WEBP', quality=88, method=4)
        sm = flat.copy(); sm.thumbnail((1200, 1200), Image.LANCZOS); sm.save(c(out['small']), 'WEBP', quality=86, method=4)
    for u in (out['src'], out['small']):
        shutil.copyfile(c(u), os.path.join(b.out, 'media', os.path.basename(u)))
    return out


def city_map_html(uid, cm, city, marks, hits, pic, alt, words=None):
    """A city's own map (issue #219): the layer map again, over the city picture, with the city's landmarks at their second
    position ("cx", "cy", in the picture's own pixels) and its ways out. cm is the city's row in "city_maps"; marks are its
    landmarks; hits[id] is each landmark's World Lore link ({url, bts}) or None. Returns the markup for a sub map."""
    T = dict(CITY_WORDS, **(words or {}))
    w, h = cm['size']
    pins, panels, rows, exits = [], {}, [], []
    for l in marks:
        if 'cx' not in l:
            continue
        hit = hits.get(l['id'])
        num = f'<div><dt>{esc(T["number"])}</dt><dd translate="no">#{esc(l["n"])}</dd></div>' if l.get('n') else ''
        more = ''
        if hit:
            more = _more({'url': hit['url'], 'label': f'{city["name"]} › {l["name"]}', 'bts': hit['bts']},
                         T.get('more', 'Read more'), T.get('bts', ''))
        panels[l['id']] = (f'<h3><span>{esc(l["name"])}</span> <small class="layer-map__xy" translate="no">{{x:{l["cx"]};y:{l["cy"]}}}</small></h3>'
                           f'<p class="layer-map__kind">{esc(KIND["landmark"])} · {esc(city["name"])}</p>'
                           + (f'<dl class="layer-map__facts">{num}</dl>' if num else '') + more)
        pins.append({'id': l['id'], 'x': l['cx'], 'y': l['cy'], 'label': l['name'], 'cls': 'landmark' if l.get('n') else 'spot',
                     'layer': 'places', 'n': l.get('n', '')})
        rows.append((l['id'], (f'#{l["n"]} ' if l.get('n') else '') + l['name']))
    for e in cm.get('exits', []):
        panels[e['id']] = (f'<h3><span>{esc(e["name"])}</span> <small class="layer-map__xy" translate="no">{{x:{e["x"]};y:{e["y"]}}}</small></h3>'
                           f'<p class="layer-map__kind">{esc(T["exit_kind"])}</p><p>{esc(T["exit_note"])}</p>')
        pins.append({'id': e['id'], 'x': e['x'], 'y': e['y'], 'label': e['name'], 'cls': 'exit', 'layer': 'exits'})
        exits.append((e['id'], e['name']))
    images = [{'src': pic['src'], 'srcset': f'{pic["small"]} 1200w, {pic["src"]} {pic["w"]}w', 'sizes': '(min-width: 900px) 100vw, 200vw', 'alt': alt}] if pic else []
    layers = [{'id': 'places', 'title': T['places'], 'on': True}, {'id': 'exits', 'title': T['exits'], 'on': True}]
    lists = [(T['places'], rows), (T['exits'], exits)]
    words = {'picker_help': T['picker_help'], 'map_help': T['map_help'], 'all_points': T['all_points']}
    return layer_map_html(uid, (w, h), cm['title'], images, layers, '', pins, panels, lists, words=words, picker_line='"cx": {x}, "cy": {y}',
                          start=cm.get('start', ''))


# --------------------------------------------------------------------------- lore links

class Lore:
    """Finds the World Lore entry a place on the map points at, and whether that entry is only in Behind The Scenes."""
    ORDER = {'city': ('Cities', 'Kingdoms', 'Lands', 'Villages'), 'village': ('Villages', 'Lands', 'Cities'),
             'poi': ('Lands', 'Cities', 'Villages'), 'faction': ('Factions', 'Villages'), 'life': ('Fauna', 'Flora', 'Beasts')}

    def __init__(self, b, m):
        self.m = m
        self.pages = {p.url: p for p in b.pages if p.url.startswith('/lore/')}
        self.items = {}
        for p in self.pages.values():
            for s in p.search:
                if not s.get('sub'):
                    self.items.setdefault(m.norm(s['t']), []).append(s)
        self._sections = {}
        self.differ = []   # (city, number, the map's name, the World Lore's name)

    def entry(self, name, kind):
        found = self.items.get(self.m.norm(name), [])
        order = self.ORDER.get(kind, ())
        found = sorted((s for s in found if s['s'] in order), key=lambda s: order.index(s['s']))
        if not found:
            return None
        s = found[0]
        return {'url': s['u'], 'label': f'{s["s"]} › {s["t"]}', 'bts': bool(s.get('b'))}

    def by_url(self, url, name=''):
        """A link the map file names itself ("lore"): the entry's label, and public only when the page's public text names it."""
        page_url, _, anchor = url.partition('#')
        p = self.pages.get(page_url)
        if not p:
            return None
        for s in p.search:
            if s['u'] == url:
                return {'url': url, 'label': f'{s["s"]} › {s["t"]}', 'bts': bool(s.get('b'))}
        parent = next((s for s in p.search if s['u'] == page_url + '#' + anchor.split('--')[0]), None)
        public = bool(name) and self.m.norm(name) in self.m.norm(p.md_public)
        return {'url': url, 'label': f'{parent["s"]} › {parent["t"]}' if parent else p.title, 'bts': not public}

    def _chunks(self, url):
        """[(anchor, text)] for an entry: its own text, then each sub-heading's."""
        if url not in self._sections:
            page_url, _, anchor = url.partition('#')
            p = self.pages.get(page_url)
            chunks = []
            if p:
                sec = re.search(rf'<section class="entry[^"]*" id="{re.escape(anchor)}">(.*?)</section>', p.html, re.S)
                if sec:
                    parts = re.split(r'<h[3-6][^>]*\bid="([^"]+)"[^>]*>', sec.group(1))
                    chunks.append((anchor, parts[0]))
                    chunks += [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]
            self._sections[url] = (p, [(a, self.m.norm(re.sub(r'<[^>]+>', ' ', t)), re.sub(r'<[^>]+>', ' ', t)) for a, t in chunks])
        return self._sections[url]

    def inside(self, name, city_entry, city_name, number=None):
        """A landmark: the part of its city's entry that names it. When the map and the World Lore spell it differently,
        the number on the city map ("#4") finds it, and the difference is kept in self.differ for the author."""
        if not city_entry:
            return None
        p, chunks = self._chunks(city_entry['url'])
        short = re.sub(rf'^(the\s+)?{re.escape(city_name)}\s+', '', name, flags=re.I)
        names = {name, short, re.sub(r'^the\s+', '', name, flags=re.I)}
        keys = [k for k in (self.m.norm(n) for n in names) if len(k) > 4]
        base = city_entry['url'].split('#')[0]
        for anchor, text, _ in chunks[1:] + chunks[:1]:
            if any(k in text for k in keys):
                public = p is not None and any(k in self.m.norm(p.md_public) for k in keys)
                return {'url': base + '#' + anchor, 'bts': not public}
        if number:
            for anchor, _, raw in chunks[1:] + chunks[:1]:
                for mt in re.finditer(rf'([^.:;()\n]{{3,60}}?)\s*\(#\s*{re.escape(number)}\)', raw):
                    theirs = mt.group(1).strip()
                    if self.m.name_score(theirs, short) >= 0.5 or set(self.m.norm(x) for x in theirs.split() if len(x) > 3) & set(self.m.norm(x) for x in short.split() if len(x) > 3):
                        self.differ.append((city_name, number, name, theirs))
                        return {'url': base + '#' + anchor, 'bts': not (p is not None and self.m.norm(theirs) in self.m.norm(p.md_public))}
        return None


# --------------------------------------------------------------------------- the page

def _more(link, words_more, words_bts):
    """The link to a point's World Lore entry, with the warning when the entry is only in Behind The Scenes."""
    if not link:
        return ''
    if link['bts']:
        page, _, anchor = link['url'].partition('#')
        return (f'<p class="layer-map__warn">{esc(words_bts)}</p>'
                f'<p><a class="layer-map__more" href="{page}?mode=bts#{anchor}">{esc(words_more)}: {esc(link.get("label", ""))}</a></p>')
    return f'<p><a class="layer-map__more" href="{link["url"]}">{esc(words_more)}: {esc(link.get("label", ""))}</a></p>'


def build(b, m):
    path = os.path.join(m.CONTENT, 'world-map.json')
    if not os.path.exists(path):
        return None
    # every border is a zone's (content/zones.json, 2026-12-24): the other files name zones, and expand() gives them shapes
    files = zones.load(m.CONTENT)
    bad = zones.check(*files)
    if bad:
        raise SystemExit('content/zones.json: ' + '; '.join(bad))
    data, water, hab, zfile = zones.expand(*files)
    published = [json.dumps(f, ensure_ascii=False, separators=(',', ':')) for f in (data, water, hab, zfile)]
    W, H = data['size']
    pics = b.map_pics = _pictures(b, m, data)    # The Writers' Room shows the seasons over the same copy
    lore = Lore(b, m)
    T = {'more': 'Read more', 'bts': 'Heads-up: this place\'s notes are only in Behind The Scenes, the author\'s full notes, with spoilers.',
         'pop': 'Population', 'ruins': 'Ruins', 'no_pop': 'None: only ruins are left', 'xy': 'On the map', 'inside': 'Inside', 'no_notes': 'No notes on the website yet.',
         'zoom': 'The world map, zoomed in on this place.',
         'in_city': 'In', 'map_no': 'Number on the city map', 'bts_tag': 'Behind The Scenes',
         'danger': 'Danger', 'faction': 'Faction', 'faction_gone': 'Faction, gone now', 'where': 'Where', 'by': 'by',
         'danger_note': 'How dangerous the land is for travellers, as the author rules it: 1 Low, 2 Watch out, 3 High.',
         'factions_note': 'Where each bandit and black-market faction works. Factions share ground, so their colours overlap; '
                          'hatched ground is a faction\'s old ground. Press an area for the faction.',
         'danger_type': 'Danger type', 'off_map': 'off the map', 'off_map_kind': 'Off the map', 'band': 'band',
         'lane_to': 'It leads to', 'lane_nature': 'nature past the edge', 'lanes_here': 'Lanes off the map to here', 'districts': 'Districts',
         'hash_note': 'Each zone of the map has one band; a few places and road circles have their own, as the author ruled.',
         'life_note': 'Where each creature and plant of the World Lore lives, as the author rules it: where it lives is solid, where it is also found (fewer, sometimes) is fainter and dashed.',
         'lives': 'Where it lives', 'also': 'Also found', 'edge': 'Past the map\'s edge', 'habitat': 'Habitat, in the World Lore:', 'about': 'About it',
         'lives_here': 'Lives here', 'also_here': 'Also found here', 'drawn': 'Drawn', 'none': 'None',
         'bts_life': 'Heads-up: its notes are only in Behind The Scenes, the author\'s full notes, with spoilers.',
         'drawn_deo': 'By the author.', 'drawn_claude': 'By Claude, corrected by the author.', 'drawn_data': 'From what the map already had: the water regions, the economic regions, the cliffs and mountains.'}
    danger = data.get('danger') or {}
    d_types = danger.get('types', [])
    d_levels = {lv['n']: lv for lv in danger.get('levels', [])}
    w_bands = {x['n']: x for x in water.get('bands', [])}

    def hash_band(kind, key):
        """A city's or road circle's Hash band: its zone's, or its own when the author ruled one (tools/zones.py)."""
        return danger['hash']['bands'][kind].get(str(key))

    def levels(kind, key):
        """{type id: level or band} for a place or a road circle. Stored: bandits and nature; Hash is worked out."""
        if kind == 'places':
            dp = danger['places'][key]
            out = {'bandits': dp.get('bandits'), 'nature': dp.get('nature')}
            out['hash'] = hash_band('places', key)
        else:
            v = danger['circles'][str(key)]
            out = {'bandits': v[0], 'nature': v[1], 'hash': hash_band('circles', key)}
        return out

    def danger_text(lv):
        """'Bandits: 2 Watch out · Hash: band 4 Rare · Nature: 1 Low'."""
        parts = []
        for ty in d_types:
            n = lv.get(ty['id'])
            if n is None:
                continue
            if ty.get('bands'):
                parts.append(f'{ty["title"]}: {T["band"]} {n} {w_bands[n]["name"]}' if n in w_bands else '')
            else:
                parts.append(f'{ty["title"]}: {n} {d_levels[n]["title"]}')
        return ' · '.join(x for x in parts if x)

    def danger_grid(lv=None):
        """The dialog's danger (#470, the author's layout): a row per type, Bandits [] [] [], Hash [] [] [], Nature [] [] [],
        boxes green, yellow and red, with an X in the box of the level, and no numbers on screen. Hash's five bands go on
        the three boxes by BAND_BOX. A screen reader hears the type and the level's word ("Bandits: Low", "Hash: Rare").
        With lv, the rows are filled now (a city, a land past the edge); without, it is the shared road-circle panel's,
        and the script picks each row's box and word from the pressed circle (data-pick, data-bandits, data-hash …)."""
        rows = ''
        for ty in d_types:
            n = lv.get(ty['id']) if lv is not None else None
            if lv is not None and n is None:
                continue
            band = bool(ty.get('bands'))
            box = BAND_BOX.get(n) if band else n
            if lv is not None and box not in (1, 2, 3):
                continue
            words = ({b: w['name'] for b, w in w_bands.items()} if band else {k: v['title'] for k, v in d_levels.items()})
            word_key = f'{ty["id"]}-band' if band else ty['id']
            pick = (lambda key: f' data-pick="{esc(key)}"') if lv is None else (lambda key: '')
            on = (lambda v, want: ' is-picked' if want is not None and v == want else '')
            boxes = ''.join(f'<span class="layer-map__danger-box layer-map__danger-box--{k}{on(k, box)}" data-value="{k}"></span>' for k in (1, 2, 3))
            said = ''.join(f'<span class="layer-map__danger-word{on(k, n)}" data-value="{k}">{esc(w)}</span>' for k, w in words.items())
            rows += (f'<li class="layer-map__danger-row"{" data-pick-any" if lv is None else ""}><span class="layer-map__danger-type">{esc(ty["title"])}</span>'
                     f'<span class="layer-map__danger-boxes" aria-hidden="true"{pick(ty["id"])}>{boxes}</span>'
                     f'<span class="layer-map__danger-said"{pick(word_key)}>{said}</span></li>')
        return f'<ul class="layer-map__danger-grid">{rows}</ul>' if rows else ''

    def danger_data(lv):
        """A road circle's levels for danger_grid()'s shared panel: each type's box (1 to 3) and Hash's own band."""
        out = ''
        for ty in d_types:
            n = lv.get(ty['id'])
            if n is None:
                continue
            if ty.get('bands'):
                if n in BAND_BOX:
                    out += f' data-{ty["id"]}="{BAND_BOX[n]}" data-{ty["id"]}-band="{n}"'
            elif n in d_levels:
                out += f' data-{ty["id"]}="{n}"'
        return out
    places = data['places']
    by_id = {p['id']: p for p in places}
    landmarks = {}
    for p in places:
        if p['kind'] == 'landmark':
            landmarks.setdefault(p['in'], []).append(p)

    panels, pins, lists = {}, [], []
    cities = {c['city']: c for c in data.get('city_maps', [])}   # cities with a map of their own (#219)
    extra_sources = []
    parts = city_districts.read()   # the kingdoms' districts, from the city views (World Lore Q&A › World Map, M38)
    hits, inside_marks = {}, {}
    md = [f'# {data["title"]}', '', data['blurb'], '']
    links = {}
    for p in places:
        if p['kind'] != 'landmark':
            links[p['id']] = lore.by_url(p['lore'], p['name']) if p.get('lore') else lore.entry(p['name'], p['kind'])

    def xy(p):
        """A place's X/Y beside its name, in small type, the way the author writes it: {x:1760;y:820} (#206)."""
        return f' <small class="layer-map__xy" translate="no">{{x:{p["x"]};y:{p["y"]}}}</small>'

    zw, zh = (data.get('zoom') or {}).get('w', 200), (data.get('zoom') or {}).get('h', 140)

    def zoom(p):
        """A close-up of the map around a place (#206): the same picture the page already shows, moved and enlarged
        inside a small window, so there is nothing new to download and nothing to keep in step. The window is zw x zh
        of the map's own pixels, centred on the place (pushed back inside the map at its edges)."""
        if not pics:
            return ''
        x0 = min(max(p['x'] - zw / 2, 0), W - zw)
        y0 = min(max(p['y'] - zh / 2, 0), H - zh)
        return (f'<div class="layer-map__closeup" style="aspect-ratio:{zw}/{zh}"><img src="{pics["plain"]}" alt="{esc(T["zoom"])}" loading="lazy" decoding="async" '
                f'style="width:{W / zw * 100:.2f}%;left:{-x0 / zw * 100:.2f}%;top:{-y0 / zh * 100:.2f}%"></div>')

    def lane_text(l):
        """A lane off the map, in words; with 'to', the land it leads to and that land's nature, which marks the lane (#471)."""
        text = (f'Off the map from {by_id[l["from"]]["name"]}, {l["heading"]}: {l["circles"]} circles to the edge' if l.get('from')
                else f'A lane {l["heading"]}: {l["circles"]} circles')
        if l.get('to') in by_id:
            n = ((danger.get('off_map') or {}).get(l['to']) or {}).get('nature')
            text += f'. {T["lane_to"]} {by_id[l["to"]]["name"]}' + (f', {T["lane_nature"]}: {d_levels[n]["title"]}' if n in d_levels else '')
        return text
    lanes_to = {}   # each land past the edge: the lanes that lead to it, listed in its dialog (#471)
    for l in data.get('lanes', []):
        if l.get('to'):
            lanes_to.setdefault(l['to'], []).append(lane_text(l))

    for kind, heading in (('city', 'Cities'), ('village', 'Villages'), ('poi', 'Points of interest')):
        rows = []
        md += [f'## {heading}', '']
        for p in sorted((p for p in places if p['kind'] == kind), key=lambda p: m.alpha_key(p['name'])):
            link = links[p['id']]
            facts = f'<div><dt>{esc(T["pop"])}</dt><dd>{p["pop"]:,}</dd></div>' if p.get('pop') else ''
            if p.get('ruins') and not p.get('pop'):   # a city that is only ruins now, with nobody left
                facts = f'<div><dt>{esc(T["pop"])}</dt><dd>{esc(T["no_pop"])}</dd></div>'
            dp = danger.get('places', {}).get(p['id'])
            edge = (danger.get('off_map') or {}).get(p['id']) if p.get('off_map') else None
            if edge and edge.get('nature') in d_levels:   # a land past the edge (#439): its nature level, in its dialog only
                facts += f'<div><dt>{esc(T["danger"])}</dt><dd>{danger_grid({"nature": edge["nature"]})}</dd></div>'
            if dp:   # the Danger types layer (#426): the city's own levels, as boxes (#470)
                facts += f'<div><dt>{esc(T["danger"])}</dt><dd>{danger_grid(levels("places", p["id"]))}</dd></div>'
            inside = ''
            md_line = (f'- **{p["name"]}** (X {p["x"]}, Y {p["y"]})' + (f', population {p["pop"]:,}' if p.get('pop') else '')
                       + ((', ruins' if p.get('pop') else ', ruins, no population') if p.get('ruins') else '')
                       + (f'; danger: {danger_text(levels("places", p["id"]))}' if dp else '')
                       + (f', off the map to the {p["off_map"]}' if p.get('off_map') else '')
                       + (f'; danger: {danger_text({"nature": edge["nature"]})}' if edge and edge.get('nature') in d_levels else ''))
            if link:
                md_line += f'. [{link["label"]}]({link["url"]})' + (' (Behind The Scenes)' if link['bts'] else '')
            md.append(md_line)
            if p['id'] in parts:
                md.append(f'  - {T["districts"]}: {", ".join(d["name"] for d in parts[p["id"]])}')
            marks = sorted(landmarks.get(p['id'], []), key=lambda l: (not l.get('n'), l.get('n', '').zfill(3), m.alpha_key(l['name'])))
            if p['id'] in cities:
                inside_marks[p['id']] = marks
            if marks:
                lis, shown = '', set()
                same = {}   # the landmarks that share a line, for the map's links (tools/map_page.py)
                for l in marks:
                    same.setdefault((l.get('n'), l['name']), []).append(f'places/{l["id"]}')
                for l in marks:
                    md.append(f'  - {"#" + l["n"] + " " if l.get("n") else ""}{l["name"]} (X {l["x"]}, Y {l["y"]}'
                              + (f'; on the {p["name"]} city map X {l["cx"]}, Y {l["cy"]}' if 'cx' in l else '') + ')')
                    if (l.get('n'), l['name']) in shown:   # several buildings under one name (six Crossing Buildings): one line
                        hits[l['id']] = hits.get(next(k['id'] for k in marks if (k.get('n'), k['name']) == (l.get('n'), l['name'])))
                        continue
                    shown.add((l.get('n'), l['name']))
                    hit = lore.by_url(l['lore'], l['name']) if l.get('lore') else lore.inside(l['name'], link, p['name'], l.get('n'))
                    hits[l['id']] = hit
                    num = f'<span class="layer-map__num" translate="no">#{esc(l["n"])}</span> ' if l.get('n') else ''
                    on_map = esc(' '.join(same[(l.get('n'), l['name'])]))
                    if hit:
                        page, _, anchor = hit['url'].partition('#')
                        href = f'{page}?mode=bts#{anchor}' if hit['bts'] else hit['url']
                        tag = f' <span class="layer-map__tag">{esc(T["bts_tag"])}</span>' if hit['bts'] else ''
                        lis += f'<li data-key="{on_map}">{num}<a href="{href}">{esc(l["name"])}</a>{tag}</li>'
                    else:
                        lis += f'<li data-key="{on_map}">{num}{esc(l["name"])}</li>'
                inside = f'<h4>{esc(T["inside"])} {esc(p["name"])}</h4><ul class="layer-map__inside">{lis}</ul>'
            city_btn = ''
            if p['id'] in cities:
                city_btn = (f'<p class="layer-map__sub-line"><button type="button" class="layer-map__sub-open" data-sub-open="{esc(p["id"])}">'
                            f'{esc(CITY_WORDS["button"])}</button> <span>{esc(CITY_WORDS["button_note"])}</span></p>')
            kind_label = f'{KIND[kind]} · {T["ruins"]}' if p.get('ruins') else KIND[kind]
            if p.get('off_map'):
                kind_label = f'{KIND[kind]} · {T["off_map_kind"]}'
            panels[p['id']] = (f'<h3><span>{esc(p["name"])}</span>{xy(p)}</h3><p class="layer-map__kind">{esc(kind_label)}</p>{zoom(p)}'
                               + (f'<dl class="layer-map__facts">{facts}</dl>' if facts else '') + city_btn
                               + (f'<h4>{esc(T["districts"])}</h4><ul class="layer-map__routes">' + ''.join(f'<li>{esc(d["name"])}</li>' for d in parts[p['id']])
                                  + '</ul>' if p['id'] in parts else '') + inside
                               + (f'<h4>{esc(T["lanes_here"])}</h4><ul class="layer-map__routes">'
                                  + ''.join(f'<li>{esc(t)}</li>' for t in lanes_to[p['id']]) + '</ul>' if p['id'] in lanes_to else '')
                               + (_more(link, T['more'], T['bts']) if link else f'<p class="layer-map__none">{esc(T["no_notes"])}</p>'))
            arrow = EDGE_ARROWS.get(p.get('off_map'))
            label = (f'{p["name"]} {arrow}' if p.get('off_map') == 'east' else f'{arrow} {p["name"]}') if arrow else p['name']
            pins.append({'id': p['id'], 'x': p['x'], 'y': p['y'], 'label': label, 'cls': kind, 'layer': 'places', 'edge': p.get('off_map') if arrow else ''})
            rows.append((p['id'], p['name']))
        md.append('')
        lists.append((heading, rows))
    for u in data.get('unnamed', []):
        pins.append({'id': '', 'x': u['x'], 'y': u['y'], 'cls': 'unnamed', 'layer': 'unnamed'})

    # ---- roads: circles drawn from their X/Y, one panel filled in by the script
    looks = data['looks']
    names = {p['id']: p['name'] for p in places}
    on_routes = {}
    route_rows, route_li = [], ''
    md += ['## Roads and sea lanes', '', 'Counted in the circles of the Vraki West March travel map.', '']
    for i, r in enumerate(data['routes']):
        rid = f'r{i + 1}'
        for c in r['ids']:
            on_routes.setdefault(c, []).append(rid)
        road = f'{names[r["from"]]} to {names[r["to"]]}' + (f' {T["by"]} {names[r["via"]]}' if r.get('via') else '')   # a second road (#426)
        text = f'{road}: {r["circles"]} circle' + ('' if r["circles"] == 1 else 's')
        route_li += f'<li data-route="{rid}">{esc(text)} <span class="layer-map__look">({esc(r["look"])})</span></li>'
        md.append(f'- {text} ({r["look"]})')
        first = next((c for c in data['circles'] if r['ids'] and c['id'] == r['ids'][len(r['ids']) // 2]), None)
        panels[rid] = (f'<h3>{esc(road)}</h3><p class="layer-map__kind">Road or sea lane</p>'
                       f'<dl class="layer-map__facts"><div><dt>Circles</dt><dd>{r["circles"]}</dd></div>'
                       f'<div><dt>On the map</dt><dd>{esc(r["look"])}</dd></div></dl>')
        route_rows.append((rid, f'{road} ({r["circles"]})', first))
    for i, l in enumerate(data.get('lanes', [])):
        rid = f'l{i + 1}'
        for c in l['ids']:
            on_routes.setdefault(c, []).append(rid)
        text = lane_text(l)
        route_li += f'<li data-route="{rid}">{esc(text)}</li>'
        md.append(f'- {text}')
    md.append('')
    circles_svg = ''
    for c in data['circles']:
        rs = ' '.join(on_routes.get(c['id'], []))
        circles_svg += (f'<ellipse class="layer-map__circle" cx="{c["x"]}" cy="{c["y"]}" rx="46" ry="36" fill="{looks[c["look"]]}" '
                        f'data-open="circle" data-n="{c["id"]}" data-look="{esc(c["look"])}" data-routes="{rs}" data-x="{c["x"]}" data-y="{c["y"]}"'
                        + (f' data-art="On the map\'s art this circle is {esc(c["art"])}."' if c.get('art') else '')
                        + (f' data-danger="{esc(danger_text(levels("circles", c["id"])))}"{danger_data(levels("circles", c["id"]))}'
                           if str(c['id']) in danger.get('circles', {}) else '') + '/>')
    # every circle's number, over the circles: an option the reader switches on ("Circle numbers")
    # a look can give its numbers a colour of their own ('numbers': deep blue's are blue, #447)
    nums = data.get('numbers', {})
    circles_svg += ''.join(f'<text class="layer-map__circle-n" x="{c["x"]}" y="{c["y"]}"'
                           + (f' style="fill:{nums[c["look"]]}"' if c['look'] in nums else '') + f'>{c["id"]}</text>' for c in data['circles'])
    panels['circle'] = (
        '<h3>Road circle <span data-fill="n" translate="no"></span></h3>'
        '<p class="layer-map__kind">A step of travel on the road tracking map</p>'
        '<dl class="layer-map__facts"><div><dt>Colour</dt><dd data-fill="look"></dd></div>'
        f'<div><dt>{esc(T["xy"])}</dt><dd translate="no">X <span data-fill="x"></span>, Y <span data-fill="y"></span></dd></div>'
        f'<div data-pick-any><dt>{esc(T["danger"])}</dt><dd>{danger_grid()}</dd></div></dl>'
        '<p class="layer-map__art" data-fill="art"></p>'
        f'<h4>On these roads</h4><ul class="layer-map__routes">{route_li}</ul>'
        '<p class="layer-map__none" data-no-routes hidden>Not on a road in the route table yet.</p>'
        f'<p>To travel, count the circles between two places. The rules are the Vraki West March campaign\'s: '
        f'<a href="{esc(m.CFG["dnd_url"])}">Travel by Circles</a>.</p>')

    # ---- water regions (their own 2400 x 1200 pixels, nested so they line up) and economic regions
    ww, wh = water['size']
    bands = {x['n']: x for x in water.get('bands', [])}
    groups = {g['id']: g for g in water['groups']}

    def d_path(shapes):
        return ''.join('M' + ' '.join(f'{x},{y}' for x, y in poly) + 'Z' for poly in shapes)
    water_svg, water_rows = '', []
    md += ['## Water regions', '']
    if water.get('status') != 'approved' and water.get('note'):
        md += [f'*{water["note"]}*', '']
    for r in sorted(water['regions'], key=lambda r: r['group'] != water['groups'][-1]['id']):
        band = bands.get(r.get('band'))
        style = f'--region:{r["color"]}' + (f';--band:{band["color"]}' if band else '')
        lx, ly = r['label'][0] * W / ww, r['label'][1] * H / wh
        water_svg += (f'<path class="layer-map__shape" data-open="w-{esc(r["id"])}" data-x="{lx:g}" data-y="{ly:g}" style="{style}" d="{d_path(r["shapes"])}"/>')
    labels_svg = ''
    for r in water['regions']:
        band = bands.get(r.get('band'))
        pid = f'w-{r["id"]}'
        pills = f'<li>{esc(groups[r["group"]]["label"])}</li><li>Name: {esc(r["origin"])}</li>' + (
            f'<li>{esc(water.get("band_label", "Band"))} {band["n"]}: {esc(band["name"])}</li>' if band else '')
        facts = f'<div><dt>Where</dt><dd>{esc(r["where"])}</dd></div><div><dt>Known from the lore</dt><dd>{esc(r["lore"])}</dd></div>'
        if r.get('band_note'):
            facts += f'<div><dt>{esc(water.get("band_label", "Band"))}</dt><dd>{esc(r["band_note"])}</dd></div>'
        note = f'<p class="layer-map__warn layer-map__warn--soft">{esc(water["note"])}</p>' if water.get('status') != 'approved' and water.get('note') else ''
        panels[pid] = (f'<h3><span class="layer-map__code" translate="no">{esc(r["id"])}</span> {esc(r["name"])}</h3>'
                       f'<p class="layer-map__kind">Water region</p><ul class="layer-map__pills">{pills}</ul>'
                       f'<dl class="layer-map__facts">{facts}</dl>{note}')
        lx, ly = r['label'][0] * W / ww, r['label'][1] * H / wh
        labels_svg += (f'<g class="layer-map__badge" data-open="{pid}" data-x="{lx:g}" data-y="{ly:g}" transform="translate({lx:g},{ly:g})">'
                       f'<rect x="{-(34 + 15 * len(r["id"])):g}" y="-30" width="{68 + 30 * len(r["id"])}" height="60" rx="14"/>'
                       f'<text y="14" text-anchor="middle">{esc(r["id"])}</text></g>')
        water_rows.append((pid, f'{r["id"]} {r["name"]}'))
        md.append(f'- **{r["id"]} {r["name"]}** ({groups[r["group"]]["label"].lower()}; name: {r["origin"]}). {r["where"]} {r["lore"]}'
                  + (f' {water.get("band_label", "Band")} {band["n"]}: {band["name"]}.' if band else ''))
    md.append('')
    eco_svg, eco_rows = '', []
    eco_link = next((s for p in lore.pages.values() for s in p.search if m.norm(s['t']).startswith('economicalregion') or m.norm(s['t']).startswith('economicregion')), None)
    md += ['## Economic regions', '']
    for e in data.get('economy', []):
        pid = f'e-{e["id"]}'
        cx = sum(x for x, _ in e['shapes'][0]) / len(e['shapes'][0]); cy = sum(y for _, y in e['shapes'][0]) / len(e['shapes'][0])
        eco_svg += f'<path class="layer-map__eco" data-open="{pid}" data-x="{cx:.0f}" data-y="{cy:.0f}" style="--region:{e["color"]}" d="{d_path(e["shapes"])}"/>'
        link = {'url': eco_link['u'], 'label': f'{eco_link["s"]} › {eco_link["t"]}', 'bts': bool(eco_link.get('b'))} if eco_link else None
        panels[pid] = (f'<h3>{esc(e["name"])}</h3><p class="layer-map__kind">Economic region</p>'
                       '<p>As outlined on the author\'s tracking map. The regions overlap around Forway.</p>' + _more(link, T['more'], T['bts']))
        eco_rows.append((pid, e['name']))
        md.append(f'- {e["name"]}')
    md.append('')
    # ---- factions (#426): where each bandit and black-market faction works, A to Z as in the map file
    fac_svg, fac_rows, fac_key = '', [], ''
    if data.get('factions'):
        md += ['## Factions', '', T['factions_note'], '']
    for f in data.get('factions', []):
        pid = f'f-{f["id"]}'
        base = re.sub(r'\s*\([^)]*\)', '', f['name'])   # "Beer Balls (and alike)" is the Beer Balls entry
        link = lore.entry(f['name'], 'faction') or lore.entry(f.get('lore', base).split(' › ')[-1], 'faction')
        paths = ''
        for a in f['areas']:
            style = f'--faction:{f["color"]}' + (f';--faction-fill:{a["opacity"]:g}' if 'opacity' in a else '')
            cls = 'layer-map__faction' + (' is-hatched' if a.get('hatched') else '') + (' is-faint' if f.get('faint') or a.get('reaches') else '')
            ring = a['shapes'][0]
            cx = sum(x for x, _ in ring) / len(ring); cy = sum(y for _, y in ring) / len(ring)
            paths += (f'<path class="{cls}" data-open="{pid}" data-x="{cx:.0f}" data-y="{cy:.0f}" style="{style}" d="{d_path(a["shapes"])}"/>')
        fac_svg += f'<g data-layer="faction-{esc(f["id"])}" data-faction="{esc(f["id"])}">{paths}</g>'
        kind = T['faction_gone'] if f.get('gone') else T['faction']
        panels[pid] = (f'<h3>{esc(f["name"])}</h3><p class="layer-map__kind">{esc(kind)}</p>'
                       f'<dl class="layer-map__facts"><div><dt>{esc(T["where"])}</dt><dd>{esc(f["where"])}</dd></div></dl>' + _more(link, T['more'], T['bts']))
        fac_rows.append((pid, f['name']))
        fac_key += (f'<li><button type="button" class="layer-map__key-btn" data-open="{pid}"><span class="layer-map__swatch'
                    + (' is-hatched' if all(a.get('hatched') for a in f['areas']) else '') + f'" style="--band:{f["color"]}"></span>{esc(f["name"])}</button></li>')
        md.append(f'- **{f["name"]}**: {f["where"]}.' + (f' [{link["label"]}]({link["url"]})' + (' (Behind The Scenes)' if link['bts'] else '') if link else ''))
    if data.get('factions'):
        md.append('')
    # ---- Fauna, Flora and Beasts and the land regions (#445)
    habs = None
    if hab:
        import habitats
        habs = habitats.build(hab, water, (W, H), lore, esc, lambda link: _more(link, T['more'], T['bts_life']), T,
                              os.path.join(m.ROOT, 'Legacy', 'Behind The Scenes', 'World Lore'))
        panels.update(habs['panels'])
        md += habs['md']
    # ---- danger types (#426): for the chosen type, the zones, each road painted circle by circle, each city's round area
    danger_svg = ''
    if danger:
        md += ['## Danger types', '', T['danger_note'], '']
        circ = {c['id']: c for c in data['circles']}
        circ_lv = {int(cid): levels('circles', cid) for cid in danger.get('circles', {})}
        place_lv = {pid: levels('places', pid) for pid in danger.get('places', {}) if pid in by_id}
        for ty in d_types:
            g, tid = '', ty['id']
            color = (lambda n: w_bands[n]['color']) if ty.get('bands') else (lambda n: d_levels[n]['color'])
            for n in sorted({z[tid] for z in zfile['zones']}):   # the zones, one shape per level
                shape = zones.join([z['shapes'] for z in zfile['zones'] if z[tid] == n])
                g += f'<path class="layer-map__danger-area" style="--level:{color(n)}" d="{d_path(shape)}"/>'
            pick = min if ty.get('bands') else max   # a road piece shows the worse of its two circles (band 1 is the most Hash)
            for r in data['routes']:
                ids = [c for c in r['ids'] if c in circ_lv and c in circ and circ_lv[c].get(tid)]
                for c1, c2 in zip(ids, ids[1:]):
                    lv = pick(circ_lv[c1][tid], circ_lv[c2][tid])
                    g += (f'<line class="layer-map__danger-road" x1="{circ[c1]["x"]}" y1="{circ[c1]["y"]}" x2="{circ[c2]["x"]}" y2="{circ[c2]["y"]}" '
                          f'style="--level:{color(lv)}"/>')
            for pid, lv in place_lv.items():
                pl, dp = by_id[pid], danger['places'][pid]
                if lv.get(tid):
                    g += (f'<circle class="layer-map__danger-city" data-open="{esc(pid)}" data-x="{pl["x"]}" data-y="{pl["y"]}" cx="{pl["x"]}" cy="{pl["y"]}" '
                          f'r="{dp["r"]}" style="--level:{color(lv[tid])}"/>')
            danger_svg += f'<g data-danger="{esc(ty["id"])}">{g}</g>'
        for pid, dp in sorted(danger.get('places', {}).items(), key=lambda kv: m.alpha_key(by_id[kv[0]]['name']) if kv[0] in by_id else ''):
            if pid in by_id:
                md.append(f'- {by_id[pid]["name"]}: {danger_text(place_lv[pid])}')
        md += ['', 'Each road circle has its own levels: its zone\'s (`/data/zones.json`), or its own where the author ruled one. All of them '
               'are in `/data/world-map.json` (`danger`).']
        md.append('')
    # ---- distance and height labels
    measures = ''
    for dd in data.get('distances', []):
        measures += f'<text class="layer-map__km" x="{dd["x"]}" y="{dd["y"]}" text-anchor="middle">{dd["km"]:,} Km</text>'
    for hh in data.get('heights', []):
        measures += f'<text class="layer-map__height" x="{hh["x"]}" y="{hh["y"]}" text-anchor="middle">Δ {hh["km"]:g} Km</text>'
    sc = data.get('scale', {})
    town_gates = city_gates.read()   # where the roads meet the cities' streets, from the city views

    svg = (f'<g data-layer="water"><svg viewBox="0 0 {ww} {wh}" width="{W}" height="{H}" preserveAspectRatio="none">{water_svg}</svg>{labels_svg}</g>'
           f'<g data-layer="economy">{eco_svg}</g>'
           f'<defs><pattern id="world-map-hatch" width="40" height="40" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
           f'<rect width="40" height="40" fill="#8b9599" fill-opacity=".25"/><rect width="14" height="40" fill="#3b4447" fill-opacity=".55"/></pattern></defs>'
           + (f'<defs>{habs["defs"]}</defs>' + ''.join(f'<g data-layer="land-{k}">{v}</g>' for k, v in habs['regions'].items())
              + f'<g data-layer="life">{habs["life"]}</g>' if habs else '') +
           f'<g data-layer="factions">{fac_svg}</g><g data-layer="danger">{danger_svg}</g>'
           f'<g data-layer="districts">{city_districts.svg(parts)}</g>'
           f'<g data-layer="small-roads">{city_gates.small_roads_svg(data)}</g>'
           f'<g data-layer="roads">{circles_svg}</g><g data-layer="gates">{city_gates.gates_svg(data, town_gates)}</g>'
           f'<g data-layer="measures">{measures}</g>')
    lists += [('Roads and sea lanes', [(rid, t) for rid, t, _ in route_rows]), ('Water regions', water_rows), ('Economic regions', eco_rows)]
    if fac_rows:
        lists.append(('Factions', fac_rows))
    if habs:
        lists.append(('Fauna, Flora and Beasts', habs['rows']))
        for kid, title in habitats.REGIONS:
            lists.append((title, habs['region_rows'][kid]))
    for rid, _, mid in route_rows:  # a road's row scrolls to the middle of the road
        if mid:
            panels[rid] += f'<span data-at="{mid["x"]},{mid["y"]}" hidden></span>'
    alt = 'The world map of Vraki: the Four Kingdoms, their cities, roads, lakes and seas.'
    images = []
    if pics:
        images = [{'src': pics['plain'], 'srcset': f'{pics["plain_s"]} 1200w, {pics["plain"]} {pics["w"]}w', 'sizes': '(min-width: 900px) 200vw, 300vw', 'alt': alt},
                  {'src': pics['names'], 'alt': '', 'layer': 'names'}]
    layers = []   # the layer tree (#432): a group can take its items from another part of the file (the factions)
    for l in data['layers']:
        l = dict(l)
        if l.get('items_from') == 'factions':
            l['items'] = [{'id': f'faction-{f["id"]}', 'title': f['name'], 'on': True, 'swatch': f['color']} for f in data.get('factions', [])]
        if l.get('items_from') == 'habitats':
            if not habs:
                continue
            l['items'] = habs['items']
        if l['id'] == 'travel' and not town_gates:
            l['items'] = [i for i in l['items'] if i.get('id') != 'gates']   # nothing to switch on before the gates arrive
        if l['id'] == 'regions' and not parts:
            l['items'] = [i for i in l['items'] if i.get('id') != 'districts']
        layers.append(l)
    key = ''.join(f'<li><span class="layer-map__swatch" style="--band:{x["color"]}"></span>{esc(water.get("band_label", "Band"))} {x["n"]}: {esc(x["name"])}</li>'
                  for x in water.get('bands', []))
    note = ''
    if water.get('status') != 'approved' and water.get('note'):
        note = f'<p class="layer-map__note" data-needs="water">{esc(water["note"])}</p>'
    scale = (f'<p class="layer-map__scale">Scale, from the author\'s tracking map: one grid square is <span translate="no">{esc(sc.get("grid", ""))}</span> '
             f'(<span translate="no">{esc(sc.get("grid_area", ""))}</span>, <span translate="no">{esc(sc.get("grid_pop", ""))}</span>), so the whole map is about '
             f'{W * sc["km_per_px"]:,.0f} by {H * sc["km_per_px"]:,.0f} Km. {esc(sc.get("note", ""))}</p>') if sc.get('km_per_px') else ''
    after = ''   # the Hash bands' key is under Danger types › Hash now (#435)
    if fac_key:
        after += f'<div data-needs="factions"><p class="layer-map__caption">{esc(T["factions_note"])}</p><ul class="layer-map__key">{fac_key}</ul></div>'
    if d_levels:
        after += (f'<div data-needs="danger"><div class="layer-map__key-levels"><ul class="layer-map__key">'
                  + ''.join(f'<li><span class="layer-map__swatch" style="--band:{lv["color"]}"></span>{lv["n"]} {esc(lv["title"])}</li>' for lv in d_levels.values())
                  + f'</ul><p class="layer-map__caption">{esc(T["danger_note"])}</p></div>')
        if key:
            after += (f'<div class="layer-map__key-bands"><ul class="layer-map__key">{key}</ul><p class="layer-map__caption">{esc((water.get("bands_note", "") + " " + T["hash_note"]).strip())}</p></div>')
        after += '</div>'
    if habs:
        after += (f'<div data-needs="life"><p class="layer-map__caption">{esc(T["life_note"])}</p>{habs["keys"]}</div>'
                  f'<style>{habs["style"]}</style>')
    subs = []
    for cid, cm in cities.items():   # each city map (#219): the same component, over the city's own picture
        pic = _city_picture(b, m, cm['picture'])
        alt = m.ALT.get(cm['picture'], {}).get('alt') or cm['title']
        subs.append({'id': cid, 'title': cm['title'],
                     'html': city_map_html(f'city-map-{cid}', cm, by_id[cid], inside_marks.get(cid, []), hits, pic, alt, {'more': T['more'], 'bts': T['bts']})})
        md += [f'## {cm["title"]}', '', f'![{alt}]({pic["src"] if pic else ""})', '',
               'Ways out, written in Vraki on the city map: ' + ', '.join(f'{e["name"]} (X {e["x"]}, Y {e["y"]})' for e in cm.get('exits', [])) + '.', '']
        p_src = cm['picture']
        if p_src not in data['pictures'].values():
            extra_sources.append(p_src)
    html = layer_map_html('world-map', (W, H), data['title'], images, layers, svg, pins, panels, lists, note=note, after=after, remember='hoow-world-map',
                          subs=subs)

    import travel   # /data/travel.json, and the old travel planner for the campaign (#519)
    lv_all = {'circles': circ_lv, 'places': place_lv} if danger.get('circles') else {}
    travel.build(b, m, data, lv_all)

    # What the page shows: the shared map and trip planner of Vraki Atlas, and everything above as cards under it. The
    # layer map (html) is only made for the Vraki West March campaign now (_share), until its travel map has moved too.
    import map_page
    import shared_map
    shared_map.publish(b.out)
    key_list = ''
    if d_levels:
        key_list += (f'<ul class="layer-map__key">' + ''.join(f'<li><span class="layer-map__swatch" style="--band:{lv["color"]}"></span>{lv["n"]} {esc(lv["title"])}</li>'
                     for lv in d_levels.values()) + f'</ul><p class="layer-map__caption">{esc(T["danger_note"])}</p>')
        if key:
            key_list += f'<ul class="layer-map__key">{key}</ul><p class="layer-map__caption">{esc((water.get("bands_note", "") + " " + T["hash_note"]).strip())}</p>'
    travel_note = (f'<p class="map-note">To travel, count the circles between two places. The rules are the Vraki West March campaign\'s: '
                   f'<a href="{esc(m.CFG["dnd_url"])}">Travel by Circles</a>.</p>')
    body = map_page.build('world', data['title'], lists, panels, {f'r{i + 1}': r['ids'] for i, r in enumerate(data['routes']) if r['ids']},
                          {'Factions': T['factions_note'], 'Fauna, Flora and Beasts': T['life_note']}, key_list,
                          ''.join(map_page.city_map(sb['id'], sb['title'], sb['html']) for sb in subs), '/lore/economy/?mode=bts#cat-travel')

    p = m.Page('/lore/map/', data['title'], 'World Lore', desc=data['blurb'])
    src_note = (f'<p class="src">Points, roads and regions: <a href="{m.GH_BLOB}{quote("content/world-map.json")}" translate="no">content/world-map.json</a> and '
                f'<a href="{m.GH_BLOB}{quote("content/" + data["water"])}" translate="no">content/{esc(data["water"])}</a>, with the borders in <a href="{m.GH_BLOB}content/zones.json" translate="no">content/zones.json</a>, drawn over '
                + ' and '.join(f'<a href="{m.GH_BLOB}{quote(data["pictures"][k])}" translate="no">{esc(os.path.basename(data["pictures"][k]))}</a>' for k in ('plain', 'names'))
                + '. The same data for other projects: <a href="/data/world-map.json" translate="no">/data/world-map.json</a>. '
                '<a href="/about/ai-disclosure/">AI disclosure</a></p>')
    p.html = f'<p class="lead">{esc(data["blurb"])}</p>{body}{travel_note}{scale}{src_note}'
    p.md_public = '\n'.join(md)
    p.extra_css = ['/css/world-map.css']
    p.extra_js = ['/js/world-map.js']
    p.sources = [data['pictures']['plain'], data['pictures']['names']] + extra_sources
    p.card = data['blurb']
    p.body_class = 'page-map'
    p.search.append({'t': data['title'], 'u': '/lore/map/', 's': 'World Lore', 'x': data['blurb'], 'b': False})
    for r in water['regions']:
        p.search.append({'t': r['name'], 'u': f'/lore/map/#w-{r["id"]}', 's': data['title'], 'x': f'{r["where"]} {r["lore"]}', 'b': False})
    os.makedirs(os.path.join(b.out, 'data'), exist_ok=True)
    # published with every zone name turned back into shapes and lists, so other projects need nothing but these files
    for name, text in zip(('world-map.json', data['water'], 'habitats.json', 'zones.json'), published):
        with open(os.path.join(b.out, 'data', name), 'w', encoding='utf-8') as f:
            f.write(text + '\n')
    _share(b, m, data, html + scale)
    map_page.share(b.out, m.CFG['base_url'], body, [(l['code'], m.i18n.load_meta(l['code']), m.i18n.load_store(l['code'])) for l in m.i18n.languages(m.CFG)])
    b.add(p)
    b.world_map = {'links': links, 'pics': pics, 'differ': lore.differ}
    if os.environ.get('WORLD_MAP_REPORT'):
        for row in lore.differ:
            print('world map: name differs', row)
    return p
