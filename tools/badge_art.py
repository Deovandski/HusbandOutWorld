"""Cuts the badge maker's pictures (/badge-maker/) out of the illustrators' badges, so the page draws with Mitsukiven and
Feiourm's own art and never with a redrawing of it. It writes content/badge-maker/art/:

    front-green, front-black   a badge's front with no name on it (soul wood, and an official's black wood)
    back-green, back-black     its back, with Forway's logo
    lit                        the thermometer with all of it lit; the page shows it up to the Soul Energy picked
    ball-<name>                one corner ball each

and content/badge-maker/glyphs.json: the Vraki typeface's outlines, as they are in the font, so a saved badge needs no font
to be installed. Nothing in Legacy/ changes.

    pip install -r tools/requirements.txt numpy fonttools
    python3 tools/badge_art.py

It cuts them from the sheet of four badges (SHEET) and from the five blank ones beside it, "Badge - Citizen", "- Pearl",
"- Amethyst", "- Aquamarine" and "- Sapphire" (front and back side by side, PNG or WebP; --clean <folder> reads them from
another folder). The gem balls come from the blank ones. The green wood, the iron and the pearl do too once those pictures
are as big as the sheet's; until then the sheet's are sharper. When better ones arrive, run it again: the page needs no
other change. What it can't find keeps the picture it already has.
The build only reads what this wrote, so it needs neither numpy nor fonttools.
"""
import argparse, glob, json, os

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BTS = os.path.join(ROOT, 'Legacy', 'Behind The Scenes')
SHEET = os.path.join(BTS, 'Illustrations', 'Natural and Crafted Resources', 'Badges (Website).png')
FONT = os.path.join(BTS, 'Logo and Font', 'VrakiHusbandOutWorldSeries-Rg.ttf')
OUT = os.path.join(ROOT, 'content', 'badge-maker')

# The sheet: four badges of W x H pixels, and where each one's wood starts. A ball is a circle around a corner.
W, H = 1003, 754
LIT, BACK, BLACK, DIM = (157, 52), (1263, 52), (157, 875), (1262, 875)   # Pearl, its back, an official's, a citizen's
TEXT = (slice(80, 340), slice(40, 980))          # the names are written in here (rows, columns)
BALL = 68                                        # a ball's picture, wide and high
CLEAN = ('Citizen', 'Pearl', 'Amethyst', 'Aquamarine', 'Sapphire')
CHARS = " !'(),-.0123456789?ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz‘’"


def blur(a, r):
    """A Gaussian blur of a float array (rows, columns, channels), with the edges repeated."""
    k = np.exp(-np.arange(-3 * r, 3 * r + 1) ** 2 / (2 * r * r))
    k /= k.sum()
    for axis in (0, 1):
        pad = [(0, 0)] * 3
        pad[axis] = (3 * r, 3 * r)
        p = np.pad(a, pad, mode='edge')
        a = sum(w * np.take(p, np.arange(a.shape[axis]) + i, axis) for i, w in enumerate(k))
    return a


def grow(mask, r):
    return np.asarray(Image.fromarray((mask * 255).astype('uint8')).filter(ImageFilter.MaxFilter(2 * r + 1))) > 0


def fill(target, mask, guide):
    """target with the masked pixels painted over: the grain comes from guide (the same wood without the ink), the
    colour from what's around the mask, so nothing shows where the ink was."""
    keep = (~mask)[..., None].astype(float)
    rest = (target - guide) * keep
    tone = blur(rest, 9) / np.maximum(blur(keep, 9), 1e-3)
    return np.where(mask[..., None], guide + tone, target)


def ink(wood):
    """Where a name is written: thin lines darker (black ink) or redder (an official's) than the wood around them."""
    soft = blur(wood, 9)
    dark = (soft - wood).mean(-1) > 22
    red = (wood[..., 0] - wood[..., 1:].mean(-1)) - (soft[..., 0] - soft[..., 1:].mean(-1)) > 25
    out = np.zeros(dark.shape, bool)
    out[TEXT] = grow(dark | red, 3)[TEXT]
    return out


def corners(card, r):
    """The balls sit on the corners and hide them: fill each with the wood beside it, for balls of another shape. Each
    row is mirrored where the hole starts, and keeps the badge's own darker sides."""
    h, w = card.shape[:2]
    side = card[r + 5:h - r - 5].mean((0, 2))
    side[:12] /= side[12:20].mean()
    side[-12:] /= side[-20:-12].mean()
    side[12:-12] = 1
    y, x = np.mgrid[:h, :w]
    out = card.copy()
    for cy, cx in ((0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)):
        near = (x - cx) ** 2 + (y - cy) ** 2 < r * r
        edge = np.sqrt(np.maximum(r * r - (y - cy) ** 2, 0)).round().astype(int) + 1
        from_ = np.abs(cx - (2 * edge - np.abs(x - cx)))
        out[near] = (card[y, np.clip(from_, 0, w - 1)] * (side[x] / side[np.clip(from_, 0, w - 1)])[..., None])[near]
    return out


def ball(im, cx, cy, d):
    """One ball as RGBA, BALL pixels wide: a circle of d pixels around (cx, cy), with 2 empty pixels around it."""
    pad = 2 * d / (BALL - 4)
    box = (cx - d / 2 - pad, cy - d / 2 - pad, cx + d / 2 + pad, cy + d / 2 + pad)
    left, top = max(0, -box[0]), max(0, -box[1])       # Pillow's box can't start outside the picture
    k = int(np.ceil(max(left, top, box[2] - im.width, box[3] - im.height, 0)))
    wide = Image.new('RGBA', (im.width + 2 * k, im.height + 2 * k))
    wide.paste(im.convert('RGBA'), (k, k))
    px = np.asarray(wide.resize((BALL, BALL), Image.LANCZOS, box=[v + k for v in box])).copy()
    y, x = np.mgrid[:BALL, :BALL] - (BALL - 1) / 2
    px[..., 3] = np.minimum(px[..., 3], np.clip(BALL / 2 - 2 - np.hypot(x, y) + .5, 0, 1) * 255)
    return Image.fromarray(px)


def ball_at(im, x0, y0, x1, y1, left=True, top=True):
    """The ball in a corner of a badge, inside the box: (centre x, centre y, diameter). It is measured on the two sides
    where it sticks out past the wood."""
    a = np.asarray(im.convert('RGBA'))[y0:y1, x0:x1, 3] > 128
    rows, cols = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0))
    y, x = rows[0] if top else rows[-1], cols[0] if left else cols[-1]      # where the ball starts
    cx, cy = np.flatnonzero(a[y]).mean(), np.flatnonzero(a[:, x]).mean()    # and its middle, right there
    d = 2 * (abs(cx - x) + abs(cy - y)) / 2 + 1
    return cx + x0 + .5, cy + y0 + .5, d


def save(im, name, quality=88):
    path = os.path.join(OUT, 'art', name + '.webp')
    im.save(path, 'WEBP', quality=quality, method=6)
    print(f'{name}: {im.width} x {im.height}, {os.path.getsize(path) // 1024} KB')


def as_image(a):
    return Image.fromarray(np.clip(a + .5, 0, 255).astype('uint8'))


def from_sheet():
    im = Image.open(SHEET)
    px = np.asarray(im.convert('RGB')).astype(float)
    card = lambda at: px[at[1]:at[1] + H, at[0]:at[0] + W]
    lit, back, black, dim = card(LIT), card(BACK), card(BLACK), card(DIM)

    # The wood is the same on every badge, so a name's pixels come from a badge that has no ink there.
    wood, holes = lit.copy(), ink(lit)
    inked_back = grow((wood - back).mean(-1) > 6, 3) | ink(back)
    use = holes & ~inked_back
    wood[use], holes = back[use], holes & inked_back
    use = holes & ~ink(dim)
    wood[use], holes = dim[use], holes & ink(dim)
    soft = blur(wood * (~holes)[..., None], 6) / np.maximum(blur((~holes)[..., None].astype(float), 6), 1e-3)
    wood = np.where(holes[..., None], soft, wood)
    front = fill(dim, ink(dim), wood)

    # Black wood: the same grain, in gray. Fit the gray to the green, then fill the red ink with it.
    a = np.c_[wood[200:380, 50:950].reshape(-1, 3), np.ones(180 * 900)]
    fit = np.linalg.lstsq(a, black[200:380, 50:950].reshape(-1, 3), rcond=None)[0]
    to_gray = lambda card: (np.c_[card.reshape(-1, 3), np.ones(W * H)] @ fit).reshape(H, W, 3)
    gray = to_gray(wood)
    front_black = fill(black, ink(black), gray)
    # Its back, which no picture shows (Deovandski made this one official, 2026-12-31, #659): the green back in the same gray, evened out with the front's own shades.
    y, x = np.mgrid[:H, :W]
    clean = np.ones((H, W), bool)
    clean[395:710] = False
    clean &= np.minimum(x, W - 1 - x) + np.minimum(y, H - 1 - y) > 75
    clean = clean[..., None].astype(float)
    back_black = to_gray(back) + blur((front_black - gray) * clean, 70) / np.maximum(blur(clean, 70), 1e-3)

    out = {'front-green': front, 'front-black': front_black, 'back-green': back, 'back-black': back_black}
    out = {k: as_image(corners(v, 44)) for k, v in out.items()}
    out['lit'] = lit_thermometer(lit, dim)
    r = 45                                       # around each corner, enough for a ball
    for name, (x, y), (right, bottom) in (('iron', DIM, (0, 0)), ('pearl', LIT, (0, 0)), ('yellow', BLACK, (0, 0)),
                                          ('red', BLACK, (1, 0)), ('green', BLACK, (0, 1)), ('blue', BLACK, (1, 1))):
        cx, cy = x + right * (W - 1), y + bottom * (H - 1)
        out['ball-' + name] = ball(im, *ball_at(im, cx - r, cy - r, cx + r, cy + r, not right, not bottom))
    return out


def lit_thermometer(lit, dim):
    """The thermometer with everything lit. The Pearl badge on the sheet is lit up to somewhere past 6; the rest of the
    thick bar gets the same reds: each pixel the red that is as bright, among the lit ones, as it is among the unlit. Its
    dark outline stays as it is."""
    y, x = np.mgrid[:H, :W]
    red = lambda a: a[..., 0] - a[..., 1:].mean(-1) > 12
    bars = (red(lit) | red(dim)) & (y > 400) & (y < 680) & ((x < 112) | ((y > 466) & (y < 610)))
    out, done, low = lit.copy(), 200, y > 526
    inside = ~grow(grow(~grow(bars & low & red(dim), 3), 3), 3)      # with no specks in it, and without its outline
    out[low & ~inside] = dim[low & ~inside]
    light = dim.mean(-1)
    light = light - (blur((light * inside)[..., None], 9) / np.maximum(blur(inside[..., None].astype(float), 9), 1e-3))[..., 0]
    todo, like = inside & (x >= done), inside & (x > 112) & (x < done)
    rank = np.argsort(np.argsort(light[todo])) / todo.sum()
    for c in range(3):
        out[..., c][todo] = np.quantile(lit[..., c][like], rank)
    solid = grow(~grow(bars, 3), 3 + 1)                         # the outline's outer edge has the green wood in it
    alpha = blur((~solid * 255.)[..., None], 1)
    return Image.fromarray(np.concatenate([np.asarray(as_image(out)), np.clip(alpha, 0, 255).astype('uint8')], -1))


def from_clean(folder):
    """The blank badges: a ball each, and the wood when it is at least as big as the sheet's."""
    out = {}
    for name in CLEAN:
        path = next(iter(glob.glob(os.path.join(folder, f'Badge - {name}.*'))), None)
        if not path:
            print(f'Badge - {name}: not in {folder}, skipped')
            continue
        im = Image.open(path).convert('RGBA')
        a = np.asarray(im)[..., 3] > 200
        solid = lambda v: np.flatnonzero(np.diff(np.r_[0, v.astype(int), 0]))
        x0, x1, x2, x3 = solid(a[im.height // 3])[:4]                      # the front's wood, then the back's
        y0, y1 = solid(a[:, (x0 + x1) // 2])[[0, -1]]
        r = round((x1 - x0) * 45 / W)
        if x1 - x0 >= W or name not in ('Citizen', 'Pearl'):               # the sheet has those two
            at = ball_at(im, max(0, x0 - r), max(0, y0 - r), x0 + r, y0 + r)
            out['ball-' + ('iron' if name == 'Citizen' else name.lower())] = ball(im, *at)
        if name == 'Citizen' and x1 - x0 >= W:
            for side, a0, a1 in (('front', x0, x1), ('back', x2, x3)):
                wood = im.convert('RGB').resize((W, H), Image.LANCZOS, box=(int(a0), int(y0), int(a1), int(y1)))
                out[side + '-green'] = as_image(corners(np.asarray(wood).astype(float), 44))
    return out


def glyphs():
    """Each character's outline as an SVG path in font units (1000 per em, y down), and how wide it is."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont
    font = TTFont(FONT)
    cmap, shapes, out = font.getBestCmap(), font.getGlyphSet(), {}
    for c in CHARS:
        pen = SVGPathPen(shapes, ntos=lambda v: f'{v:g}')
        shapes[cmap[ord(c)]].draw(TransformPen(pen, (1, 0, 0, -1, 0, 0)))
        out[c] = [round(shapes[cmap[ord(c)]].width), pen.getCommands()]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--clean', default=os.path.dirname(SHEET), help='folder with the blank badges')
    a = ap.parse_args()
    os.makedirs(os.path.join(OUT, 'art'), exist_ok=True)
    art = {**from_sheet(), **from_clean(a.clean)}
    for name, im in art.items():
        save(im, name)
    with open(os.path.join(OUT, 'glyphs.json'), 'w', encoding='utf-8') as f:
        rows = ',\n'.join(f' {json.dumps(c, ensure_ascii=False)}: {json.dumps(g)}' for c, g in glyphs().items())
        f.write('{\n' + rows + '\n}\n')




if __name__ == '__main__':
    main()
