"""The finished website: the real build, run once (the `site` fixture), and then read page by page as a visitor, a search
engine or another project would. What is compared comes from the sources (Legacy, content/), never from the build."""
import glob
import json
import os
import re

import pytest
from lxml import html


@pytest.fixture(scope='module')
def out(site):
    return site[0]


@pytest.fixture(scope='module')
def page(out):
    """page('/lore/cities/') -> its HTML, parsed once."""
    seen = {}

    def read(url):
        if url not in seen:
            seen[url] = html.parse(os.path.join(out, url.strip('/'), 'index.html')).getroot()
        return seen[url]
    return read


@pytest.fixture(scope='module')
def data(out):
    return lambda name: json.load(open(os.path.join(out, 'data', name + '.json'), encoding='utf-8'))


def text(out, name):
    return open(os.path.join(out, name), encoding='utf-8').read()


def path_of(url):
    return '/' + url.split('/', 3)[3] if url.startswith('http') else url


def same(s):
    return re.sub(r'\W+', '', s).lower()


# ------------------------------------------------------------------ every page

def test_every_page_has_what_every_page_has(out, page, data):
    pages = data('pages')
    assert len(pages) > 100 and len({p['url'] for p in pages}) == len(pages)
    for p in pages:
        root = page(path_of(p['url']))
        ids = root.xpath('//@id')
        assert len(ids) == len(set(ids)), (p['url'], sorted({i for i in ids if ids.count(i) > 1})[:5])
        assert root.xpath('string(//title)').strip() and (root.xpath('string(//h1)').strip() or not re.match('/(lore|novel|glossary)/', path_of(p['url']))), p['url']
        assert root.xpath('//meta[@name="description"]/@content')[0].strip(), p['url']
        assert root.xpath('//link[@rel="canonical"]/@href') == [p['url']]
        assert root.xpath('//*[contains(@class, "time-keeper")]') and root.xpath('//*[contains(@class, "castle-mood")]') and root.xpath('//dialog[@id="spoiler-dialog"]'), p['url']


def test_every_page_has_a_markdown_twin(out, data):
    for p in data('pages'):
        twin = text(out, path_of(p['markdown']).lstrip('/'))
        assert twin.startswith('---\n') and f'url: {p["url"]}' in twin and 'base64,' not in twin, p['url']
        public, notes = twin.find('PUBLIC LAYER'), twin.find('BEHIND THE SCENES LAYER')
        assert public < 0 or notes < 0 or public < notes


def test_the_debug_page_stays_out_of_sight(out, page, data):
    assert 'noindex' in page('/debug/').xpath('//meta[@name="robots"]/@content')[0]
    for f in ('sitemap.xml', 'llms.txt', 'data/pages.json'):
        assert '/debug/' not in text(out, f), f
    assert not os.path.exists(os.path.join(out, 'debug', 'index.md'))


def test_search_console_keeps_its_file(out):
    name = 'google0c08003a2b869d98.html'
    assert text(out, name) == open(os.path.join(os.path.dirname(os.path.dirname(__file__)), name), encoding='utf-8').read()


# ------------------------------------------------------------------ the two layers

def in_notes(el):
    return any('bts' in (a.get('class') or '').split() for a in [el, *el.iterancestors()])


def test_what_the_search_finds_is_there_and_in_its_layer(page, data):
    wrong = []
    for e in data('search'):
        url, _, anchor = e['u'].partition('#')
        found = page(url).xpath('//*[@id=$a]', a=anchor) if anchor else [None]
        if not found or (anchor and not e['b'] and in_notes(found[0])):
            wrong.append(e['u'])
    assert wrong == [], 'a dead link, or a public result that leads into Behind The Scenes'


def test_the_glossary_leads_to_its_entries(page, data):
    glossary = data('glossary')
    for g in glossary:
        url, _, anchor = g['url'].partition('#')
        found = page(path_of(url)).xpath('//*[@id=$a]', a=anchor)
        assert found, g['url']
    assert {'Forway', 'Sanbi'} <= {g['term'] for g in glossary if g['public']}


def test_the_public_bundles_hold_no_notes(out, data):
    for f in glob.glob(os.path.join(out, 'llms', '*.txt')) + [os.path.join(out, 'llms-full.txt')]:
        t = open(f, encoding='utf-8').read()
        if not f.endswith('-bts.txt'):
            assert 'BEHIND THE SCENES LAYER: the author' not in t, f
    listed = text(out, 'llms.txt')
    for f in glob.glob(os.path.join(out, 'llms', '*.txt')):
        assert '/llms/' + os.path.basename(f) in listed


def test_the_writers_room_is_not_lore(out, page, data):
    assert not [g for g in data('glossary') if 'writers-room' in g['url']]
    found = [e for e in data('search') if e['u'].startswith('/writers-room/')]
    assert len(found) == 1 and found[0]['b'] and page('/writers-room/').xpath('//*[@data-ask-on-open]')


# ------------------------------------------------------------------ the novel and the lore

def test_the_novel_is_all_there_in_order(site, page):
    out, build = site
    for vol in build.CFG['volumes']:
        src = build.fix_typos(build.read_legacy(os.path.join(build.BTS, vol['source'])), 'Legacy/Behind The Scenes/' + vol['source'])
        said = [x for x in src.split('\n') if len(x) > 120 and not re.search(r'[\[\]<>|]', x)]
        folders = glob.glob(os.path.join(out, 'novel', vol['slug'], '*', 'index.html'))
        shown = same(' '.join(page(f[len(out):-len('index.html')]).xpath('string(//main)') for f in folders))
        missing = [x for x in said if same(x) not in shown]
        assert len(said) > 300 and [x[:80] for x in missing if 'work of fiction' not in x] == [], vol['slug']


def test_entries_are_a_to_z_in_their_category(site, page):
    out, build = site
    first = {build.alpha_key(x) for x in ('Documentation Notation', 'Distance Cost Tier', 'Food Chains', 'Isekai History', 'How names work', 'Family trees')}
    checked = 0
    for t in build.CFG['topics']:
        if t.get('order') == 'source' or not os.path.exists(os.path.join(out, 'lore', t['slug'])):
            continue
        cats = [[]]
        for li in page(f'/lore/{t["slug"]}/').xpath('//nav[contains(@class, "toc")]//li'):
            if 'toc-cat' in li.get('class'):
                cats.append([])
            elif build.alpha_key(li.text_content()) not in first:
                cats[-1].append(build.alpha_key(li.text_content()))
        # after the last one come the blog's own sections that no entry of the doc matches, A to Z among themselves
        cats[-1:] = next([cats[-1][:i], cats[-1][i:]] for i in range(len(cats[-1]) + 1) if cats[-1][:i] == sorted(cats[-1][:i]) and cats[-1][i:] == sorted(cats[-1][i:])) if cats[-1] else []
        for names in cats:
            assert names == sorted(names), t['slug']
            checked += len(names)
    assert checked > 200


def test_topics_are_a_to_z(site, page):
    build = site[1]
    titles = {t['slug']: t['title'] for t in build.CFG['topics']}
    for g in build.CFG['lore_groups']:
        names = [titles[s] for s in g['topics'] if s in titles]
        assert names == sorted(names, key=build.alpha_key), g['title']
        links = [h for h in page('/lore/').xpath('//main//a/@href')]
        assert all(f'/lore/{s}/' in links for s in g['topics'] if s in titles)


def test_the_calendar_shows_what_the_docs_say(site, page):
    root = page('/lore/calendar/')
    words = root.xpath('string(//main)')
    assert all(m in words for m in ('Asa', 'Paulin', 'Moacir', 'Adrian')) and '1039' in words
    links = {h.split('#')[0] for h in root.xpath('//main//a/@href') if h.startswith('/')}
    assert {'/lore/characters/', '/novel/vol-1/prologue/'} <= links, 'birthdays, and the days of the story'


# ------------------------------------------------------------------ the map, the travel rules and what other projects read

def test_every_place_of_the_map_has_its_card(page, data, content):
    root = page('/lore/map/')
    cards = set(root.xpath('//details[contains(@class, "map-card")]/@id'))
    keys = set(root.xpath('//details[contains(@class, "map-card")]/@data-key'))
    world = content('world-map.json')
    assert {p['id'] for p in world['places'] if p.get('kind') in ('city', 'kingdom', 'village')} <= cards
    assert {f'water/{r["id"]}' for r in content('water-regions.json')['regions']} <= keys
    for href in root.xpath('//details[contains(@class, "map-card")]//a/@href'):
        if href.startswith('/') and '#' in href:
            url, _, anchor = href.partition('#')
            assert page(url.split('?')[0]).xpath('//*[@id=$a]', a=anchor), href


def test_published_shapes_come_from_the_zones(data, content):
    assert 'shape' not in json.dumps(content('water-regions.json')['regions'][0])
    for name, rows in (('water-regions', 'regions'), ('habitats', 'areas')):
        for r in data(name)[rows]:
            assert r.get('shapes') or r.get('shape') or r.get('circles') or not r.get('zones'), (name, r.get('id'))


def test_the_mail_between_two_embassies(data):
    mail = data('winga-mail')
    towns, days = [e[0] if isinstance(e, list) else e for e in mail['embassies']], mail['days']
    assert days[towns.index('sanbi')][towns.index('forway')] == 3, 'the days the World Lore names'
    assert all((d == 0) == (i == j) and d == days[j][i] for i, row in enumerate(days) for j, d in enumerate(row))


def test_every_data_file_can_be_read(out):
    files = glob.glob(os.path.join(out, 'data', '**', '*.json'), recursive=True)
    assert len(files) > 100
    for f in files:
        json.load(open(f, encoding='utf-8'))


def test_a_public_family_tie_has_a_public_source(data):
    fam = data('families')
    assert len(fam['names']) > 50 and {r['layer'] for r in fam['relations']} == {'public', 'behind-the-scenes'}
    for r in fam['relations']:
        hidden = [s['file'] for s in r['sources'] if not re.match(r'Legacy/(Public|Behind The Scenes/(Light Novel/Arc #1|World Lore/))|content/', s['file'])]
        assert r['layer'] != 'public' or hidden == [], (r['a'], r['b'], hidden)


# ------------------------------------------------------------------ the pages with something to use

def test_every_game_keeps_what_it_says_it_keeps(site, page):
    build = site[1]
    games = build.CFG['playground']['games']
    assert len({g['n'] for g in games}) == len(games), 'a number in a shared link belongs to one game for good'
    titles = [t.strip() for t in page('/playground/').xpath('//main//*[contains(@class, "fasttab__title")]/text()')]
    assert len(titles) == len(games) and titles == sorted(titles, key=build.alpha_key)
    privacy = open(os.path.join(build.ROOT, 'PRIVACY.md'), encoding='utf-8').read()
    assert all(s['key'] in privacy for s in build.CFG['saves'])


def test_the_facts_of_the_build(out, data):
    stats = json.loads(text(out, 'stats.json'))
    assert stats['site']['pages'] >= len(data('pages')) and stats['site']['extras']['glossary'] == len(data('glossary'))
    assert stats['site']['extras']['volumes'] == 3


def test_tech_specs_count_and_link(page):
    root = page('/tech-specs/')
    specs = root.xpath('//main//section[contains(concat(" ", @class, " "), " spec ")]')
    assert len(specs) > 10 and all(s.xpath('.//*[contains(@class, "fc__chain")]') for s in specs), 'each one opens with a flowchart'
    for a in root.xpath('//main//a/@href'):
        if a.startswith('#'):
            assert root.xpath('//*[@id=$a]', a=a[1:]), a


# ------------------------------------------------------------------ another language

def test_the_site_in_arabic(out, page, data):
    en, ar = page('/lore/'), page('/ar/lore/')
    assert ar.get('lang') == 'ar' and ar.get('dir') == 'rtl' and en.get('dir') in (None, 'ltr')
    assert ar.xpath('string(//h1)') != en.xpath('string(//h1)')
    ids = lambda r: set(r.xpath('//main//@id'))
    assert ids(en) == ids(ar), 'a link to a part of a page works in every language'
    inside = [h for h in ar.xpath('//main//a/@href') if h.startswith('/lore/')]
    assert inside == [], 'links stay inside the language'
    assert ar.xpath('//link[@rel="alternate"][@hreflang="en"]/@href')
    found, plain = data('search.ar'), data('search')
    assert [(e['u'], e['b']) for e in found] == [(e['u'], e['b']) for e in plain]
    assert sum(e['t'] != p['t'] for e, p in zip(found, plain)) > len(plain) * .5 and all(e.get('e', e['t']) == p['t'] for e, p in zip(found, plain)), 'the English name still finds it'


# ------------------------------------------------------------------ nothing typed twice

def test_the_chronology_is_the_workbooks(site, page):
    import openpyxl
    build = site[1]
    wb = openpyxl.load_workbook(glob.glob(os.path.join(build.BTS, 'Light Novel', 'Story Chronology.xlsx'))[0], data_only=True)
    for vol in (1, 2, 3):
        sheet = next(s for s in wb if s.title.lower().startswith(f'vol {vol}'))
        said = {str(c).strip() for row in sheet.iter_rows(values_only=True) for c in row if isinstance(c, str) and len(c) > 25}
        shown = same(page(f'/novel/vol-{vol}/').xpath('string(//main)'))
        assert [s for s in said if same(s) not in shown][:3] == [], vol
