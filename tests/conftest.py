"""What every test of tools/ shares. How to run them, and what goes where: tests/README.md."""
import json
import os
import runpy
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
