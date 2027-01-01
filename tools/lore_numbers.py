#!/usr/bin/env python3
"""Do the World Lore's words and Vraki Atlas's numbers say the same?

  python tools/lore_numbers.py                  say where they differ
  python tools/lore_numbers.py --atlas <clone>  the same, and Sanbi's sizes too
  python tools/lore_numbers.py --creatures      print the catches as the World Lore has them, a line each, as in creatures.json

The World Lore says some things in a sentence ("A fisherman is paid 10 to 25 Pearls for one") that Vraki Atlas also holds as
data, for the games (content/creatures.json, calendar.json and travel.json, copies that nobody edits here:
tools/atlas_data.py). This reads the sentences and compares. The World Lore wins, so nothing is changed by itself, and a
difference stops nothing: it is a warning on the pull request, and Deovandski says which of the two is right.

It covers the calendar, what each ball is worth, the travel rules that are one number, and the size, hours, seasons and pay
of everything a fisherman catches. Sanbi's sizes in meters (World Lore Q&A › World Map, M40) are only compared where a clone
of Vraki Atlas is at hand, which is once a day, because content/ has no copy of the files they are in. When a sentence is worded in a new way it says that it can't find it: change LINES.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'content')
LORE = os.path.join(ROOT, 'Legacy', 'Behind The Scenes', 'World Lore')
CALENDAR = 'World Map, Name, Vraki Calendar & UOM, etc.md'
SEASONS = ('spring', 'summer', 'fall', 'winter')
CITE = re.compile(r'\(See World Lore Q&A › ([^()]*)\)')


def by_id(items, key, name='id'):
    return next(i for i in items if i[name] == key)


def balls(t, a, b='pearl'):
    return by_id(t['balls'], a)['pearls'] / by_id(t['balls'], b)['pearls']


# a file of the World Lore, a sentence of it with its numbers in brackets, and the same numbers in travel.json
LINES = [
    ('Economy.md', r'1 Sapphire = ([\d,]+) Aquamarine', lambda t: [balls(t, 'sapphire', 'aquamarine')]),
    ('Economy.md', r'1 Sapphire = ([\d,]+) Amethyst', lambda t: [balls(t, 'sapphire', 'amethyst')]),
    ('Economy.md', r'1 Sapphire = ([\d,]+) Pearls', lambda t: [balls(t, 'sapphire')]),
    ('Economy.md', r'1 Aquamarine = ([\d,]+) Amethyst', lambda t: [balls(t, 'aquamarine', 'amethyst')]),
    ('Economy.md', r'1 Aquamarine = ([\d,]+) Pearls', lambda t: [balls(t, 'aquamarine')]),
    ('Economy.md', r'1 Amethyst = ([\d,]+) Pearls', lambda t: [balls(t, 'amethyst')]),
    ('Economy.md', r'per traveller: (\d+) Pearls a circle on the kingdom routes, (\d+) Pearls a circle on everything else', lambda t: [t['fares']['main'], t['fares']['other']]),
    ('Economy.md', r"costs ([\d.]+) times the Shared Wagon's fare per traveller, plus (\d+) Pearls a circle", lambda t: [by_id(t['ways'], 'private')['fare'], by_id(t['ways'], 'private')['escort']]),
    ('Economy.md', r"Half-Cruro guild's boat costs each traveller (\d+) Pearls a circle as a friend of the guild, or (\d+)", lambda t: [by_id(t['guild_rides'], 'half_cruro')['fares'][k] for k in ('friend', 'close_friend')]),
    ('Economy.md', r'A hired escort for the ride is (\d+) Pearls a circle', lambda t: [by_id(t['ways'], 'ride_escort')['escort']]),
    ('Economy.md', r'A night at a pearl-tier inn costs (\d+) Pearls', lambda t: [by_id(t['nights']['tiers'], 'pearl')['price']]),
    ('Economy.md', r"a better inn costs ([\d.]+) times the city's price", lambda t: [t['nights']['road_markup']]),
    ('Economy.md', r'Two Pearl Hostel in Deltacross is the exception: a bed there costs (\d+) Pearls', lambda t: [by_id(t['nights']['exceptions'], 'deltacross-two-pearl-hostel')['price']]),
    ('Economy.md', r'Food on the road comes to about (\d+) Pearls a day', lambda t: [t['food']['per_day']]),
    ('Economy.md', r'a traveller makes about (\d+) Km a day, for free and sleeping outside\. A place within (\d+) Km', lambda t: [t['off_road']['km_per_day'], t['off_road']['join_km']]),
    ('City.md', r'(\d+) Pearls? per person per passage', lambda t: [by_id(t['crossings'], 'deltacross_ferry')['person']]),
    ('City.md', r'(\d+) Pearls per wagon per passage', lambda t: [by_id(t['crossings'], 'deltacross_ferry')['wagon']]),
    ('City.md', r'Per Person: (\d+) Pearls \(if really fat', lambda t: [by_id(t['crossings'], 'waterfall_elevator')['person']]),
    ('Embassies & Guilds.md', r'From Sanbi to Forway, a letter takes (\d+) days, and its answer is there after (\d+)', lambda t: next([d, 2 * d] for a, b, _, d in t['winga_mail']['examples'] if {a, b} == {'sanbi', 'forway'})),
]


def house(d, about, where=None):
    return next(f['is'] for f in d['houses']['facts'] if (f.get('place'), f['about'], f.get('where')) == ('sanbi', about, where))


WORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5}
# the same, with the numbers in a clone of Vraki Atlas: measures in drafts/sides.json, models/houses.json, and Sanbi's roads
SIZES = [
    ('Kingdoms.md', r"The castle's house is (\d+) meters long, and each of its floors is (\d+) meters high", lambda d: [by_id(d['measures'], f'sanbi-castle-{k}')['metres'] for k in ('house', 'storey')]),
    ('Kingdoms.md', r'Each tower is (\d+) meters across', lambda d: [by_id(d['measures'], 'sanbi-castle-tower')['metres']]),
    ('Kingdoms.md', r'Houses near the castle usually have (\w+) floors, and it goes down to (\w+) or (\w+) the farther', lambda d: [house(d, 'storeys', 'near')[1], *house(d, 'storeys', 'far')]),
    ('Kingdoms.md', r'A house is (\d+) to (\d+) meters wide, and each of its floors is (\d+) meters high', lambda d: [*house(d, 'wide'), house(d, 'storey')[0]]),
    ('Kingdoms.md', r'street lamps in the middle of the roads stand (\d+) meters apart', lambda d: sorted({w['lamps'] for w in d['ways'] if 'lamps' in w})),
]


def text(name):
    with open(os.path.join(LORE, name), encoding='utf-8') as f:
        return f.read().replace('\\', '')   # the notes escape some marks: 1 Sapphire \= 10 Aquamarine


def number(s):
    if s in WORDS:
        return WORDS[s]
    n = float(s.replace(',', ''))
    return int(n) if n == int(n) else n


def span(low, high, unit=1):
    low = number(low) * unit
    return [low, number(high) * unit if high else low]


def creatures(said):
    """Everything with a price for whoever catches it, or a size as an adult, from the lines of Fauna.md, by name."""
    out, one = {}, None
    for line in said.splitlines():
        if head := re.match(r'# \*\*(.+?)\*\*\s*$', line):
            one = {'name': head[1]}
            continue
        plain = CITE.sub('', line).strip().lstrip('* ').strip()
        found = {}
        if m := re.match(r'An adult .+? is ([\d,]+) to ([\d,]+) (cm|m) long(?: \((shell|with its saw|and as tall)\))?', plain):
            found['cm'] = span(m[1], m[2], 100 if m[3] == 'm' else 1)
            if m[4]:
                found['measured'] = m[4]
        if m := re.search(r'\b(?:[Cc]aught|[Ss]een) (?:\w+ )??((?:by|at|day|night|most)\b[^.;(]*)', plain):
            hours, _, best = m[1].partition(', best')
            found['hours'] = [h for h in ('dawn', 'day', 'dusk', 'night') if re.search(rf'\b{h}\b', hours)]
            best = best or 'night' * ('mostly at night' in plain)
            if best:
                found['best'] = [h for h in ('dawn', 'day', 'dusk', 'night') if re.search(rf'\b{h}\b', best)]
        if 'It bites the same all year' in plain:
            found['seasons'] = {}
        if m := re.search(r'Seasons, by how often it bites next to a normal day: (.*)', plain):
            bites = {s: number(n) for s, n in re.findall(r'(spring|summer|fall|winter) ×([\d.]+\d)', m[1])}
            found['seasons'] = {s: bites[s] for s in SEASONS if bites.get(s, 1) != 1}
        if m := re.search(r'^A (?:fisherman|whale crew) is paid ([\d,]+)(?: to ([\d,]+))? Pearls? for (one dead|one|a handful)(?:, ([\d,]+) to ([\d,]+)(?: for a good fighter)? alive)?', plain):
            found['pearls'] = span(m[1], m[2])
            if m[3] == 'a handful':
                found['for'] = 'a handful'
            if m[4]:
                found['alive'] = span(m[4], m[5])
        if found and one:
            for cite in (c.rstrip('.') for c in CITE.findall(line)):
                if cite not in one.setdefault('source', 'World Lore › Fauna'):
                    one['source'] += f'; Q&A › {cite}'
            one.update(found)
            out[one['name']] = one
    order = ('name', 'cm', 'measured', 'hours', 'best', 'seasons', 'pearls', 'for', 'alive', 'source')
    return [{k: c[k] for k in order if k in c} for _, c in sorted(out.items()) if 'cm' in c]


def calendar(said):
    """The months with their season and days, and the days of the week, as the World Lore lists them."""
    bold = said.replace('**', '')
    months = [{'name': n, 'season': s, 'days': int(d)} for n, s, d in re.findall(r'^\* (\w+)\s*\n\s+\* Represents (\w+)\s*\n\s+\* (\d+) Days', bold, re.M)]
    week = [(int(n), d) for d, n in re.findall(r'^\* (\w+)\s*\n\s+\* (\d)(?:st|nd|rd|th) day of the week', bold, re.M)]
    return months, [d for _, d in sorted(week)]


def compare(lines, where, data):
    """The sentences in `lines` against `data`, which `where` names."""
    out, lore = [], {name: text(name) for name in {line[0] for line in lines}}
    for name, pattern, there in lines:
        found = {tuple(map(number, m.groups())) for m in re.finditer(pattern, lore[name])}
        if not found:
            out.append(f'{name}: no sentence says "{pattern}" any more, so nothing compares it with {where} (LINES and SIZES in tools/lore_numbers.py)')
        try:
            now = tuple(there(data))
        except (KeyError, IndexError, StopIteration, TypeError) as e:
            out.append(f'{where}: what {name} says in "{pattern}" is not there any more ({e!r})')
            continue
        out += [f'{name} says {", ".join(map(str, said))} and {where} {", ".join(f"{n:g}" for n in now)}: "{pattern}"' for said in found if said != now]
    return out


def sizes(atlas):
    """What Sanbi's sizes are in a clone of Vraki Atlas, and where the World Lore says something else."""
    def read(*path):
        with open(os.path.join(atlas, *path), encoding='utf-8') as f:
            return json.load(f)
    try:
        data = {'measures': read('drafts', 'sides.json')['measures'], 'houses': read('models', 'houses.json'), 'ways': read('drafts', 'layouts', 'sanbi.json')['ways']}
    except (OSError, ValueError, KeyError) as e:
        return [f"Sanbi's sizes can't be read from Vraki Atlas any more ({e!r}): change sizes() in tools/lore_numbers.py"]
    return compare(SIZES, 'Vraki Atlas', data)


def differences(data):
    """A sentence for each number that the World Lore's words and `data` ({file name: its content}) don't have the same."""
    out, lore = compare(LINES, 'travel.json', data['travel.json']), {name: text(name) for name in (CALENDAR, 'Fauna.md')}

    months, week = calendar(lore[CALENDAR])
    cal = data['calendar.json']
    if [{k: m[k] for k in ('name', 'season', 'days')} for m in cal['months']] != months:
        out.append(f'{CALENDAR} has the months {months}, and calendar.json others')
    if [d['name'].lower() for d in cal['week']] != [d.lower() for d in week]:   # the lore writes ForrDay and Forrday
        out.append(f'{CALENDAR} has the weekdays {week}, and calendar.json others')

    said = {c['name']: c for c in creatures(lore['Fauna.md'])}
    now = {c['name']: c for c in data['creatures.json']['creatures']}
    for name in sorted(said.keys() | now.keys()):
        if name not in said or name not in now:
            out.append(f'{name}: {"Fauna.md" if name in said else "creatures.json"} has its size or its pay, and {"creatures.json" if name in said else "Fauna.md"} not')
            continue
        for k in ('cm', 'measured', 'hours', 'best', 'seasons', 'pearls', 'for', 'alive'):
            if said[name].get(k) != now[name].get(k):
                out.append(f'{name}, "{k}": Fauna.md says {json.dumps(said[name].get(k))}, and creatures.json {json.dumps(now[name].get(k))}')
    return out


def warn(data, atlas=None):
    """Prints the differences, each as a warning when GitHub runs this. Sanbi's sizes need a clone of Vraki Atlas."""
    mark = '::warning::' if os.environ.get('GITHUB_ACTIONS') else 'The words and the numbers differ: '
    for line in differences(data) + (sizes(atlas) if atlas else []):
        print(mark + line)


def main():
    if '--creatures' in sys.argv:
        print(',\n'.join('  ' + json.dumps(c, ensure_ascii=False) for c in creatures(text('Fauna.md'))))
        return
    data = {}
    for name in ('calendar.json', 'creatures.json', 'travel.json'):
        with open(os.path.join(CONTENT, name), encoding='utf-8') as f:
            data[name] = json.load(f)
    more = sizes(sys.argv[sys.argv.index('--atlas') + 1]) if '--atlas' in sys.argv[:-1] else []
    print('\n'.join(differences(data) + more) or "The World Lore's words and the Atlas's numbers say the same.")


if __name__ == '__main__':
    main()
