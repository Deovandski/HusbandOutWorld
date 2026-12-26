"""How long Winga mail takes, for every project that sends a letter (World Lore Q&A › Travel, T13).

One source each: the rule is "winga_mail" in content/travel.json, whose lines are written in the World Lore (Embassies &
Guilds.md › Cross-Kingdom Courier Services); the roads, their circles and the places are content/world-map.json. The build
joins the two into /data/winga-mail.json: the rule, the towns with an embassy, and the days between every two places, so a
game only looks a number up.

    python tools/winga_mail.py                     # the days between every two towns with an embassy
    python tools/winga_mail.py sanbi long-bridge   # one letter

The rule, for a port (Vraki Atlas has one, src/atlas/winga.ts; "examples" in the rule are for checking it):
1. The way is the one with the fewest road circles, by land or water alike, and whoever may not use a road. Where two
   roads share a circle, the letter changes roads there (T2). A town isn't a circle, so going through one adds nothing.
2. A place on no road sits on its nearest road circle, which counts as one of the way. Farther from it than
   content/travel.json › off_road › join_km, the flight there counts too, at "off_road_km_per_day".
3. The days are the circles over "circles_per_day" plus the days off the roads, rounded up, and never under "min_days".
4. In the same town no Winga flies: "same_town_days", and "same_town_answer_days" for an answer.
5. An answer flies back: twice the days one way.
A landmark is in its city ("in"). The lands past the map's edge have no days: no one has counted the way.
"""
import heapq
import json
import math
import os

GRAIN = 1e-9   # so that 6 circles at 2 a day are 3 days and not 4, whatever the fractions did


class Post:
    def __init__(self, rules, data):
        self.rule, self.places = rules['winga_mail'], {p['id']: p for p in data['places']}
        self.px = (data.get('scale') or {}).get('km_per_px', 1.5)
        self.join = rules['off_road']['join_km']
        self.near = {}   # a town or a circle -> the ones next to it
        self.off = {}    # a place on no road -> the days it flies off the roads
        for r in data['routes']:
            way = [r['from']] + r['ids'] + [r['to']]   # places are text, circles are numbers
            for a, b in zip(way, way[1:]):
                self._join(a, b)
        circles = [c for c in data['circles'] if c['id'] in self.near]
        for p in data['places']:
            if p['id'] in self.near or p.get('off_map') or p.get('in') or p['kind'] not in ('city', 'village'):
                continue
            c = min(circles, key=lambda c: (math.hypot(c['x'] - p['x'], c['y'] - p['y']), c['id']))
            km = math.hypot(c['x'] - p['x'], c['y'] - p['y']) * self.px
            self._join(p['id'], c['id'])
            self.off[p['id']] = km / self.rule['off_road_km_per_day'] if km > self.join else 0
        self._ways = {}

    def _join(self, a, b):
        self.near.setdefault(a, set()).add(b)
        self.near.setdefault(b, set()).add(a)

    def town(self, place):
        """The town a place is in: itself, or a landmark's city."""
        return self.places[place].get('in') or place

    def ways(self, start):
        """The fewest road circles from a town to every other."""
        if start not in self._ways:
            best, queue = {start: 0}, [(0, str(start), start)]
            while queue:
                n, _, at = heapq.heappop(queue)
                if n > best[at]:
                    continue
                for to in self.near[at]:
                    far = n + isinstance(to, int)
                    if far < best.get(to, math.inf):
                        best[to] = far
                        heapq.heappush(queue, (far, str(to), to))
            self._ways[start] = best
        return self._ways[start]

    def circles(self, a, b):
        a, b = self.town(a), self.town(b)
        return self.ways(a).get(b) if a in self.near and b in self.near else None

    def days(self, a, b):
        """Days one way, or None when no one has counted the way."""
        a, b = self.town(a), self.town(b)
        if a == b:
            return self.rule['same_town_days']
        n = self.circles(a, b)
        if n is None:
            return None
        return max(self.rule['min_days'], math.ceil(n / self.rule['circles_per_day'] + self.off.get(a, 0) + self.off.get(b, 0) - GRAIN))

    def answer(self, a, b):
        """Days until an answer is back, or None."""
        n = self.days(a, b)
        return n if n is None else 2 * n or self.rule['same_town_answer_days']

    def embassies(self):
        """The towns with an embassy: the ones the map has one in, and Forway, whose palace is its embassy."""
        have = {p['in'] for p in self.places.values() if p['id'].endswith('-embassy') and p.get('in')} | {'forway'}
        return sorted(have)


def check(post):
    for a, b, circles, days in post.rule['examples']:
        if a not in post.places or b not in post.places:
            raise SystemExit(f'content/travel.json: winga_mail has an example from {a} to {b}, and content/world-map.json does not have both')
        if (post.circles(a, b), post.days(a, b)) != (circles, days):
            raise SystemExit(f'content/travel.json: winga_mail says {a} to {b} is {circles} circles and {days} days, but the roads of '
                             f'content/world-map.json make it {post.circles(a, b)} and {post.days(a, b)}. Did a road change?')


def published(rules, data):
    """/data/winga-mail.json."""
    post = Post(rules, data)
    check(post)
    towns = sorted(k for k in post.near if isinstance(k, str))
    return {
        '_about': [
            'How long Winga mail takes in the #HusbandOutWorld world, for any game or site that sends a letter. Published by the build (tools/winga_mail.py) from content/travel.json and content/world-map.json.',
            '"rule" is "winga_mail" of content/travel.json: its fields are explained in that file\'s _about, and "keeps" says what every game keeps.',
            '"days" holds the days one way: days[i][j] is from places[i] to places[j], by the ids of /data/world-map.json. A landmark is in its city. Zero is the same town. An answer flies back, so it takes twice as long; in the same town it takes "same_town_answer_days".',
            '"embassies" are the towns where a letter can be handed in and picked up.',
        ],
        'rule': post.rule,
        'embassies': post.embassies(),
        'places': towns,
        'days': [[post.days(a, b) for b in towns] for a in towns],
    }


def write(out_dir, rules, data):
    with open(os.path.join(out_dir, 'data', 'winga-mail.json'), 'w', encoding='utf-8') as f:
        json.dump(published(rules, data), f, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    import sys
    content = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'content')
    rules, data = (json.load(open(os.path.join(content, f), encoding='utf-8')) for f in ('travel.json', 'world-map.json'))
    post = Post(rules, data)
    check(post)
    if len(sys.argv) == 3:
        a, b = sys.argv[1:]
        print(f'{a} to {b}: {post.circles(a, b)} circles, {post.days(a, b)} days, and an answer after {post.answer(a, b)}')
    else:
        towns = post.embassies()
        print(' ' * 12 + ' '.join(f'{t[:4]:>4}' for t in towns))
        for a in towns:
            print(f'{a:<12}' + ' '.join(f'{post.days(a, b):>4}' for b in towns))
