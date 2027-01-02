"""The translations (tools/i18n.py): cutting a page into segments, putting a language in, the search, and the command line."""
import json
import os
import sys

import pytest

import i18n

PAGE = ('<!doctype html><html lang="en"><head><title>Home</title><meta name="description" content="A world."><meta property="og:url" content="https://x.test/a/">'
        '<link rel="canonical" href="https://x.test/a/"></head><body><header><a href="/lore/">Lore</a></header>'
        '<p>The <b>sea</b> of #HusbandOutWorld</p><img src="/media/a.webp" alt="A boat"><p translate="no">Vraki</p><p>1,039</p><code>x = one</code>'
        '<div class="layer bts"><p>A secret</p></div><a href="/media/a.webp">big</a></body></html>')
META = {'banner': 'Traduzido', 'html_lang': 'pt-BR', 'dir': 'ltr', 'name': 'Português'}


def store(**texts):
    return {i18n.seg_hash(en): t for en, t in texts.items()}


def test_quotes_and_spaces_do_not_make_a_new_segment():
    assert i18n.seg_hash('It’s  “so”\n') == i18n.seg_hash('It\'s "so"') != i18n.seg_hash('it\'s "so"')


def test_what_is_translated_on_a_page():
    rows = i18n.inventory(PAGE, '/a/', 'Lore')
    assert [(en, layer) for _, en, _, layer in rows] == [
        ('A world.', 'public'), ('Home', 'public'), ('Lore', 'public'), ('The <b>sea</b> of #HusbandOutWorld', 'public'), ('A boat', 'public'), ('A secret', 'bts'), ('big', 'public')]
    assert rows[3][2] == 4, 'words, without the tags'


def test_a_page_in_another_language():
    texts = {'Home': 'Início', 'A world.': 'Um mundo.', 'Lore': 'Lore PT', 'The <b>sea</b> of #HusbandOutWorld': 'O <b>mar</b> de #HusbandOutWorld', 'A boat': 'Um barco'}
    page, done = i18n.translate_page(PAGE, '/a/', 'pt', META, store(**texts), 'https://x.test')
    assert '<html lang="pt-BR" dir="ltr" data-lang="pt">' in page and '<p>O <b>mar</b> de #HusbandOutWorld</p>' in page and 'alt="Um barco"' in page
    assert 'href="/pt/lore/"' in page and 'href="/media/a.webp"' in page, 'links stay in the language, files have one copy'
    assert 'href="https://x.test/pt/a/"' in page and 'content="https://x.test/pt/a/"' in page
    assert '<p lang="en">A secret</p>' in page, 'what nobody translated says that it is English'
    assert '<div class="i18n-banner" role="note">Traduzido <a href="/a/"' in page
    assert done == pytest.approx(10 / 13)


def test_right_to_left():
    page, _ = i18n.translate_page(PAGE, '/a/', 'ar', {'dir': 'rtl'}, {}, '')
    assert 'dir="rtl"' in page and '<p lang="en" dir="ltr">A secret</p>' in page
    assert i18n.LRI + '#HusbandOutWorld' + i18n.PDI in page
    again = i18n.LH.fragment_fromstring(f'<div><script>"#HusbandOutWorld"</script><p>{i18n.LRI}#HusbandOutWorld{i18n.PDI}</p></div>')
    i18n.isolate_hashtags(again)
    assert again.find('p').text == i18n.LRI + '#HusbandOutWorld' + i18n.PDI and again.find('script').text == '"#HusbandOutWorld"'


@pytest.mark.parametrize('path, there', [
    ('/novel/vol-1/#top', '/ja/novel/vol-1/#top'), ('/', '/ja/'), ('/media/a.webp', '/media/a.webp'), ('/llms.txt', '/llms.txt'), ('/ja/lore/', '/ja/lore/'),
    ('https://x.test/', 'https://x.test/'), ('//x.test/', '//x.test/'), ('#here', '#here')])
def test_where_a_link_goes(path, there):
    assert i18n.lang_url(path, 'ja') == there


def test_only_a_language_that_is_ready_is_offered():
    html = '<html lang="en"><head></head></html>'
    page = i18n.head_extras(html, '/a/', {'ja': .95, 'pt': .5}, 'https://x.test')
    assert 'data-langs="ja"' in page and 'hreflang="ja" href="https://x.test/ja/a/"' in page and 'hreflang="en"' in page and 'pt' not in page
    assert 'noindex' in i18n.head_extras(html, '/a/', {'pt': .5}, '', 'pt') and 'noindex' not in i18n.head_extras(html, '/a/', {'ja': .9}, '', 'ja')


def test_a_broken_translation_shows_as_text():
    el = i18n.LH.fragment_fromstring('<p>a <b>b</b></p>')
    i18n.set_inner_html(el, 'c <i>d</i> e')
    assert i18n.inner_html(el) == 'c <i>d</i> e'


def test_phases():
    assert [i18n.phase('Lore', 'public'), i18n.phase('Light Novel', 'public'), i18n.phase('Glossary', 'public'), i18n.phase('Light Novel', 'bts')] == [1, 2, 3, 3]


# ------------------------------------------------------------------ the search

def search(x, xb=None, segments=()):
    inv = {'pages': {'/a/': {'section': 'Lore', 'segments': [[i18n.seg_hash(en), en, 1, layer] for en, layer in segments]}}}
    idx = [{'t': 'The sea', 's': 'World Lore · Land', 'u': '/a/#sea', 'x': x, **({'xb': xb} if xb else {})}]
    return idx, i18n.search_plan(idx, inv)


def test_the_search_is_put_together_from_the_pages_segments():
    first, second = 'The sea is deep and very cold.', 'Nobody has ever been at the bottom of it.'
    idx, plan = search(f'{first} Nobody has ever been', segments=[('The sea', 'public'), ('Land', 'public'), (f'<b>{first}</b>', 'public'), (second, 'public')])
    full = {i18n.seg_hash('The sea'): 'O mar', i18n.seg_hash('Land'): 'Terra', i18n.seg_hash(f'<b>{first}</b>'): 'O mar é fundo e frio.', i18n.seg_hash(second): 'Ninguém nunca esteve no fundo dele.'}
    row, = i18n.translate_search(idx, plan, full)
    assert row['t'] == 'O mar' and row['e'] == 'The sea' and row['s'] == 'World Lore · Terra'
    assert row['x'].startswith('O mar é fundo e frio. Ninguém') and row['x'].endswith('…')
    assert i18n.translate_search(idx, plan, {})[0] == idx[0], 'nothing translated: the English as it was'


def test_the_public_search_never_shows_behind_the_scenes():
    idx, plan = search('The king is dead already', 'The king is dead already and gone', [('The king is dead already and gone', 'bts')])
    assert plan[0]['x'] == [] and plan[0]['xb']


# ------------------------------------------------------------------ the files and the command line

@pytest.fixture
def shop(tmp_path, monkeypatch):
    """A store with one language, and the segment list of a build of six pages that share a header."""
    folder = tmp_path / 'i18n'
    (folder / 'pt').mkdir(parents=True)
    (folder / 'pt' / 'meta.json').write_text(json.dumps(META))
    pages = {f'/p{i}/': {'section': 'Lore', 'segments': [['menu', 'Menu', 1, 'public'], [f'own{i}', f'Own <b>text</b> {i}', 3, 'public']]} for i in range(6)}
    pages['/novel/'] = {'section': 'Light Novel', 'segments': [['tale', 'Once upon a time', 4, 'public']]}
    (tmp_path / 'segments.json').write_text(json.dumps({'pages': pages}))
    monkeypatch.setattr(i18n, 'STORE', str(folder))
    monkeypatch.setattr(i18n, 'INVENTORY', str(tmp_path / 'segments.json'))

    def call(*args):
        monkeypatch.setattr(sys, 'argv', ['i18n.py', *args])
        i18n.main()
    call.folder, call.tmp = folder / 'pt', tmp_path
    return call


def test_from_a_work_file_to_the_store_and_back(shop, capsys):
    shop('todo', '--lang', 'pt', '--phase', '1')
    said = capsys.readouterr()
    work = json.loads(said.out)
    assert [i['h'] for i in work['items']] == ['menu'] + [f'own{i}' for i in range(6)] and '7 segments' in said.err
    assert work['glossary'].endswith('glossary/pt.json')
    work['items'][0]['t'], work['items'][1]['t'], work['items'][2]['t'] = 'Menu PT', 'Texto <b>meu</b> 0', 'Texto sem tags'
    (shop.tmp / 'work.json').write_text(json.dumps(work))
    shop('apply', str(shop.tmp / 'work.json'))
    said = capsys.readouterr()
    assert 'saved 3 translations into 3 files, 1 to check' in said.out and 'own1' in said.err
    assert json.loads((shop.folder / '_shared.json').read_text('utf-8')) == {'menu': {'en': 'Menu', 't': 'Menu PT'}}
    assert (shop.folder / 'pages' / 'p0.json').exists()
    assert i18n.load_store('pt') == {'menu': 'Menu PT', 'own0': 'Texto <b>meu</b> 0', 'own1': 'Texto sem tags'}
    shop('todo', '--lang', 'pt', '--phase', '1')
    assert len(json.loads(capsys.readouterr().out)['items']) == 4, 'what has a translation is never asked for again'


def test_a_batch_of_one_page_or_of_so_many_words(shop, capsys):
    shop('todo', '--lang', 'pt', '--page', '/novel/')
    assert [i['h'] for i in json.loads(capsys.readouterr().out)['items']] == ['tale']
    shop('todo', '--lang', 'pt', '--max-words', '5')
    assert len(json.loads(capsys.readouterr().out)['items']) == 2


def test_status_and_the_numbers_of_the_debug_page(shop, capsys):
    (shop.folder / '_shared.json').write_text(json.dumps({'menu': {'t': 'Menu PT'}, 'tale': {'t': 'Era uma vez'}}))
    shop('status')
    said = capsys.readouterr().out
    assert 'English: 8 segments, 23 words' in said and 'pt: 6 segments waiting · phase 1 5% · phase 2 100%' in said
    stats = i18n.language_stats()
    assert stats['english'] == {'pages': 7, 'segments': 8, 'words': 23}
    assert stats['languages'] == [{'code': 'pt', 'name': 'Português', 'dir': 'ltr', 'percent': 21.7, 'words': 5, 'segments': 2, 'pagesIndexed': 1}]
    assert i18n.language_stats({'languages': [{'code': 'pt'}, {'code': 'xx'}]})['languages'] == stats['languages'], 'a language without a folder is left out'


def test_prune_drops_what_the_site_no_longer_says(shop, capsys):
    (shop.folder / '_shared.json').write_text(json.dumps({'menu': {'t': 'a'}, 'gone': {'t': 'b'}}))
    (shop.folder / 'pages').mkdir()
    (shop.folder / 'pages' / 'old.json').write_text(json.dumps({'gone2': {'t': 'c'}}))
    shop('prune')
    assert 'pt: dropped 2 translations' in capsys.readouterr().out
    assert list(json.loads((shop.folder / '_shared.json').read_text())) == ['menu'] and not (shop.folder / 'pages' / 'old.json').exists()


def test_without_a_build_it_says_so(shop):
    os.remove(i18n.INVENTORY)
    with pytest.raises(SystemExit, match='run a build first'):
        shop('status')


def test_page_shards():
    assert i18n.page_shard('/') == os.path.join('pages', 'home.json') and i18n.page_shard('/404.html') == os.path.join('pages', '404.json')
    assert i18n.load_meta('xx') == {}
