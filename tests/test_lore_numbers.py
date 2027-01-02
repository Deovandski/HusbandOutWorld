"""The World Lore's sentences next to the Atlas's numbers."""
import json

import lore_numbers as L


def test_the_numbers_a_sentence_writes():
    assert L.number('1,000') == 1000 and L.number('1.5') == 1.5 and L.number('three') == 3 and isinstance(L.number('10'), int)
    assert L.span('1', '2.5', 100) == [100, 250] and L.span('70', None) == [70, 70]


SAID = """# **Sanbi**
* An adult Sanbi is 40 to 60 cm long. (See World Lore Q&A › Fish, F1.)
* Caught by day and at dusk, best at dusk.
* Seasons, by how often it bites next to a normal day: spring ×1.5, summer ×1, winter ×0.5
* A fisherman is paid 5 to 8 Pearls for one. (See World Lore Q&A › Travel, T2.)
# **Whale**
* An adult Whale is 10 to 20 m long (with its saw).
* Seen mostly at night. It bites the same all year.
* A whale crew is paid 1,000 Pearls for one dead, 2,000 to 3,000 alive.
# **Stone**
* A fisherman is paid 1 Pearl for one.
"""


def test_a_catch_is_read_from_its_lines():
    sanbi, whale = L.creatures(SAID)
    assert sanbi == {'name': 'Sanbi', 'cm': [40, 60], 'hours': ['day', 'dusk'], 'best': ['dusk'], 'seasons': {'spring': 1.5, 'winter': .5},
                     'pearls': [5, 8], 'source': 'World Lore › Fauna; Q&A › Fish, F1; Q&A › Travel, T2'}
    assert whale['cm'] == [1000, 2000] and whale['measured'] == 'with its saw' and whale['seasons'] == {} and whale['hours'] == whale['best'] == ['night']


def test_the_calendar_is_read_from_its_list():
    months, week = L.calendar('* **Asa**\n  * Represents spring\n  * 91 Days\n* **Sunday**\n  * 2nd day of the week\n* **Saday**\n  * 1st day of the week\n')
    assert months == [{'name': 'Asa', 'season': 'spring', 'days': 91}] and week == ['Saday', 'Sunday']


def test_a_sentence_that_says_another_number(tmp_path, monkeypatch):
    monkeypatch.setattr(L, 'LORE', str(tmp_path))
    (tmp_path / 'A.md').write_text('1 Sapphire \\= 10 Pearls. It costs 3 Pearls.')
    lines = [('A.md', r'1 Sapphire = (\d+) Pearls', lambda d: [d['s']]), ('A.md', r'costs (\d+) Pearls', lambda d: [d['gone']]), ('A.md', r'never (\d+)', lambda d: [1])]
    same, gone, unsaid = L.compare(lines[:1], 'x.json', {'s': 10}), L.compare(lines[1:2], 'x.json', {}), L.compare(lines[2:], 'x.json', {})
    assert same == [] and 'is not there any more' in gone[0] and 'no sentence says' in unsaid[0]
    assert L.compare(lines[:1], 'x.json', {'s': 12.5})[0].startswith('A.md says 10 and x.json 12.5')


def test_the_real_lore_and_a_number_that_moved(content, run, capsys, monkeypatch):
    data = {n: content(n) for n in ('calendar.json', 'creatures.json', 'travel.json')}
    before = L.differences(data)
    data['travel.json']['food']['per_day'] += 1
    data['calendar.json']['months'][0]['days'] += 1
    data['calendar.json']['week'].pop()
    first = data['creatures.json']['creatures'].pop(0)
    data['creatures.json']['creatures'][0]['cm'] = [1, 2]
    new = [d for d in L.differences(data) if d not in before]
    assert len(new) == 5 and any(d.startswith(f'{first["name"]}: Fauna.md has its size') for d in new)
    monkeypatch.setenv('GITHUB_ACTIONS', 'true')
    L.warn(data)
    assert capsys.readouterr().out.count('::warning::') == len(before) + 5
    code, said = run('lore_numbers.py', '--creatures')
    assert json.loads(f'[{said}]')[0]['name'] == first['name']
    assert run('lore_numbers.py')[1].strip()


def test_sanbis_sizes_come_from_a_clone(tmp_path):
    assert 'can\'t be read from Vraki Atlas' in L.sizes(str(tmp_path))[0]
    facts = [{'place': 'sanbi', 'about': 'storeys', 'where': 'near', 'is': [5, 5]}]
    for path, data in {'drafts/sides.json': {'measures': [{'id': 'sanbi-castle-tower', 'metres': 11}]}, 'models/houses.json': {'facts': facts}, 'drafts/layouts/sanbi.json': {'ways': []}}.items():
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text(json.dumps(data))
    said = L.sizes(str(tmp_path))
    assert 'Kingdoms.md says 10 and Vraki Atlas 11: "Each tower is (\\d+) meters across"' in said
