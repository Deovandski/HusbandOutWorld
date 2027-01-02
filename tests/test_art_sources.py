"""The art programs' files: the list, a backup that is checked, and nothing removed before it is. On a repository made for it."""
import json
import subprocess

import pytest

import art_sources


@pytest.fixture
def repo(tmp_path, monkeypatch):
    root = tmp_path / 'repo'
    (root / 'art').mkdir(parents=True)
    (root / 'content').mkdir()
    (root / 'art/map.xcf').write_bytes(b'layers')
    (root / 'art/map.png').write_bytes(b'picture')
    git = lambda *a: subprocess.run(['git', '-C', str(root), '-c', 'user.name=a', '-c', 'user.email=a@example.com', *a], check=True, capture_output=True)
    git('init', '-q')
    git('add', '-A')
    git('commit', '-qm', 'art')
    monkeypatch.setattr(art_sources, 'ROOT', str(root))
    monkeypatch.setattr(art_sources, 'MANIFEST', str(root / 'content/art-sources.json'))
    return root


def test_the_list_the_backup_and_only_then_the_removal(repo, tmp_path, capsys):
    backup = str(tmp_path / 'server')
    assert art_sources.main(['check-repo']) == 1 and '::error file=art/map.xcf' in capsys.readouterr().out
    assert art_sources.main(['manifest']) == 0
    listed = json.loads((repo / 'content/art-sources.json').read_text())
    assert [(f['path'], f['size']) for f in listed['files']] == [('art/map.xcf', 6)] and listed['count'] == 1
    assert art_sources.main(['check-repo']) == 0 and '1 art source file(s) listed' in capsys.readouterr().out
    assert art_sources.main(['remove', backup]) == 1 and (repo / 'art/map.xcf').exists(), 'no backup, so nothing goes'
    assert art_sources.main(['backup', backup]) == 0 and '(0 already there, 1 copied)' in capsys.readouterr().out
    assert art_sources.main(['backup', backup]) == 0 and '(1 already there, 0 copied)' in capsys.readouterr().out
    (tmp_path / 'server/art/map.xcf').write_bytes(b'wrong!')
    assert art_sources.main(['check', backup]) == 1 and art_sources.main(['remove', backup]) == 1 and (repo / 'art/map.xcf').exists()
    art_sources.main(['backup', backup])
    assert art_sources.main(['remove', backup]) == 0 and not (repo / 'art/map.xcf').exists() and (repo / 'art/map.png').exists()
    capsys.readouterr()
    assert art_sources.main(['remove', backup]) == 0 and 'none of the listed files' in capsys.readouterr().out
    assert art_sources.main(['check-repo']) == 0


def test_a_changed_or_missing_file_stops_it(repo, tmp_path, capsys):
    art_sources.main(['manifest'])
    (repo / 'art/map.xcf').write_bytes(b'edited')
    assert art_sources.main(['backup', str(tmp_path / 'b')]) == 1 and "doesn't match the list" in capsys.readouterr().err
    with pytest.raises(SystemExit, match="isn't the committed version"):
        art_sources.main(['manifest'])
    (repo / 'art/map.xcf').unlink()
    with pytest.raises(SystemExit, match='not in this checkout'):
        art_sources.main(['manifest'])


def test_a_new_one_has_to_be_listed_first(repo, tmp_path, capsys):
    art_sources.main(['manifest'])
    (repo / 'art/new.PSD').write_bytes(b'x')
    subprocess.run(['git', '-C', str(repo), 'add', '-A'], check=True)
    assert art_sources.main(['backup', str(tmp_path / 'b')]) == 1 and 'art/new.PSD' in capsys.readouterr().err


def test_without_a_command_it_says_how(capsys):
    assert art_sources.main([]) == 2 and 'art_sources.py' in capsys.readouterr().err
