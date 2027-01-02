"""Names and families on the Characters page (tools/families.py), with a made-up family."""
import json

import pytest

from families import Families, badge, family_tree_html

TEXTS = {'novel.md': 'Ana is *Bob’s* mother.  Cy is his father too. Dee is the twin of Bob. Eve married Bob. Kit is their child. Lou is a cousin of Bob. Gus stands beside Eve.',
         'lore.md': 'Kit has a child, Zoe. The public says: Ana and Cy are together.'}
TITLES = ['Ana Sanbi Royal', 'Bob Sanbi Royal', 'Cy Forway Night', 'Dee Sanbi Royal', 'Eve Gandew Moon', 'Gus Gandew', 'Kit Sanbi Royal', 'Lick']


def tie(a, kind, b, line, source='novel', **more):
    return {'a': a, 'is': kind, 'b': b, 'cite': [[source, line]], **more}


def relations():
    return [tie('Ana Sanbi Royal', 'parent', 'Bob Sanbi Royal', 'Ana is Bob’s mother'), tie('Cy Forway Night', 'parent', 'Bob Sanbi Royal', 'Cy is his father too'),
            tie('Ana Sanbi Royal', 'partner', 'Cy Forway Night', 'Ana and Cy are together', 'lore', label='together'),
            tie('Dee Sanbi Royal', 'twin', 'Bob Sanbi Royal', 'Dee is the twin of Bob'), tie('Bob Sanbi Royal', 'spouse', 'Eve Gandew Moon', 'Eve married Bob', note='at night'),
            tie('Bob Sanbi Royal', 'parent', 'Kit Sanbi Royal', 'Kit is their child'), tie('Eve Gandew Moon', 'parent', 'Kit Sanbi Royal', 'Kit is their child'),
            tie('Kit Sanbi Royal', 'parent', 'Zoe', 'Kit has a child, Zoe', 'lore'), tie('Lou', 'cousin', 'Bob Sanbi Royal', 'Lou is a cousin of Bob'),
            tie('Gus Gandew', 'sibling', 'Eve Gandew Moon', 'Gus stands beside Eve')]


@pytest.fixture
def make(tmp_path):
    for name, text in TEXTS.items():
        (tmp_path / name).write_text(text, encoding='utf-8')

    def family(rels=None, **more):
        data = {'sources': {'novel': 'novel.md', 'lore': 'lore.md'}, 'public_sources': ['novel'], 'note': ['One.', 'Two.'], 'for_ai': ['A guild is no family.'],
                'badges': {'_about': 'x', 'Royal': {'full': 'Royal Family'}, 'Gus Gandew': {'other': 'an official'}}, 'relations': relations() if rels is None else rels, **more}
        (tmp_path / 'families.json').write_text(json.dumps(data), encoding='utf-8')
        return Families(str(tmp_path), str(tmp_path / 'families.json'), TITLES, ['The public says: Ana and Cy are together.'])
    return family


anchor = lambda name: name.split()[0].lower()
link = lambda key, path: (key, f'/src/{path}')


def test_a_name_is_read_as_name_place_guild():
    assert badge('Ana Sanbi Royal', {}) == {'name': 'Ana', 'place': 'Sanbi', 'guild': 'Royal', 'other': ''}
    assert badge('Lick', {})['place'] == ''
    assert badge('Ana Sanbi Royal', {'Royal': {'full': 'Royal Family'}})['full'] == 'Royal Family'
    assert badge('Gus Gandew Old', {'Gus Gandew Old': {'other': 'an official'}})['guild'] == '', 'not everybody has a guild in the name'


def test_a_tie_needs_the_sources_own_words(make):
    with pytest.raises(SystemExit, match="its line isn't in novel.md"):
        make([tie('Ana Sanbi Royal', 'parent', 'Kit Sanbi Royal', 'Ana is the mother of Kit')])
    with pytest.raises(SystemExit, match='unknown source "diary"'):
        make([tie('Ana Sanbi Royal', 'parent', 'Kit Sanbi Royal', 'x', 'diary')])
    with pytest.raises(SystemExit, match='unknown "is"'):
        make([tie('Ana Sanbi Royal', 'uncle', 'Bob Sanbi Royal', 'Ana is Bob’s mother')])
    with pytest.raises(SystemExit, match="isn't a title on the page"):
        make([tie('Ana Sanbi', 'parent', 'Bob Sanbi Royal', 'Ana is Bob’s mother')])


def test_a_tie_is_public_when_every_line_it_cites_is(make):
    public = {(r['a'].split()[0], r['b'].split()[0]): r['public'] for r in make().rels}
    assert public['Ana', 'Bob'] and not public['Kit', 'Zoe']
    assert public['Ana', 'Cy'], 'a line of the public Website Description counts, though it stands in the notes'


def test_ties_from_both_sides_in_reading_order(make):
    f = make()
    assert [(k, o.split()[0]) for k, o, *_ in f.ties('Bob Sanbi Royal', True)] == [
        ('parent', 'Ana'), ('parent', 'Cy'), ('spouse', 'Eve'), ('twin', 'Dee'), ('child', 'Kit'), ('cousin', 'Lou')]
    assert [(k, o) for k, o, *_ in f.ties('Kit Sanbi Royal', False)][-1] == ('child', 'Zoe')
    assert all(o != 'Zoe' for _, o, *_ in f.ties('Kit Sanbi Royal', True))


def test_a_shared_guild_is_never_a_tie(make):
    f = make([])
    assert f.guild_mates('Ana Sanbi Royal') == ['Bob Sanbi Royal', 'Dee Sanbi Royal', 'Kit Sanbi Royal'] and f.ties('Ana Sanbi Royal', False) == []
    assert 'A guild is a registered household' in f.entry_html('Ana Sanbi Royal', anchor, link) and 'no ties stated' in f.entry_html('Ana Sanbi Royal', anchor, link)
    assert f.guild_mates('Gus Gandew') == [] and f.trees() == []


def test_the_page_keeps_a_spoiler_in_behind_the_scenes(make):
    f = make()
    page = f.entry_html('Kit Sanbi Royal', anchor, link)
    public, bts = page.split('<div class="layer bts kin-bts">')
    assert 'Zoe' not in public and 'Zoe' in bts and 'Parents: ' in public
    assert '(Royal Family)' in public and '<a href="#bob">Bob</a>' in public and '<a href="/src/novel.md">novel</a>' in public
    assert 'layer' not in f.entry_html('Bob Sanbi Royal', anchor, link), 'the same in both: written once'
    assert 'an official' in f.entry_html('Gus Gandew', anchor, link) and 'none in the name' in make(badges={}).entry_html('Gus Gandew', anchor, link)
    assert '<small>place</small>' not in f.entry_html('Lick', anchor, link)


def test_the_plain_text_copy(make):
    f = make()
    assert 'Zoe' not in f.entry_md('Kit Sanbi Royal', True) and 'child: Zoe' in f.entry_md('Kit Sanbi Royal', False)
    assert 'spouse: Eve (at night)' in f.entry_md('Bob Sanbi Royal', True)
    assert 'no ties stated in the public text' in f.entry_md('Lick', True)
    assert f.note_md() == 'One.\n\nTwo.' and f.for_ai() == ['A guild is no family.']


def flat(nodes):
    for n in nodes:
        yield n
        for p in n.get('partners', []):
            yield from flat([p])
            yield from flat((p.get('others') or {}).get('children', []))
        yield from flat(n.get('children', []))
        yield from flat(n.get('beside', []))


def test_the_tree_has_everybody_once(make):
    tree, = make().trees()
    names = [n['label'] for n in flat(tree) if not n.get('ref')]
    assert sorted(names) == ['Ana', 'Bob', 'Cy', 'Dee', 'Eve', 'Gus', 'Kit', 'Lou', 'Zoe']
    ana = tree[0]
    assert ana['label'] in ('Ana', 'Cy') and ana['partners'][0]['rel'] == 'together'
    bob = next(n for n in flat(tree) if n['label'] == 'Bob')
    assert bob['note'] == 'twin of Dee' and [k['label'] for k in bob['partners'][0]['children']] == ['Kit']
    assert 'Zoe' not in [n['label'] for n in flat(make().trees(public_only=True)[0])]


def test_children_with_somebody_else_are_not_lost(make):
    """Ana has two partners and one child, and the second partner has a child with somebody nobody names."""
    line = 'Ana is Bob’s mother'
    tree, = make([tie('Ana Sanbi Royal', 'parent', 'Bob Sanbi Royal', line), tie('Cy Forway Night', 'parent', 'Bob Sanbi Royal', line),
                  tie('Ana Sanbi Royal', 'partner', 'Eve Gandew Moon', line), tie('Cy Forway Night', 'parent', 'Dee Sanbi Royal', line)]).trees()
    cy = next(n for n in flat(tree) if n['label'] == 'Cy')
    assert cy['others']['label'] == "Cy's child with someone else:" and [k['label'] for k in cy['others']['children']] == ['Dee']


def test_the_tree_as_a_page(make):
    page = make().trees_html(anchor)
    assert page.count('class="family-tree__person"') >= 9 and '<a href="#ana">Ana</a>' in page and '<a href="#zoe">' not in page
    drawn = family_tree_html('T', [{'label': '<A>', 'note': 'n & m', 'partners': [{'label': 'B', 'rel': 'wife', 'children': [{'label': 'C', 'ref': True}]}]}])
    assert '&lt;A&gt;' in drawn and 'n &amp; m' in drawn and '(shown above)' in drawn


def test_what_programs_read(make):
    f = make()
    assert f.glossary_fields('Lick')['family'] == ['no ties stated in the public text.']
    assert 'child: Zoe' not in f.glossary_fields('Kit Sanbi Royal')['family']
    graph = {p['name']: p for p in f.jsonld('https://x.test/c/', anchor, TITLES[:5])}
    assert set(graph) == set(TITLES[:5])
    bob = graph['Bob Sanbi Royal']
    assert bob['parent'] == [{'@id': 'https://x.test/c/#ana'}, {'@id': 'https://x.test/c/#cy'}]
    assert bob['children'] == [{'@type': 'Person', 'name': 'Kit Sanbi Royal'}], 'somebody without a public entry has no link'
    assert bob['memberOf']['name'] == 'Royal Family guild' and bob['homeLocation']['name'] == 'Sanbi'
    data = f.data_json()
    assert [r['layer'] for r in data['relations']].count('behind-the-scenes') == 1
    assert data['relations'][0]['sources'] == [{'file': 'novel.md', 'line': 'Ana is Bob’s mother'}]
