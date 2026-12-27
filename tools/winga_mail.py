"""How long Winga mail takes, for every project that sends a letter (World Lore Q&A › Travel, T13).

One source each: the rule is "winga_mail" in content/travel.json, whose lines are written in the World Lore (Embassies &
Guilds.md › Cross-Kingdom Courier Services); the places are content/world-map.json; and what a Winga can fly along is
content/paths.json, the list it shares with travellers (tools/paths.py). The build joins them into /data/winga-mail.json:
the rule, the towns with an embassy, the days between every two of them, the nearest embassy of every other place, the
circles a Winga flies over and its rest stops, so a game only looks them up.

    python tools/winga_mail.py                     # the days between every two towns with an embassy
    python tools/winga_mail.py sanbi forway        # one letter
    python tools/winga_mail.py cruro               # where a place gets its mail
    python tools/winga_mail.py sanbi forway 379386 --atlas ../vraki-atlas   # one that leaves on that day, with its storms

The rule, for a port (Vraki Atlas has one, src/atlas/winga.ts; "examples" and "nearest_examples" in the rule check it):
1. Winga mail flies only between towns with an embassy (Q20), and to the one in "outposts" (T16): a town with no embassy
   whose letters fly to a place in it. No other place's letters wait there.
2. A Winga flies along every stretch of content/paths.json with "winga" in its "who". Which ones those are:
   it follows the roads and the lanes along the coast (T15). It never flies over a circle in "open_ocean", which are
   the ones farther than "shore_km" from land, nor over one in "avoids", and it takes no road that ends in a place in
   "goes_round". The desert roads are the ones the Sunpathing Towers stand on, so they are open.
   Where there is no road it flies straight: "flights" are its own ways, from a place, a rest stop or a circle to another (T16, T18
   and T19). One
   counts as if it had a road circle every "flight_px" of the map: cut it into that many even pieces (rounded, at least
   one), and each point between two pieces is one.
   The way is the one with the fewest circles, and the shorter one on the map when two have as many. Where two roads share
   a circle, the letter changes roads there (T2). A town isn't a circle, so going through one adds nothing.
3. The days are the circles over "circles_per_day", rounded up, and never under "min_days".
4. In the same town no Winga flies: "same_town_days", and "same_town_answer_days" for an answer.
5. An answer flies back: twice the days one way.
6. A letter for any other place waits at its nearest embassy: the one with the fewest road circles on the way, and the
   nearer one on the map when two have as many. Somebody has to pick it up there, or hand one in. A place on no road sits
   on its nearest road circle, which counts as one of the way. Somebody travels this part, so every road and lane counts,
   the open ocean too.
7. Each storm on the way costs a letter a day (Q22). It flies over "circles_per_day" circles a day, in the order of its
   way. When the weather at noon is one of "held_by" over one of them, on the day it would fly them, it waits for
   "storm_days", and then flies them whatever the weather. So it never takes more than twice its days. An answer leaves
   the day the letter lands, and meets the storms of its own days. The weather comes from the date (Vraki Atlas,
   weather/), so the published days are without storms, and "zones" gives what the weather is asked for: the zone of
   every circle on a way, whose climate is in the Atlas's weather/weather.json. "storm_examples" in the rule check a port.
"own_lines" are ways of their own, only for the letters they say (T19): the circles and the days are counted as above, but no
place at their end without an embassy gets any other letter.
A landmark is in its city ("in"). The lands past the map's edge have no embassy to go by.
"""
import heapq
import json
import math
import os

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'content')


class Post:
    def __init__(self, rule, data, stretches):
        """stretches: "paths" of content/paths.json (tools/paths.py), the one list of what travellers and Wingas go along."""
        self.rule, self.places = rule, {p['id']: p for p in data['places']}
        self.near = {}    # a town or a circle -> the ones next to it, for whoever travels
        self.flown = {}   # the same, where Wingas fly
        self.at = {x['id']: (x['x'], x['y']) for x in data['places'] + data['unnamed'] + data['circles']}
        self.at.update((s['id'], (s['x'], s['y'])) for s in rule['rest_stops'] if 'x' in s)   # the ones that aren't on the map
        lanes = {f'{l["from"]}~{l["to"]}' for l in data['lanes'] if l.get('to')}   # past the map's edge
        for s in stretches:
            if s['on'] != 'air' and not set(s['roads']) <= lanes:
                self._join(self.near, s['a'], s['b'])
            if 'winga' in s['who']:
                way = [s['a'], *map(tuple, s.get('points', ())), s['b']]   # a spot in the air is known by where it is
                self.at.update((spot, spot) for spot in way[1:-1])
                for a, b in zip(way, way[1:]):
                    self._join(self.flown, a, b)
        self.outposts = rule['outposts']   # a town with no embassy -> the place in it Wingas fly to
        for town, post in self.outposts.items():
            self._join(self.flown, post, town)
        circles = [c for c in data['circles'] if c['id'] in self.near]
        for p in data['places']:
            if p['id'] in self.near or p.get('off_map') or p.get('in') or p['kind'] not in ('city', 'village'):
                continue
            self._join(self.near, p['id'], min(circles, key=lambda c: (math.hypot(c['x'] - p['x'], c['y'] - p['y']), c['id']))['id'])
        # the towns with an embassy: the ones the map has one in, and Forway, whose palace is its embassy
        self.embassies = sorted({p['in'] for p in data['places'] if p['id'].endswith('-embassy') and p.get('in')} | {'forway'})
        self.posts = sorted([*self.embassies, *self.outposts])   # every town a letter can fly to
        self._ways = {}

    @staticmethod
    def _join(near, a, b):
        near.setdefault(a, set()).add(b)
        near.setdefault(b, set()).add(a)

    def town(self, place):
        """The town a place is in: itself, or a landmark's city."""
        return self.places[place].get('in') or place

    def ways(self, start, near):
        """The best way from a town to every other: {town or circle: (circles, how far on the map, the one before it)}."""
        key = (start, near is self.flown)
        if key not in self._ways:
            best, queue = {start: (0, 0, None)}, [(0, 0, str(start), start)]
            while queue:
                n, far, _, at = heapq.heappop(queue)
                if (n, far) > best[at][:2]:
                    continue
                for to in near.get(at, ()):
                    step = (n + (not isinstance(to, str)), far + math.dist(self.at[at], self.at[to]))
                    if to not in best or step < best[to][:2]:
                        best[to] = (*step, at)
                        heapq.heappush(queue, (*step, str(to), to))
            self._ways[key] = best
        return self._ways[key]

    def circles(self, a, b):
        """Road circles a Winga flies over between two towns, or None."""
        return self.ways(self.town(a), self.flown).get(self.town(b), (None,))[0]

    def way(self, a, b):
        """The circles themselves, in order: a road circle by its number, and one of a straight flight by its [x, y]."""
        best, at, out = self.ways(self.town(a), self.flown), self.town(b), []
        while at is not None:
            if not isinstance(at, str):
                out.insert(0, at)
            at = best[at][2]
        return out

    def nearest(self, place):
        """The town whose embassy keeps a place's letters: itself when it has one. None past the map's edge."""
        a = self.town(place)
        if a in self.posts:
            return a
        trip = self.ways(a, self.near)
        return min((e for e in self.embassies if e in trip), key=lambda e: (trip[e][0], math.dist(self.at[a], self.at[e]), e), default=None)

    def days(self, a, b):
        """Days one way, or None where a place has no embassy."""
        a, b = self.town(a), self.town(b)
        if a not in self.posts or b not in self.posts:
            return None
        if a == b:
            return self.rule['same_town_days']
        return max(self.rule['min_days'], math.ceil(self.circles(a, b) / self.rule['circles_per_day']))

    def held(self, a, b, day, bad):
        """The days that storms take from a letter that leaves on a day: for each, how many days it has flown by then.
        bad(day, circle) says whether the weather at noon keeps a Winga from flying there; a circle is as in way()."""
        way, pace, lost = self.way(a, b), self.rule['circles_per_day'], []
        for flown in range(math.ceil(len(way) / pace)):
            if any(bad(day + flown + len(lost), at) for at in way[flown * pace:(flown + 1) * pace]):
                lost += [flown] * self.rule['storm_days']
        return lost

    def answer(self, a, b):
        """Days until an answer is back, or None."""
        n = self.days(a, b)
        return n if n is None else 2 * n or self.rule['same_town_answer_days']


def own_lines(post):
    """The ways that only some letters take, with how long they are."""
    out = []
    for line in post.rule['own_lines']:
        a, b = line['from'], line['to']
        circles = post.circles(a, b)
        if circles is None:
            raise SystemExit(f'content/travel.json: no Winga can fly the line from {a} to {b}')
        out.append({**line, 'circles': circles, 'days': max(post.rule['min_days'], math.ceil(circles / post.rule['circles_per_day'])), 'way': post.way(a, b)})
    return out


def way_zones(post, zone_list):
    """{a circle on some way: its zone}: a road circle by its number, a spot of a straight flight by "x,y"."""
    import zones
    ways = [post.way(a, b) for i, a in enumerate(post.posts) for b in post.posts[i + 1:]]
    ways += [post.way(line['from'], line['to']) for line in post.rule['own_lines']]
    flown = {at for way in ways for at in way}
    out = {}
    for at in sorted(flown, key=lambda at: (isinstance(at, tuple), at)):
        x, y = at if isinstance(at, tuple) else post.at[at]
        out[f'{x},{y}' if isinstance(at, tuple) else str(at)] = next((z['id'] for z in zone_list if zones.inside(x, y, z['shapes'])), None)
    return out


def storms(post, zone_list, atlas):
    """bad() for Post.held(), from the weather of a clone of Vraki Atlas."""
    import importlib.util
    folder = os.path.join(atlas, 'weather')
    spec = importlib.util.spec_from_file_location('vraki_weather', os.path.join(folder, 'weather.py'))
    weather = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(weather)
    data = json.load(open(os.path.join(folder, 'weather.json'), encoding='utf-8'))
    w = weather.Weather(data)
    climates = {zone: name for name, ids in data['zones'].items() for zone in ids}
    where = way_zones(post, zone_list)

    def bad(day, at):
        x, y = at if isinstance(at, tuple) else post.at[at]
        zone = where[f'{x},{y}' if isinstance(at, tuple) else str(at)]
        return w.at(day, 8, x, y, w.climate(climates.get(zone, 'coast')))['kind'] in post.rule['held_by']   # 8 is noon
    return bad


def check_storms(post, bad):
    for a, b, day, days in post.rule['storm_examples']:
        here = post.days(a, b) + len(post.held(a, b, day, bad))
        if here != days:
            raise SystemExit(f'winga_mail says a letter from {a} to {b} that leaves on day {day} takes {days} days, and here it takes {here}')


def open_ocean(rule, data, zone_list):
    """The circles farther than "shore_km" from land, worked out from the coast in content/zones.json."""
    import zones
    land = [ring for z in zone_list if z['kind'] not in zones.WATER_KINDS for ring in z['shapes']]
    limit = rule['shore_km'] / data['scale']['km_per_px']

    def off(c, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0, min(1, ((c['x'] - a[0]) * dx + (c['y'] - a[1]) * dy) / ((dx * dx + dy * dy) or 1)))
        return math.hypot(c['x'] - a[0] - t * dx, c['y'] - a[1] - t * dy)
    return sorted(c['id'] for c in data['circles'] if c['look'] == 'deep blue' and not any(zones.inside(c['x'], c['y'], [r]) for r in land)
                  and min(off(c, a, b) for r in land for a, b in zones.edges(r)) > limit)


def check_ocean(rule, data, zone_list):
    want = open_ocean(rule, data, zone_list)
    if rule['open_ocean'] != want:
        raise SystemExit(f'content/travel.json: "open_ocean" of winga_mail should be {want}: the circles farther than {rule["shore_km"]} km from land.')


def check(post):
    for a, b, circles, days in post.rule['examples'] + post.rule['way_examples']:
        if a not in post.places or b not in post.places:
            raise SystemExit(f'content/travel.json: winga_mail has an example from {a} to {b}, and content/world-map.json does not have both')
        if (post.circles(a, b), post.days(a, b)) != (circles, days):
            raise SystemExit(f'content/travel.json: winga_mail says {a} to {b} is {circles} circles and {days} days, but the roads of '
                             f'content/world-map.json make it {post.circles(a, b)} and {post.days(a, b)}. Did a road change?')
    for place, embassy in post.rule['nearest_examples']:
        if place not in post.places or post.nearest(place) != embassy:
            raise SystemExit(f'content/travel.json: winga_mail says the mail of {place} is at {embassy}, but the roads of '
                             f'content/world-map.json make it {place in post.places and post.nearest(place)}. Did a road change?')


def check_stops(post):
    """No Winga follows the roads for more than a day, "circles_per_day" circles, without a rest stop or a town on the way."""
    stops = {at for s in post.rule['rest_stops'] for at in s['by']}
    for s in post.rule['rest_stops']:
        for at in s['by']:
            if at not in post.flown:
                raise SystemExit(f'content/travel.json: the Winga rest stop {s["id"]} is at {at}, where no Winga flies')
        if s['kind'] != 'winga-rest' and 'x' not in s and s['id'] not in post.at:
            raise SystemExit(f'content/travel.json: the Winga rest stop {s["id"]} is not a place of content/world-map.json, so it needs its x and y')
    for a in post.posts:
        for b in post.posts:
            best, at, run = post.ways(a, post.flown), b, []
            while at is not None:
                run = run + [at] if isinstance(at, int) and at not in stops else []
                if len(run) > post.rule['circles_per_day']:
                    raise SystemExit(f'content/travel.json: from {a} to {b} a Winga flies over the circles {run} without a rest stop')
                at = best[at][2]


def rest_stops(post):
    """The rest stops with where each one is, for a map."""
    out = []
    for s in post.rule['rest_stops']:
        x, y = (s['x'], s['y']) if 'x' in s else post.at[s['by'][0] if s['kind'] == 'winga-rest' else s['id']]
        out.append({**s, 'x': x, 'y': y})
    return out


def published(rule, data, stretches, zone_list):
    """/data/winga-mail.json."""
    post = Post(rule, data, stretches)
    check(post)
    check_stops(post)
    towns = post.posts
    others = sorted(k for k in post.near if isinstance(k, str) and k not in towns)
    return {
        '_about': [
            'How long Winga mail takes in the #HusbandOutWorld world, for any game or site that sends a letter. Published by the build (tools/winga_mail.py) from content/travel.json and content/world-map.json.',
            '"rule" is "winga_mail" of content/travel.json: its fields are explained in that file\'s _about, and "keeps" says what every game keeps.',
            '"embassies" are the towns Winga mail flies between, by the ids of /data/world-map.json: the ones with an embassy, and Hifuna, whose letters go to One Way Camp ("outposts" in the rule). "days" holds the days one way: days[i][j] is from embassies[i] to embassies[j]. Zero is the same town. An answer flies back, so it takes twice as long; in the same town it takes "same_town_answer_days".',
            '"nearest" is the town whose embassy keeps the letters of every other city and village. Somebody has to go there to pick one up, or to send one. A landmark is in its city.',
            '"ways" are the road circles a Winga flies over, for drawing it on the map: ways[i][j - i - 1] is from embassies[i] to embassies[j], for every j after i. The other way round it is the same list backwards. A number is a road circle, and [x, y] is a spot on the map where a Winga flies straight with no road under it. Each counts as one circle.',
            '"rest_stops" are where Wingas rest and a letter goes on with another one, by day and by night: "x" and "y" on the map, and "by", the circles or places of the way it is for. "kind" is "village", "inn", "lighthouse" ("of" is its village), "tower", "landmark" (with its "name"), or "winga-rest" for a small one that stands by itself.',
            'Storms aren\'t in "days", because they come and go with the date: each one on the way costs a letter a day. "zones" is for counting them: the zone of every circle on a way, a road circle by its number and a spot of a straight flight by "x,y". Its climate, the weather of any day and the steps are in Vraki Atlas (https://github.com/Deovandski/vraki-atlas, weather/ and src/atlas/winga.ts), and in tools/winga_mail.py.',
            '"own_lines" are ways that only some letters take, "from" and "to" places, one of them with no embassy, what it "carries" and who it is "for": "circles", "days" and "way" are as above.',
        ],
        'rule': post.rule,
        'embassies': towns,
        'days': [[post.days(a, b) for b in towns] for a in towns],
        'nearest': {p: post.nearest(p) for p in others},
        'ways': [[post.way(a, b) for b in towns[i + 1:]] for i, a in enumerate(towns)],
        'rest_stops': rest_stops(post),
        'own_lines': own_lines(post),
        'zones': way_zones(post, zone_list),
    }


def write(out_dir, rules, data, stretches):
    zone_list = json.load(open(os.path.join(CONTENT, 'zones.json'), encoding='utf-8'))['zones']
    check_ocean(rules['winga_mail'], data, zone_list)
    with open(os.path.join(out_dir, 'data', 'winga-mail.json'), 'w', encoding='utf-8') as f:
        json.dump(published(rules['winga_mail'], data, stretches, zone_list), f, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    import sys
    rules, data, zoned = (json.load(open(os.path.join(CONTENT, f), encoding='utf-8')) for f in ('travel.json', 'world-map.json', 'zones.json'))
    check_ocean(rules['winga_mail'], data, zoned['zones'])
    import paths
    post = Post(rules['winga_mail'], data, paths.read()['paths'])
    check(post)
    check_stops(post)
    args, bad = sys.argv[1:], None
    if '--atlas' in args:
        i = args.index('--atlas')
        bad = storms(post, zoned['zones'], args[i + 1])
        args = args[:i] + args[i + 2:]
        check_storms(post, bad)
    if len(args) == 3 and bad and post.days(*args[:2]) is not None:
        a, b, day = *args[:2], int(args[2])
        lost = len(post.held(a, b, day, bad))
        print(f'{a} to {b}, leaving on day {day}: {post.days(a, b) + lost} days, {lost} of them for storms')
    elif len(args) == 3:
        raise SystemExit('A letter on a day needs two towns with an embassy, and the weather of a clone of Vraki Atlas: --atlas ../vraki-atlas')
    elif len(args) == 2:
        a, b = args
        if post.days(a, b) is None:
            print(f'Winga mail flies only between embassies: {a} has its mail at {post.nearest(a)}, and {b} at {post.nearest(b)}')
        else:
            print(f'{a} to {b}: {post.circles(a, b)} circles, {post.days(a, b)} days, and an answer after {post.answer(a, b)}')
    elif len(args) == 1:
        print(f'{args[0]}: its mail is at {post.nearest(args[0])}')
    else:
        towns = post.posts
        print(' ' * 12 + ' '.join(f'{t[:4]:>4}' for t in towns))
        for a in towns:
            print(f'{a:<12}' + ' '.join(f'{post.days(a, b):>4}' for b in towns))
