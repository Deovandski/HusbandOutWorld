"""What every test of tools/ shares. How to run them, and what goes where: tests/README.md."""
import json
import os
import runpy
import shutil
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'content')
sys.path.insert(0, os.path.join(ROOT, 'tools'))

MONTHS = [{'name': 'Asa', 'days': 91}, {'name': 'Paulin', 'days': 91}, {'name': 'Moacir', 'days': 92}, {'name': 'Adrian', 'days': 91}]
WEEKDAYS = ['Monnday', 'Sunnday', 'Forrday']


@pytest.fixture
def months():
    """A year of four made-up month lengths, 365 days in all. The real ones are in the author's workbook."""
    return [dict(m) for m in MONTHS]


@pytest.fixture
def weekdays():
    return list(WEEKDAYS)


@pytest.fixture
def content():
    """content('world-map.json'): a file of content/, read afresh, so a test may change what it gets."""
    def read(name):
        with open(os.path.join(CONTENT, *name.split('/')), encoding='utf-8') as f:
            return json.load(f)
    return read


@pytest.fixture
def run(monkeypatch, capsys):
    """run('zones.py', '--write', folder) runs a tool as from the command line: (what it returned or stopped with, what it printed)."""
    def tool(name, *args):
        path = os.path.join(ROOT, 'tools', name)
        monkeypatch.setattr(sys, 'argv', [path, *map(str, args)])
        code = 0
        try:
            runpy.run_path(path, run_name='__main__')
        except SystemExit as stop:
            code = stop.code or 0
        said = capsys.readouterr()
        return code, said.out + said.err
    return tool


@pytest.fixture(scope='session')
def site(request):
    """The whole website, built once for the tests that look at real pages: (its folder, tools/build.py).
    Without pictures, and in English and Arabic only, or it would take twice as long. While writing a test,
    `--site _site` looks at a website that is built already."""
    import build
    import i18n
    if request.config.getoption('--site'):
        return os.path.abspath(request.config.getoption('--site')), build
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.site', 'out')   # tests/fake-page.mjs reads it there
    shutil.rmtree(out, ignore_errors=True)
    with pytest.MonkeyPatch.context() as patch:
        whole = i18n.languages
        patch.setattr(i18n, 'languages', lambda cfg: [l for l in whole(cfg) if l['code'] == 'ar'])
        patch.setattr(sys, 'argv', ['build.py', '--out', out, '--cache', out + '-cache', '--no-images'])
        build.main()
    return out, build


def pytest_addoption(parser):
    parser.addoption('--site', help='a website that is built already, for the tests that look at real pages')
