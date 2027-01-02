"""The white paper's chapters: what they have to start with, and what comes along with them."""
import os

import pytest

import white_papers as W

CHAPTER = '# 01. The map\n\n*Status: done.*\n\nWhat it is about.\n\n## More\n\n![A map](img/map.png) and ![Sanbi](../../views/pixel/sanbi.png)\n'


@pytest.fixture
def paper(tmp_path, monkeypatch):
    folder = tmp_path / 'atlas/docs/white-paper'
    (folder / 'img').mkdir(parents=True)
    for name, text in {'01-map.md': CHAPTER, 'open-questions.md': '# Open questions\n\n*Status: open*\n\nWhat is open.\n', 'README.md': '# Read me', 'img/map.png': 'x', 'img/unused.png': 'x'}.items():
        (folder / name).write_text(text)
    here = tmp_path / 'here'
    here.mkdir()
    (here / '09-gone.md').write_text('old')
    monkeypatch.setattr(W, 'HERE', str(here))
    monkeypatch.setattr(W, 'VIEWS', str(tmp_path / 'views'))
    return folder


def test_the_paper_is_copied_with_only_what_it_shows(paper, tmp_path):
    atlas, here = str(tmp_path / 'atlas'), tmp_path / 'here'
    assert W.copy(atlas) == ['01-map.md', '09-gone.md', 'img/map.png', 'open-questions.md'] and W.copy(atlas) == []
    assert W.check() == 2 and W.missing() == ['01-map.md: ../../views/pixel/sanbi.png'] and not (here / '09-gone.md').exists()
    (here / 'stray.txt').write_text('x')
    with pytest.raises(ValueError, match='files the paper does not use: stray.txt'):
        W.check()


def test_how_a_chapter_starts():
    number, title, status, about, rest = W.parse('01-map.md', CHAPTER)
    assert (number, title, status, about) == ('01', 'The map', 'done', 'What it is about.') and rest.startswith('\n## More')
    for name, text, says in (('01-map.md', 'The map', 'does not start with'), ('02-map.md', CHAPTER, 'not the one in its name'), ('open-questions.md', CHAPTER, 'not the one in its name')):
        with pytest.raises(ValueError, match=says):
            W.parse(name, text)
    assert W.slug('01-map.md') == 'map' and W.slug('open-questions.md') == 'open-questions'


@pytest.mark.parametrize('line, says', [('![](img/map.png)', 'says nothing about what it shows'), ('![A cat](https://example.com/cat.png)', 'neither in img/'), ('![A](img/gone.png)', 'gone.png')])
def test_a_picture_that_cannot_come_along(paper, line, says):
    (paper / '01-map.md').write_text(CHAPTER + line)
    with pytest.raises(ValueError, match=says):
        W.gather(str(paper))


def test_a_folder_without_chapters(tmp_path):
    with pytest.raises(ValueError, match='no chapters'):
        W.gather(str(tmp_path))


def test_links_lead_to_this_website_or_to_the_atlas(paper, tmp_path):
    W.copy(str(tmp_path / 'atlas'))

    class Builder:
        class media:
            file = staticmethod(lambda path: {'url': '/media/' + os.path.basename(path)})
    link = lambda text, plain=False: W._links(text, Builder, plain)
    assert link('[a](02-far.md#top) [b](#here) [c](README.md) [d](https://x.org)') == \
        '[a](/white-papers/vraki-atlas/far/#p--top) [b](#p--here) [c](/white-papers/#vraki-atlas) [d](https://x.org)'
    assert link('[a](../../world/README.md)') == f'[a]({W.SOURCE}world/README.md)'
    assert link('![A](img/map.png)') == '![A](img/map.png)' and link('![A](img/map.png)', True) == '![A](/media/map.png)'
    assert link('![Sanbi](../../views/pixel/sanbi.png)') == '', 'its picture has not come yet'


def test_the_command(run, tmp_path):
    code, said = run('white_papers.py', '--check')
    assert not code and ' pages, whole' in said
    assert run('white_papers.py')[0] == 2 and 'No such file' in str(run('white_papers.py', '--atlas', str(tmp_path))[0])
