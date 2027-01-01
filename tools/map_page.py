"""The Interactive World Map page's own parts (/lore/map/): the shared map and trip planner of Vraki Atlas, and under them
everything on the map as cards to read.

The map and the planner are the Atlas's (content/shared-map/, tools/shared_map.py). This page says what they show here:
which layers are on and offered, where each thing leads in the World Lore, and every word and name in the page's own
language. site/js/world-map.js puts them on the page and opens the cards, site/css/world-map.css is how it looks.

build() gets the cards from tools/world_map.py, which reads them from the World Lore and the map's data. Each card says its
key on the shared map (data-key="places/forway"), and that is the one list the script reads: what a thing is called, where
it leads, and what an old address such as #w-F1 opens. The page reads whole without JavaScript, only without the map.

Words the scripts show are written in the page (data-word, data-name), so the translations reach them like everything else.
"""
import html as H
import json
import os
import re

import shared_map
from habitats import water_name

ON = 'cities villages pois landmarks roads'
OFFER = 'towns ' + ON + ' seasons banners unnamed numbers small-roads measures districts zones water economy lands creatures factions danger'
REMEMBER = 'hoow-world-map'
YEAR = 1039   # the A.G. year that the map shows, on today's date; the Bahyum-meter follows it on a page with a map
WORDS = {
    'title': 'Everything on the map', 'show': 'Show on the map', 'about': 'All about it', 'close': 'Close',
    'towns': 'Pictures of the towns (drafts)',   # said instead of the map's own word for that layer, until they're official
    'towns-note': 'Layers also has pictures of the towns from above. They are drafts from Vraki Atlas, drawn by code an AI wrote from the author\'s sketches, and they can still change.',
    'seasons-note': 'Layers also has the seasons: the map as it is on today\'s date in Vraki, without snow. Mitsukiven and Feiourm drew the original world map, and on top of it AI was used to change its layers, for the seasons and above all for the transition between them.',
    'seasons-more': 'How they were made',
    'loading': 'The map is loading. It needs JavaScript; everything on it is listed below too.', 'keys': 'What the colours mean',
}
# what starts an old address (#w-F1), and the list of the shared map it became
PREFIX = {'w-': 'water', 'e-': 'economy', 'f-': 'factions', 'life-': 'creatures', 'land-': 'lands'}


def esc(s):
    return H.escape(str(s if s is not None else ''), quote=True)


def key_of(pid, roads):
    """The key on the shared map of what a card is about. roads: {id of a road's card: its circles}. A road is shown by the
    circle in its middle."""
    if pid in roads:
        return f'circles/{roads[pid][len(roads[pid]) // 2]}'
    for start, what in PREFIX.items():
        if pid.startswith(start):
            return f'{what}/{pid[len(start):]}'
    return f'places/{pid}'


def _words(known):
    """Every word and name of the map and the planner that no card says, for the script to read."""
    all_ = shared_map.words()
    spans = ''.join(f'<span data-word="{esc(k)}">{esc(v)}</span>' for k, v in all_['words'].items())
    spans += ''.join(f'<span data-name="{esc(k)}">{water_name(v, esc) if k.startswith(("water/", "zones/")) else esc(v)}</span>'
                     for k, v in all_['names'].items() if k not in known)
    return f'<div class="map-words" hidden>{spans}</div>'


def build(uid, title, lists, panels, roads, notes=None, keys='', rules=''):
    """The page's HTML from the planner to the last list. lists: [(heading, [(card id, name)])]; panels: {card id: HTML};
    roads: {id of a road's card: [its circles, in order]}; notes: {heading: a line above that list};
    keys: what the colours of the layers mean; rules: where the planner's link to the travel rules leads."""
    T, notes, known, out = WORDS, notes or {}, set(), ''
    names = shared_map.words()['names']
    for heading, rows in lists:
        cards = ''
        for row in rows:
            pid, name = row[:2]
            key = key_of(pid, roads)
            named = names.get(key) == name   # else ("F1 Itanema Bay") the name is said apart, in _words()
            if named:
                known.add(key)
            road = f' data-circles="{" ".join(map(str, roads[pid]))}"' if pid in roads else ''
            cards += (f'<details class="map-card" id="{esc(pid)}" data-key="{esc(key)}"{road}{" data-named" if named else ""}><summary>{esc(name)}</summary>'
                      f'<div class="map-card__body">{panels.get(pid, "")}</div></details>')
        note = f'<p class="map-list__note">{esc(notes[heading])}</p>' if notes.get(heading) else ''
        out += (f'<details class="map-list"><summary>{esc(heading)} <span class="layer-map__count">{len(rows)}</span></summary>'
                f'{note}{cards}</details>')
    if keys:
        keys = f'<details class="map-list map-list--keys"><summary>{esc(T["keys"])}</summary>{keys}</details>'
    return (
        f'<div class="map-travel" id="travel" data-map="#{esc(uid)}" data-rules="{esc(rules)}"></div>'
        f'<div class="map-world" id="{esc(uid)}" role="region" aria-label="{esc(title)}" data-on="{ON}" data-offer="{OFFER}" data-remember="{REMEMBER}" data-year="{YEAR}">'
        f'<p class="map-world__wait">{esc(T["loading"])}</p></div>'
        f'<p class="map-note">{esc(T["towns-note"])}</p>'
        f'<p class="map-note">{esc(T["seasons-note"])} <a href="/writers-room/#seasons">{esc(T["seasons-more"])}</a></p>'
        f'<h2 class="map-all">{esc(T["title"])}</h2><div class="map-lists">{keys}{out}</div>'
        f'<dialog class="map-about" aria-label="{esc(T["about"])}"><form method="dialog"><button class="map-close" aria-label="{esc(T["close"])}">×</button></form>'
        f'<div class="map-card__body"></div></dialog>'
        f'<div hidden><span data-word="show">{esc(T["show"])}</span><span data-word="about">{esc(T["about"])}</span>'
        f'<span data-word="towns">{esc(T["towns"])}</span></div>'
        + _words(known))


def handed_over(body, base, code='en', meta=None, store=None):
    """{'words', 'names', 'links'} of the page in one language, by the keys of the shared map: what site/js/world-map.js
    reads off the page, for another website. Only what is translated is in it, and in English only the links."""
    import time_keeper
    from lxml import html as LH
    whole = f'<div>{body}</div>'
    root = LH.fragment_fromstring(whole if code == 'en' else time_keeper.localized(whole, code, meta, store))
    said = {'words': {}, 'names': {}}
    if code != 'en':
        for what, kind in (('word', 'words'), ('name', 'names')):
            said[kind] = {el.get(f'data-{what}'): el.text_content() for el in root.xpath(f'//*[@data-{what}]') if el.get('lang') != 'en'}
        said['names'].update((card.get('data-key'), card.find('summary').text_content()) for card in root.xpath('//details[@data-named]')
                             if card.find('summary').get('lang') != 'en')
        for own in WORDS:   # the page's, and not the map's
            said['words'].pop(own, None)
    links = {}
    leads = [(li, li.find('a')) for li in root.xpath('//details[contains(@class, "map-card")]//li[@data-key]')]
    leads += [(card, a) for card in root.xpath('//details[contains(@class, "map-card")]') for a in card.find_class('layer-map__more')[:1]]
    for el, a in leads:
        if a is None:
            continue
        href = a.get('href')
        for key in el.get('data-key').split():
            links[key] = {'href': base + href if href.startswith('/') else href, **({'spoilers': True} if re.search(r'[?&]mode=bts', href) else {})}
    return {**said, 'links': links}


def share(out, base, body, langs=()):
    """For the other websites that show the shared map: /data/map-words.json has where each thing leads in the World Lore,
    and /data/map-words.<code>.json the same in one of the website's languages, with the map's words and names as the
    pages have them, so that nothing is translated twice. langs: [(code, meta, store)]."""
    for code, meta, store in (('en', None, None), *langs):
        its = {
            '_about': 'For a website that shows the world map of Vraki Atlas (map/vraki-map.js): its words, names and links to the World Lore, by key. '
                      'Written by the build of www.husbandoutworld.com (tools/map_page.py). What has no translation yet is left out.',
            'format': 1, 'language': code, **handed_over(body, base, code, meta, store)}
        with open(os.path.join(out, 'data', f'map-words{"" if code == "en" else "." + code}.json'), 'w', encoding='utf-8') as f:
            json.dump(its, f, ensure_ascii=False, indent=0, sort_keys=False)
            f.write('\n')
