"""How long Winga mail takes, for every project that sends a letter (World Lore Q&A › Travel, T13).

One source each: the rule is "winga_mail" in content/travel.json, whose lines are written in the World Lore (Embassies &
Guilds.md › Cross-Kingdom Courier Services); the roads, their circles and the places are content/world-map.json. The build
joins the two into /data/winga-mail.json: the rule, the towns with an embassy, the days between every two of them, and the
nearest embassy of every other place, so a game only looks a number up.

    python tools/winga_mail.py                     # the days between every two towns with an embassy
    python tools/winga_mail.py sanbi forway        # one letter
    python tools/winga_mail.py cruro               # where a place gets its mail

The rule, for a port (Vraki Atlas has one, src/atlas/winga.ts; "examples" and "nearest_examples" in the rule check it):
1. Winga mail flies only between towns with an embassy (Q20).
2. The way is the one with the fewest road circles, by land or water alike, and whoever may not use a road. Where two
   roads share a circle, the letter changes roads there (T2). A town isn't a circle, so going through one adds nothing.
3. The days are the circles over "circles_per_day", rounded up, and never under "min_days".
4. In the same town no Winga flies: "same_town_days", and "same_town_answer_days" for an answer.
5. An answer flies back: twice the days one way.
6. A letter for any other place waits at its nearest embassy: the one with the fewest road circles on the way, and the
   nearer one on the map when two have as many. Somebody has to pick it up there, or hand one in. A place on no road sits
   on its nearest road circle, which counts as one of the way.
A landmark is in its city ("in"). The lands past the map's edge have no embassy to go by.
"""
import heapq
import json
import math
import os


class Post:
    def __init__(self, rule, data):
        self.rule, self.places = rule, {p['id']: p for p in data['places']}
        self.near = {}   # a town or a circle -> the ones next to it
        for r in data['routes']:
            way = [r['from']] + r['ids'] + [r['to']]   # places are text, circles are numbers
            for a, b in zip(way, way[1:]):
                self._join(a, b)
        circles = [c for c in data['circles'] if c['id'] in self.near]
        for p in data['places']:
            if p['id'] in self.near or p.get('off_map') or p.get('in') or p['kind'] not in ('city', 'village'):
                continue
            self._join(p['id'], min(circles, key=lambda c: (math.hypot(c['x'] - p['x'], c['y'] - p['y']), c['id']))['id'])
        # the towns with an embassy: the ones the map has one in, and Forway, whose palace is its embassy
        self.embassies = sorted({p['in'] for p in data['places'] if p['id'].endswith('-embassy') and p.get('in')} | {'forway'})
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

    def nearest(self, place):
        """The town whose embassy keeps a place's letters: itself when it has one. None past the map's edge."""
        a = self.town(place)
        if a in self.embassies:
            return a
        reach = [e for e in self.embassies if self.circles(a, e) is not None]
        p = self.places[a]
        return min(reach, key=lambda e: (self.circles(a, e), math.hypot(self.places[e]['x'] - p['x'], self.places[e]['y'] - p['y']), e), default=None)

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


def check(post):
    for a, b, circles, days in post.rule['examples']:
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
        ],
        'rule': post.rule,
        'embassies': towns,
        'days': [[post.days(a, b) for b in towns] for a in towns],
        'nearest': {p: post.nearest(p) for p in others},
    }


def write(out_dir, rules, data):
    with open(os.path.join(out_dir, 'data', 'winga-mail.json'), 'w', encoding='utf-8') as f:
        json.dump(published(rules['winga_mail'], data), f, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    import sys
    content = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'content')
    rules, data = (json.load(open(os.path.join(content, f), encoding='utf-8')) for f in ('travel.json', 'world-map.json'))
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
