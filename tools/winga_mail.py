"""How long Winga mail takes, for every project that sends a letter (World Lore Q&A › Travel, T13).

One source each: the rule is "winga_mail" in content/travel.json, whose lines are written in the World Lore (Embassies &
Guilds.md › Cross-Kingdom Courier Services); the roads, their circles and the places are content/world-map.json. The build
joins the two into /data/winga-mail.json: the rule, the towns with an embassy, the days between every two of them, and the
nearest embassy of every other place, and the circles a Winga flies over, so a game only looks them up.

    python tools/winga_mail.py                     # the days between every two towns with an embassy
    python tools/winga_mail.py sanbi forway        # one letter
    python tools/winga_mail.py cruro               # where a place gets its mail

The rule, for a port (Vraki Atlas has one, src/atlas/winga.ts; "examples" and "nearest_examples" in the rule check it):
1. Winga mail flies only between towns with an embassy (Q20).
2. A Winga follows the roads and the lanes along the coast (T15). It never flies over a circle in "open_ocean", which are
   the ones farther than "shore_km" from land, and it takes no road that ends in a place in "goes_round". The desert roads
   are the ones the Sunpathing Towers stand on, so they are open.
   The way is the one with the fewest circles, and the shorter one on the map when two have as many. Where two roads share
   a circle, the letter changes roads there (T2). A town isn't a circle, so going through one adds nothing.
3. The days are the circles over "circles_per_day", rounded up, and never under "min_days".
4. In the same town no Winga flies: "same_town_days", and "same_town_answer_days" for an answer.
5. An answer flies back: twice the days one way.
6. A letter for any other place waits at its nearest embassy: the one with the fewest road circles on the way, and the
   nearer one on the map when two have as many. Somebody has to pick it up there, or hand one in. A place on no road sits
   on its nearest road circle, which counts as one of the way. Somebody travels this part, so every road and lane counts,
   the open ocean too.
A landmark is in its city ("in"). The lands past the map's edge have no embassy to go by.
"""
import heapq
import json
import math
import os

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'content')


class Post:
    def __init__(self, rule, data):
        self.rule, self.places = rule, {p['id']: p for p in data['places']}
        self.near = {}    # a town or a circle -> the ones next to it, for whoever travels
        self.flown = {}   # the same, where Wingas fly
        self.at = {x['id']: (x['x'], x['y']) for x in data['places'] + data['circles']}
        never, round_ = set(rule['open_ocean']), set(rule['goes_round'])
        for r in data['routes']:
            way = [r['from']] + r['ids'] + [r['to']]   # places are text, circles are numbers
            for a, b in zip(way, way[1:]):
                self._join(self.near, a, b)
                if not never & {a, b} and not round_ & {r['from'], r['to']}:
                    self._join(self.flown, a, b)
        circles = [c for c in data['circles'] if c['id'] in self.near]
        for p in data['places']:
            if p['id'] in self.near or p.get('off_map') or p.get('in') or p['kind'] not in ('city', 'village'):
                continue
            self._join(self.near, p['id'], min(circles, key=lambda c: (math.hypot(c['x'] - p['x'], c['y'] - p['y']), c['id']))['id'])
        # the towns with an embassy: the ones the map has one in, and Forway, whose palace is its embassy
        self.embassies = sorted({p['in'] for p in data['places'] if p['id'].endswith('-embassy') and p.get('in')} | {'forway'})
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
                    step = (n + isinstance(to, int), far + math.dist(self.at[at], self.at[to]))
                    if to not in best or step < best[to][:2]:
                        best[to] = (*step, at)
                        heapq.heappush(queue, (*step, str(to), to))
            self._ways[key] = best
        return self._ways[key]

    def circles(self, a, b):
        """Road circles a Winga flies over between two towns, or None."""
        return self.ways(self.town(a), self.flown).get(self.town(b), (None,))[0]

    def way(self, a, b):
        """The circles themselves, in order."""
        best, at, out = self.ways(self.town(a), self.flown), self.town(b), []
        while at is not None:
            if isinstance(at, int):
                out.insert(0, at)
            at = best[at][2]
        return out

    def nearest(self, place):
        """The town whose embassy keeps a place's letters: itself when it has one. None past the map's edge."""
        a = self.town(place)
        if a in self.embassies:
            return a
        trip = self.ways(a, self.near)
        return min((e for e in self.embassies if e in trip), key=lambda e: (trip[e][0], math.dist(self.at[a], self.at[e]), e), default=None)

    def days(self, a, b):
        """Days one way, or None where a place has no embassy."""
        a, b = self.town(a), self.town(b)
        if a not in self.embassies or b not in self.embassies:
            return None
        if a == b:
            return self.rule['same_town_days']
        return max(self.rule['min_days'], math.ceil(self.circles(a, b) / self.rule['circles_per_day']))

    def answer(self, a, b):
        """Days until an answer is back, or None."""
        n = self.days(a, b)
        return n if n is None else 2 * n or self.rule['same_town_answer_days']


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


def published(rule, data):
    """/data/winga-mail.json."""
    post = Post(rule, data)
    check(post)
    towns = post.embassies
    others = sorted(k for k in post.near if isinstance(k, str) and k not in towns)
    return {
        '_about': [
            'How long Winga mail takes in the #HusbandOutWorld world, for any game or site that sends a letter. Published by the build (tools/winga_mail.py) from content/travel.json and content/world-map.json.',
            '"rule" is "winga_mail" of content/travel.json: its fields are explained in that file\'s _about, and "keeps" says what every game keeps.',
            '"embassies" are the towns Winga mail flies between, by the ids of /data/world-map.json. "days" holds the days one way: days[i][j] is from embassies[i] to embassies[j]. Zero is the same town. An answer flies back, so it takes twice as long; in the same town it takes "same_town_answer_days".',
            '"nearest" is the town whose embassy keeps the letters of every other city and village. Somebody has to go there to pick one up, or to send one. A landmark is in its city.',
            '"ways" are the road circles a Winga flies over, for drawing it on the map: ways[i][j - i - 1] is from embassies[i] to embassies[j], for every j after i. The other way round it is the same list backwards.',
        ],
        'rule': post.rule,
        'embassies': towns,
        'days': [[post.days(a, b) for b in towns] for a in towns],
        'nearest': {p: post.nearest(p) for p in others},
        'ways': [[post.way(a, b) for b in towns[i + 1:]] for i, a in enumerate(towns)],
    }


def write(out_dir, rules, data):
    check_ocean(rules['winga_mail'], data, json.load(open(os.path.join(CONTENT, 'zones.json'), encoding='utf-8'))['zones'])
    with open(os.path.join(out_dir, 'data', 'winga-mail.json'), 'w', encoding='utf-8') as f:
        json.dump(published(rules['winga_mail'], data), f, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    import sys
    rules, data, zoned = (json.load(open(os.path.join(CONTENT, f), encoding='utf-8')) for f in ('travel.json', 'world-map.json', 'zones.json'))
    check_ocean(rules['winga_mail'], data, zoned['zones'])
    post = Post(rules['winga_mail'], data)
    check(post)
    if len(sys.argv) == 3:
        a, b = sys.argv[1:]
        if post.days(a, b) is None:
            print(f'Winga mail flies only between embassies: {a} has its mail at {post.nearest(a)}, and {b} at {post.nearest(b)}')
        else:
            print(f'{a} to {b}: {post.circles(a, b)} circles, {post.days(a, b)} days, and an answer after {post.answer(a, b)}')
    elif len(sys.argv) == 2:
        print(f'{sys.argv[1]}: its mail is at {post.nearest(sys.argv[1])}')
    else:
        towns = post.embassies
        print(' ' * 12 + ' '.join(f'{t[:4]:>4}' for t in towns))
        for a in towns:
            print(f'{a:<12}' + ' '.join(f'{post.days(a, b):>4}' for b in towns))
