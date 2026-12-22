"""Pixel Deo, shrugging: the 404 page's ShrugDeo (#512), drawn at build time into one crisp inline SVG (no image file,
no script). Ported from Deovandski-repo-template (src/components/reusable/ShrugDeo.astro with pixel-deo/sprite.ts and
pixel-deo/shrug.ts), which come from Deovandski/Deovandski (Deovandski#618). render() is sprite.ts's, line for line,
for the poses the shrug uses (the survival and mitre modes are left out); it draws the same pixels, and JavaScript's
rounding is kept (js_round). A fix to the sprite goes to Deovandski/Deovandski first, then here.

    shrug_deo_html('Pixel Deo in his yellow robes and crown hat, shrugging')

label: what it shows, for screen readers (role="img"); without one it's decorative and hidden from them.
Styles: site/css/shrug-deo.css (theme with --shrug-width, default 15rem). He drops his arms and shrugs again every
few seconds; with prefers-reduced-motion he just holds the shrug.
"""
import math
from html import escape

GW, GH = 40, 54
DEFAULT_COLORS = {'hat': '#1c1a1d', 'hatTrim': '#e2b33c', 'skin': '#f0c8a8', 'beard': '#3b2a20',
                  'robe': '#f5c518', 'pattern': '#2f5fbf', 'hem': '#ffffff', 'boots': '#f2b705'}
# shrug.ts: arms down, then shoulders and open palms up with his brows raised.
SHRUG = [
    {'r': {'hand': [5, 10], 'elbow': [4, 6]}, 'l': {'hand': [-5, 10], 'elbow': [-4, 6]}, 'hip': 0, 'lean': 0, 'legs': 3},
    {'r': {'hand': [9, 0], 'elbow': [5, 7], 'palm': True}, 'l': {'hand': [-9, 0], 'elbow': [-5, 7], 'palm': True},
     'hip': 0, 'lean': 1, 'legs': 3, 'shrug': True},
]


def js_round(x):
    """JavaScript's Math.round: halves go up (Python's round() goes to the even number)."""
    return math.floor(x + 0.5)


def _sign(x):
    return (x > 0) - (x < 0)


def render(pose, c):
    """sprite.ts render(): a GH x GW grid of colours (or None), outlined in black."""
    g = [[None] * GW for _ in range(GH)]

    def put(x, y, col):
        x, y = js_round(x), js_round(y)
        if 0 <= x < GW and 0 <= y < GH:
            g[y][x] = col

    def rect(x, y, w, h, col):
        j = 0
        while j < h:
            i = 0
            while i < w:
                put(x + i, y + j, col)
                i += 1
            j += 1

    def ellipse(cx, cy, rx, ry, col, frm=-99, to=99):
        y = math.floor(cy - ry)
        while y <= cy + ry:
            x = math.floor(cx - rx)
            while x <= cx + rx:
                if frm <= y <= to and ((x - cx) / (rx + 0.4)) ** 2 + ((y - cy) / (ry + 0.4)) ** 2 <= 1:
                    put(x, y, col)
                x += 1
            y += 1

    def line(x0, y0, x1, y1, w, col):
        n = math.ceil(math.hypot(x1 - x0, y1 - y0) * 2)
        for i in range(n + 1):
            x = x0 + ((x1 - x0) * i) / n if n else x0
            y = y0 + ((y1 - y0) * i) / n if n else y0
            rect(x - w / 2, y - w / 2, w, w, col)

    bob = pose.get('bob', 0) - (2 if pose.get('toe') else 0)
    cx = 20
    hip = pose['hip']
    # Legs and boots.
    leg_y = 41 + bob
    for side in (-1, 1):
        kicking = pose.get('kick') == side
        fx = cx + side * (pose['legs'] + 6 if kicking else pose['legs']) + hip * 0.5
        fy = 45 + bob if kicking else 49 - (2 if pose.get('toe') else 0)
        line(cx + side * 2 + hip, leg_y, fx, fy, 3, c['robe'])
        if pose.get('toe') and not kicking:
            rect(fx - 1, fy, 3, 4, c['boots'])  # on tiptoe: a narrow boot standing up
        else:
            rect(fx - 2, fy, 5, 3, c['boots'])
    # Robe: a trapezoid from the shoulders to a hem that swings with the hips, blue pattern, striped hem.
    top, bottom = 24 + bob, 44 + bob
    for y in range(top, bottom + 1):
        k = (y - top) / (bottom - top)
        half = 6 + k * 4.5
        shift = hip * k
        for x in range(js_round(cx - half + shift), js_round(cx + half + shift) + 1):
            col = c['robe']
            if y >= bottom - 2:
                col = c['hem'] if (x + y) % 2 else c['pattern']  # striped hem
            elif (x * 7 + y * 3) % 11 == 0 or (y == top + 6 and abs(x - cx - shift) < 3):
                col = c['pattern']  # dragon and cloud dots
            put(x, y, col)

    # Arms: wide yellow sleeves with a hand.
    def draw_arm(side, arm):
        sx = cx + side * 6 + hip * 0.1
        sy = top + (0 if pose.get('shrug') else 2)
        hx, hy = sx + arm['hand'][0], sy + arm['hand'][1]
        if arm.get('elbow'):
            ex, ey = sx + arm['elbow'][0], sy + arm['elbow'][1]
            line(sx, sy, ex, ey, 4, c['robe'])
            # An open palm sits clear of the sleeve, which ends at the wrist.
            line(ex, ey, hx - side * 2 if arm.get('palm') else hx, hy + 1 if arm.get('palm') else hy, 3, c['robe'])
        else:
            line(sx, sy, hx, hy, 4, c['robe'])
        if arm.get('palm'):
            # An open hand, palm up: a flat palm tipped outwards, with the fingers' ends turned up.
            rect(hx - 1 if side > 0 else hx - 3, hy, 5, 2, c['skin'])
            put(hx + side * 3, hy - 1, c['skin'])
            put(hx - side, hy - 1, c['skin'])  # the thumb
        else:
            rect(hx - 1, hy - 1, 3, 3, c['skin'])
        if arm.get('point'):
            dx = _sign(arm['hand'][0]) or 1
            dy = _sign(arm['hand'][1]) or -1
            put(hx + dx * 2, hy + dy * 2, c['skin'])
            put(hx + dx * 3, hy + dy * 3, c['skin'])
        if arm.get('thumb'):
            put(hx, hy - 2, c['skin'])
            put(hx, hy - 3, c['skin'])

    arms = ((1, pose['r']), (-1, pose['l']))
    for side, arm in arms:
        if not arm.get('front'):
            draw_arm(side, arm)
    # Big chibi head with the crown hat.
    hx = cx + pose['lean'] + hip * 0.2
    hy = 14 + bob
    ellipse(hx, hy, 8, 8, c['skin'])
    if pose.get('back'):
        ellipse(hx, hy, 8, 8, c['beard'], hy - 2, hy + 6)  # the back of the head
    else:
        # Short dark beard around the jaw, a moustache, eyes and brows.
        ellipse(hx, hy + 1, 8, 7, c['beard'], hy + 3, hy + 9)
        rect(hx - 2, hy + 3, 5, 1, c['beard'])
        look = pose.get('look', 0)
        if pose.get('grin'):
            rect(hx - 2, hy + 5, 5, 1, '#b24a3a')
            rect(hx - 1, hy + 5, 3, 1, '#ffffff')
        elif pose.get('shrug'):
            rect(hx - 2, hy + 5, 3, 1, '#b24a3a')
            put(hx + 1, hy + 4, '#b24a3a')
        else:
            rect(hx - 1, hy + 5, 3, 1, '#b24a3a')
        rect(hx - 4 + look, hy, 2, 2, '#1b1b1b')
        rect(hx + 3 + look, hy, 2, 2, '#1b1b1b')
        brow = hy - (3 if pose.get('shrug') else 2)
        rect(hx - 5, brow, 3, 1, c['beard'])
        rect(hx + 3, brow, 3, 1, c['beard'])
    # Crown hat: black with gold trim and studs, a little gold top.
    rect(hx - 7, hy - 10, 15, 5, c['hat'])
    rect(hx - 8, hy - 6, 17, 2, c['hatTrim'])
    rect(hx - 1, hy - 13, 3, 3, c['hatTrim'])
    for i in range(-6, 7, 3):
        put(hx + i, hy - 8, c['hatTrim'])
    # Arms marked front go over the face.
    for side, arm in arms:
        if arm.get('front'):
            draw_arm(side, arm)
    # Outline.
    out = [row[:] for row in g]

    def at(x, y):
        return g[y][x] if 0 <= x < GW and 0 <= y < GH else None

    for y in range(GH):
        for x in range(GW):
            if not g[y][x] and (at(x, y - 1) or at(x, y + 1) or at(x - 1, y) or at(x + 1, y)):
                out[y][x] = '#0d0b10'
    return out


def _paths(grid):
    """One <path> per colour, a 1-pixel-high strip per run of the same colour, in the order colours first appear."""
    paths = {}
    for y, row in enumerate(grid):
        x = 0
        while x < len(row):
            col, end = row[x], x + 1
            while end < len(row) and row[end] == col:
                end += 1
            if col:
                paths[col] = paths.get(col, '') + f'M{x} {y}h{end - x}v1h{x - end}z'
            x = end
    return ''.join(f'<path fill="{f}" d="{d}"/>' for f, d in paths.items())


def shrug_deo_html(label='', colors=None, cls=''):
    """Reusable component: the inline SVG (styles site/css/shrug-deo.css)."""
    c = {**DEFAULT_COLORS, **(colors or {})}
    down, up = (_paths(render(p, c)) for p in SHRUG)
    a11y = f' role="img" aria-label="{escape(label)}"' if label else ' aria-hidden="true"'
    return (f'<svg class="shrug-deo{" " + cls if cls else ""}" viewBox="0 0 {GW} {GH}" shape-rendering="crispEdges"{a11y}>'
            f'<g class="shrug-deo__down">{down}</g><g class="shrug-deo__up">{up}</g></svg>')
