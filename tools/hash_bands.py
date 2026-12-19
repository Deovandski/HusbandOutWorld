"""Danger types › Hash on the Interactive World Map (issue #435): the Hash band (1 Most to 5 Rarest) on water and land.

The rule, as Deovandski ruled it (World Lore Q&A › Factions and Danger Types, H1 to H4):
- water keeps its region's band (content/water-regions.json);
- land takes the band of its nearest water, measured over land: never across a barrier (Tolerideme's cliffs, the base of
  the mountains) or a terrain edge (the desert, the semi-arid land), all in "danger" › "hash" of content/world-map.json;
- a water region shapes only its own side of a closed barrier, the side where most of it lies (Fost Run starts at the
  falls inside Tolerideme's cliffs, but its band belongs below them);
- a zone is ground he ruled a band for (Fuhrair's pass); places and circles listed there are his rulings.

Pillow only, like the rest of the build. compute() works on a grid of 5 px of the map (800 x 400 cells) and returns the
band of any spot, and a picture of the land's bands for the map to draw under the water.
"""
from collections import deque

from PIL import Image, ImageDraw

STEP = 5   # map pixels per cell


def compute(data, water, picture):
    W, H = data['size']
    GW, GH = W // STEP, H // STEP
    hd = data['danger']['hash']
    k = W / water['size'][0]
    cell = lambda pts, f=1.0: [(int(x * f / STEP), int(y * f / STEP)) for x, y in pts]   # whole cells, as the proposal drew them

    reg, rid = Image.new('L', (GW, GH), 0), Image.new('L', (GW, GH), 0)
    dr, di = ImageDraw.Draw(reg), ImageDraw.Draw(rid)
    for i, r in enumerate(water['regions']):
        for sh in r['shapes']:
            dr.polygon(cell(sh, k), fill=int(r['band']))
            di.polygon(cell(sh, k), fill=i + 1)
    wall, inside = Image.new('L', (GW, GH), 0), Image.new('L', (GW, GH), 0)
    dw, dn = ImageDraw.Draw(wall), ImageDraw.Draw(inside)
    for b in hd.get('barriers', []) + hd.get('terrain', []):
        if b.get('closed'):
            pts = cell(b['points'])
            dw.line(pts + [pts[0]], fill=1, width=3)
            dn.polygon(pts, fill=1)
        for line in b.get('lines', []):
            dw.line(cell(line), fill=1, width=3)
    zone = Image.new('L', (GW, GH), 0)
    dz = ImageDraw.Draw(zone)
    for z in hd.get('zones', []):
        dz.polygon(cell(z['points']), fill=int(z['band']))

    reg, rid, wall, inside, zone = (list(im.getdata()) for im in (reg, rid, wall, inside, zone))
    # the picture's own water (hue 176° to 260°), so land is drawn only on land
    hsv = Image.open(picture).convert('RGB').resize((GW, GH), Image.BILINEAR).convert('HSV')
    wet = [h * 360 / 255 >= 176 and h * 360 / 255 <= 260 and s > 50 for h, s, _ in hsv.getdata()]

    # which side of the closed barriers each water region belongs to: where most of it lies
    count, ins = {}, {}
    for i, r in enumerate(rid):
        if r:
            count[r] = count.get(r, 0) + 1
            ins[r] = ins.get(r, 0) + inside[i]
    side = {r: ins[r] * 2 > count[r] for r in count}

    band = [0] * (GW * GH)
    q = deque()
    for i in range(GW * GH):
        if reg[i] and not wall[i] and bool(inside[i]) == side.get(rid[i], bool(inside[i])):
            band[i] = reg[i]
            q.append(i)
    steps = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy]

    def flood(q, walls):
        while q:
            i = q.popleft()
            x, y = i % GW, i // GW
            for dx, dy in steps:
                nx, ny = x + dx, y + dy
                if 0 <= nx < GW and 0 <= ny < GH:
                    j = ny * GW + nx
                    if not band[j] and not (walls and wall[j]):
                        band[j] = band[i]
                        q.append(j)
    flood(q, True)
    flood(deque(i for i in range(GW * GH) if band[i]), False)   # the walls themselves, and ground closed off by them
    for i in range(GW * GH):
        if zone[i]:
            band[i] = zone[i]

    def at(x, y):
        """The band at a spot of the map: its water region's, else the land's."""
        i = min(GH - 1, max(0, int(y / STEP))) * GW + min(GW - 1, max(0, int(x / STEP)))
        return zone[i] or reg[i] or band[i]

    def picture_of(colors, alpha=255):
        """The land's bands as a picture (GW x GH), reaching two cells under the water's edge so no gap shows."""
        land = [not wet[i] and not reg[i] for i in range(GW * GH)]
        near = [False] * (GW * GH)
        for i in range(GW * GH):
            if land[i]:
                x, y = i % GW, i // GW
                for dx in (-2, -1, 0, 1, 2):
                    for dy in (-2, -1, 0, 1, 2):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < GW and 0 <= ny < GH:
                            near[ny * GW + nx] = True
        px = []
        for i in range(GW * GH):
            if land[i] or (near[i] and reg[i]):
                r, g, b = colors[band[i]]
                px.append((r, g, b, alpha))
            else:
                px.append((0, 0, 0, 0))
        im = Image.new('RGBA', (GW, GH))
        im.putdata(px)
        return im

    return at, picture_of
