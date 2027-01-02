"""A novel picture's description starts with its place in the book (tools/picture_labels.py)."""
import pytest

import picture_labels


@pytest.fixture
def book(tmp_path, monkeypatch):
    novels = tmp_path / 'Novel'
    (novels / 'Arc #1').mkdir(parents=True)
    monkeypatch.setattr(picture_labels, 'ROOT', str(tmp_path))
    monkeypatch.setattr(picture_labels, 'NOVELS', str(novels))
    return novels / 'Arc #1'


def test_the_real_books_are_read():
    found = picture_labels.expected()
    assert found and all(label.startswith('Vol ') and ' subchapter ' in label for label in found.values())


def test_a_wrong_chapter_is_named(monkeypatch):
    monkeypatch.setattr(picture_labels, 'expected', lambda: {'a.png': 'Vol 1 Chapter I subchapter 2', 'b.png': 'Vol 2 Chapter I subchapter 1', 'c.png': 'Vol 2 Chapter X subchapter 9'})
    good = {'a.png': {'alt': 'Chapter I subchapter 2: a boat'}, 'b.png': {'alt': 'vol 2 chapter I subchapter 1: a cat'}}
    assert picture_labels.problems(good) == [], 'volume 1 may leave the volume out, and one without a description is left alone'
    picture_labels.check(good)
    good['b.png']['alt'] = 'Chapter I subchapter 1: a cat'
    with pytest.raises(SystemExit, match='b.png says "Chapter I subchapter 1" and should say "Vol 2 Chapter I subchapter 1"'):
        picture_labels.check(good)


def test_the_label_follows_the_headings_above_it(book):
    (book / 'Vol 2 x.md').write_text('# **Chapter II: Sea**\n# 3 ![a](Vol2/a.png)\n**Epilogue**\n# 1 ![b](Vol2/b.png)\n', encoding='utf-8')
    assert picture_labels.expected() == {'Novel/Arc #1/Vol2/a.png': 'Vol 2 Chapter II subchapter 3', 'Novel/Arc #1/Vol2/b.png': 'Vol 2 epilogue subchapter 1'}


def test_a_picture_before_any_chapter_stops_the_build(book):
    (book / 'Vol 1 x.md').write_text('# 1 ![a](Vol1/a.png)\n', encoding='utf-8')
    with pytest.raises(SystemExit, match='no chapter heading before'):
        picture_labels.expected()
