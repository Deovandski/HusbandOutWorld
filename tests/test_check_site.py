"""The check of the built site (tools/check_site.py): pictures, links and styles."""
import pytest

from check_site import human, local_target


@pytest.fixture
def site(tmp_path):
    (tmp_path / 'lore').mkdir()
    (tmp_path / 'media').mkdir()
    (tmp_path / 'media' / 'a b.webp').write_bytes(b'x' * 2048)
    (tmp_path / 'lore' / 'index.html').write_text('<a href="../">home</a><a href="/base/?q=1#x">home</a>')

    def write(body):
        (tmp_path / 'index.html').write_text(body)
        return tmp_path
    return write


def test_a_site_where_everything_is_there(site, run):
    folder = site('<img src="/base/media/a%20b.webp" srcset="/base/media/a%20b.webp 2x"><a href="lore/">l</a><a href="https://y.test/gone">out</a><a href="#here">h</a><a href="mailto:x">m</a>')
    code, said = run('check_site.py', folder, '--base-path', '/base/', '--summary', folder / 'summary.md')
    assert code == 0 and '**0 missing**' in said and 'lead nowhere: 0.' in said and '| .webp | 1 |' in said
    assert (folder / 'summary.md').read_text().strip() == said.strip()


@pytest.mark.parametrize('body, says', [
    ('<img src="/media/gone.webp">', 'Missing picture: `/media/gone.webp` on index.html'),
    ('<video poster="p.jpg"></video>', 'Missing picture: `p.jpg`'),
    ('<a data-full="big.png" href="lore/">x</a>', 'Missing picture: `big.png`'),
    ('<source data-srcset="s.webp 1x, t.webp 2x">', 'Missing picture: `t.webp`'),
    ('<a href="/gone/">x</a>', 'Link that leads nowhere: `/gone/`'),
    ("<style>.a {'{'} color: red {'}'}</style>", 'A style with quoted braces'),
])
def test_what_is_broken_fails_and_is_named(site, run, body, says):
    code, said = run('check_site.py', site(body))
    assert code == 1 and says in said


def test_a_build_without_pictures_is_only_checked_for_links(site, run):
    assert run('check_site.py', site('<img src="/base/media/gone.webp"><a href="/base/media/gone.mp3">x</a>'), '--base-path', '/base', '--no-images')[0] == 0


def test_a_link_outside_the_base_path_is_dead(site, run):
    code, said = run('check_site.py', site('<a href="/elsewhere/">x</a>'), '--base-path', '/base')
    assert code == 1 and '/elsewhere/' in said


def test_sizes_and_addresses(tmp_path):
    assert human(1024 ** 2 * 3) == '3.0 MB' and human(1024 ** 3 * 2) == '2.00 GB'
    page = str(tmp_path / 'index.html')
    assert local_target(str(tmp_path), page, 'https://x.test/', '') is None and local_target(str(tmp_path), page, '/a/', '') == str(tmp_path / 'a' / 'index.html')
