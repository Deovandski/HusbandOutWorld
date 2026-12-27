#!/usr/bin/env python3
"""Build the #HusbandOutWorld website from the Legacy folder.

Everything the site shows comes from Legacy/ (the author's originals):
  * Legacy/Public            -> the "Public" layer (the old blog, as published)
  * Legacy/Behind The Scenes -> the "Behind The Scenes" layer (the full docs)
content/ holds the page map, alt text and typo fixes. Nothing here writes lore.

Usage: python tools/build.py [--out _site] [--cache .media-cache] [--no-images]
"""
import argparse, base64, hashlib, html, io, json, os, re, shutil, subprocess, sys, unicodedata
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from difflib import SequenceMatcher
from urllib.parse import quote, unquote

from markdown_it import MarkdownIt
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i18n  # the translations (tools/i18n.py)
from warn import WARN
import mdtwin  # Markdown twins of translated pages (tools/mdtwin.py)
import pwa  # the installable app: manifest, icons, service worker (tools/pwa.py)
import chronology  # the Story Chronology and its tree grid component (tools/chronology.py)
import time_keeper  # the Time Keeper pocket watch (tools/time_keeper.py)
import castle_mood  # Today's Bahyum-meter, Bahyum's mood meter (tools/castle_mood.py)
import badge_maker  # the Badge Maker page and component (tools/badge_maker.py)
import families  # family ties on the Characters page and the family tree component (tools/families.py)
import pixel_deo  # pixel Deo shrugging on the 404 page (tools/pixel_deo.py)

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEGACY = os.path.join(ROOT, 'Legacy')
BTS = os.path.join(LEGACY, 'Behind The Scenes')
PUB = os.path.join(LEGACY, 'Public')
CONTENT = os.path.join(ROOT, 'content')
SITE_SRC = os.path.join(ROOT, 'site')

_ASSET_V = {}
def asset(url):
    """/css/site.css -> /css/site.css?v=<content hash>, so a browser never pairs a new page with an old cached stylesheet."""
    if url not in _ASSET_V:
        f = os.path.join(SITE_SRC, url.lstrip('/'))
        _ASSET_V[url] = hashlib.sha1(open(f, 'rb').read()).hexdigest()[:10] if os.path.exists(f) else ''
    return url + (f'?v={_ASSET_V[url]}' if _ASSET_V[url] else '')

CFG = json.load(open(os.path.join(CONTENT, 'site.json')))
ALT = json.load(open(os.path.join(CONTENT, 'alt-text.json'))) if os.path.exists(os.path.join(CONTENT, 'alt-text.json')) else {}
FIXES = json.load(open(os.path.join(CONTENT, 'fixes.json'))) if os.path.exists(os.path.join(CONTENT, 'fixes.json')) else {}
MD_MAX = 150_000              # a page's Markdown twin bigger than this splits its Behind The Scenes layer by category
BUNDLE_MAX = 300_000          # the smaller full-text files in /llms/ stay under this where a page allows (bytes)
SUB_HEADING_MAX = 4           # a heading inside entries that shows up this many times is template, not a term (search index)
BLUR = json.load(open(os.path.join(CONTENT, 'blur.json'))) if os.path.exists(os.path.join(CONTENT, 'blur.json')) else {}

def blur_image(raw, percent):
    """A blurred PNG of an image, for display only (content/blur.json). 100% blurs by 6% of the longer side."""
    im = Image.open(io.BytesIO(raw))
    im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
    out = io.BytesIO()
    im.filter(ImageFilter.GaussianBlur(max(im.size) * 0.06 * percent / 100)).save(out, 'PNG')
    return out.getvalue()

QA_POINTER = re.compile(r' ?\(See World Lore Q&A › [^)]*\)')

def read_legacy(path):
    """Read a Legacy file and apply its display-only fixes from content/fixes.json."""
    text = open(path, encoding='utf-8').read()
    for fx in FIXES.get(rel(path), []):
        if fx['find'] not in text:
            print(f'warning: fix not found in {rel(path)}: {fx["find"][:60]!r}', file=sys.stderr)
        text = text.replace(fx['find'], fx['replace'])
    # "(See World Lore Q&A › …)" pointers trace a World Lore line back to its Q&A entry in the repo; the website
    # leaves them out (AI-DISCLOSURE.md explains the Q&A instead)
    text = QA_POINTER.sub('', text)
    return text

SUMMARIES = json.load(open(os.path.join(CONTENT, 'summaries.json'))) if os.path.exists(os.path.join(CONTENT, 'summaries.json')) else {}
TYPOS = json.load(open(os.path.join(CONTENT, 'typos.json'))) if os.path.exists(os.path.join(CONTENT, 'typos.json')) else {}
GH_BLOB = CFG['repo_url'] + '/blob/main/'
BASE = ''  # path the site is served under, e.g. "/HusbandOutWorld" on a GitHub project page; "" on a custom domain

REPO_HREF = re.compile(r'href="((?:Legacy|content|tools|site|\.github)(?:/[^"]*)?|(?:AI-DISCLOSURE|README|LICENSE|CLAUDE)\.md[^"]*)"')

def with_base(html_text):
    """Prefix every site-internal link (href="/...", src="/...") with BASE. Links to repo paths (e.g. "Legacy/...",
    from AI-DISCLOSURE.md) point at GitHub. Done here, after translation, so the translated text keeps its hash."""
    html_text = REPO_HREF.sub(lambda m: 'href="' + GH_BLOB + m.group(1) + '"', html_text)
    if not BASE:
        return html_text
    html_text = re.sub(r'(http-equiv="refresh" content="0; url=)/(?!/)', lambda m: f'{m.group(1)}{BASE}/', html_text)
    return re.sub(r'\b(href|src|data-full|action)="/(?!/)', lambda m: f'{m.group(1)}="{BASE}/', html_text)

def md_absolute(md_text):
    """Make site-internal Markdown links absolute, so the .md copies work anywhere."""
    return re.sub(r'\]\(/(?!/)', lambda m: '](' + CFG['base_url'] + '/', md_text)

# --------------------------------------------------------------------------- text helpers

def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    s = re.sub(r'[^a-zA-Z0-9]+', '-', s).strip('-').lower()
    return s or 'section'

def clean_heading(raw):
    t = raw.replace('\\', '')
    t = re.sub(r'!\[[^\]]*\]\[[^\]]*\]|!\[[^\]]*\]\([^)]*\)', '', t)
    t = t.replace('**', '').replace('__', '').strip()
    return t

def is_category(raw):
    return clean_heading(raw).startswith('--')

def category_name(raw):
    return clean_heading(raw).strip('-—– ').strip()   # some headings close with an em dash instead of --

def norm(s):
    s = re.sub(r'\{[^}]*\}', '', s.lower())
    s = re.sub(r'\([^)]*\)', '', s)
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    s = re.sub(r'[^a-z0-9]', '', s)
    return s

PINNED_FIRST = {'documentation notation', 'distance cost tier', 'food chains', 'isekai history'}

def alpha_key(title):
    """Sort key for A-to-Z lists: ignores case, accents and punctuation (so "Harry's Journey" sorts as "harrys journey")."""
    t = unicodedata.normalize('NFKD', title).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9 ]', '', t).strip()

def name_score(a, b):
    na, nb = norm(a), norm(b)
    if not na or not nb:
        return 0
    if na == nb:
        return 1.0
    if na.rstrip('s') == nb.rstrip('s'):
        return 0.98
    if len(na) > 3 and len(nb) > 3 and (na in nb or nb in na):
        return 0.9
    return SequenceMatcher(None, na, nb).ratio()

def fix_typos(md, src):
    for wrong, right in TYPOS.get('global', {}).items():
        md = re.sub(r'\b%s\b' % re.escape(wrong), right, md)
    for wrong, right in TYPOS.get(src, {}).items():
        md = md.replace(wrong, right)
    return md

def esc(s):
    return html.escape(s, quote=True)

def first_sentences(text, n=220):
    t = re.sub(r'!\[[^\]]*\]\([^)]*\)|!\[[^\]]*\]\[[^\]]*\]', '', text)
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)
    t = re.sub(r'[*_`#>]|\\', '', t)
    t = re.sub(r'\s+', ' ', t).strip()
    if len(t) <= n:
        return t
    cut = t[:n + 1]
    # end on the last whole sentence (keeping a closing quote mark), else on a whole word with an ellipsis
    ends = [m.end() for m in re.finditer(r'[.!?][”"’)]?(?= )', cut)]
    if ends and ends[-1] > 60:
        return cut[:ends[-1]]
    return cut[:n].rsplit(' ', 1)[0].rstrip(',;:—-') + '…'

def bullets_as_sentences(md):
    """List items as plain sentences, for one-line blurbs: "- Size: 2 cm" -> "Size: 2 cm."."""
    out = []
    for l in md.split('\n'):
        m = re.match(r'\s*[-*]\s+(.*)', l)
        if m:
            l = m.group(1).rstrip()
            if l and not re.search(r'[.!?:;…)"”]$', l):
                l += '.'
        out.append(l)
    return '\n'.join(out)


def prose_only(md):
    """Markdown minus headings, pictures and rules, so a blurb starts with real sentences
    (not "Freeish (Freeishan) Freeish Kingdom The Freeish Kingdom…")."""
    keep = [l for l in md.split('\n')
            if not re.match(r'\s*(#|!\[|---|\*\*\*|<!--)', l)                  # headings, pictures, rules
            and not re.match(r'\s*[*-]\s+(#+\s*)?\*\*[^*]+\*\*:?\s*\\?\s*$', l)    # label-only bullets ("* **Isekai History**")
            and not re.match(r'\s*[*-]\s+#+\s', l)                              # bullets that are headings ("* ### None")
            and not re.match(r'\s*[*-]\s+!\[', l)                               # bullets that are pictures
            and not re.match(r'\s*([*-]\s+)?(none|tbd|n/?a|\?+)\s*\\?\s*$', l, re.I)]   # empty placeholders
    return '\n'.join(keep)

def rel(path):
    return os.path.relpath(path, ROOT).replace(os.sep, '/')

def gh_link(path):
    return GH_BLOB + quote(rel(path))

# --------------------------------------------------------------------------- media

class Media:
    """Registers source images and writes web-sized copies (webp) into the site."""
    def __init__(self, out, cache, enabled=True):
        self.out, self.cache, self.enabled = out, cache, enabled
        self.jobs = {}      # key -> (source, kind)
        self.info = {}      # key -> dict(url, thumb, w, h, src)
        os.makedirs(os.path.join(out, 'media'), exist_ok=True)
        os.makedirs(cache, exist_ok=True)

    def _key(self, ident):
        return hashlib.sha1(ident.encode()).hexdigest()[:14]

    def file(self, path):
        if not os.path.exists(path):
            return None
        key = self._key(rel(path) + ':' + str(os.path.getsize(path)))
        if key not in self.info:
            self.jobs[key] = ('file', path)
            self.info[key] = {'src': rel(path), 'url': f'/media/{key}.webp', 'thumb': f'/media/{key}-t.webp'}
        return self.info[key]

    def video(self, path):
        """Copy a video (mp4/webm) into the site as is, named by its content, and return its URL. Videos are
        small and already web-ready, so they are copied even in a --no-images build."""
        if not os.path.exists(path):
            return None
        key = self._key(rel(path) + ':' + str(os.path.getsize(path)))
        ext = os.path.splitext(path)[1].lower()
        dst = os.path.join(self.out, 'media', key + ext)
        if not os.path.exists(dst):
            shutil.copyfile(path, dst)
        return {'src': rel(path), 'url': f'/media/{key}{ext}'}

    def derived(self, path, label):
        """Register a picture the build made itself (e.g. one cover cut out of a strip), labelled with its source."""
        key = self._key(label + ':' + str(os.path.getsize(path)))
        if key not in self.info:
            self.jobs[key] = ('file', path)
            self.info[key] = {'src': label, 'url': f'/media/{key}.webp', 'thumb': f'/media/{key}-t.webp'}
        return self.info[key]

    def data_uri(self, uri, origin):
        m = re.match(r'data:image/[a-z+]+;base64,(.*)', uri, re.S)
        if not m:
            return None
        raw = base64.b64decode(m.group(1))
        key = hashlib.sha1(raw).hexdigest()[:14]
        blur = BLUR.get(key, {}).get('blur')
        if blur:
            key += f'-b{blur}'  # a new name, so a cached unblurred copy is never reused
        if key not in self.info:
            p = os.path.join(self.cache, key + '.src')
            if not os.path.exists(p):
                open(p, 'wb').write(blur_image(raw, blur) if blur else raw)
            self.jobs[key] = ('file', p)
            self.info[key] = {'src': origin + ' (embedded image)', 'url': f'/media/{key}.webp', 'thumb': f'/media/{key}-t.webp'}
        return self.info[key]

    def process(self):
        todo = []
        for key, (_, path) in self.jobs.items():
            for suffix, size in (('', 1600), ('-t', 520)):
                c = os.path.join(self.cache, key + suffix + '.webp')
                if not os.path.exists(c):
                    todo.append((path, c, size))
        if todo and self.enabled:
            print(f'images: converting {len(todo)} files', flush=True)
            with ProcessPoolExecutor() as ex:
                for _ in ex.map(convert_image, todo, chunksize=4):
                    pass
        for key in self.jobs:
            for suffix in ('', '-t'):
                c = os.path.join(self.cache, key + suffix + '.webp')
                if os.path.exists(c):
                    shutil.copyfile(c, os.path.join(self.out, 'media', key + suffix + '.webp'))
            dims = os.path.join(self.cache, key + '.json')
            if os.path.exists(dims):
                self.info[key].update(json.load(open(dims)))

def convert_image(job):
    src, dst, size = job
    try:
        im = Image.open(src)
        im.draft('RGB', (size * 2, size * 2))
        if im.mode in ('P', 'LA', 'L'):
            im = im.convert('RGBA')
        elif im.mode not in ('RGB', 'RGBA'):
            im = im.convert('RGB')
        w, h = im.size
        if not dst.endswith('-t.webp'):
            json.dump({'w': w, 'h': h}, open(dst[:-5] + '.json', 'w'))
        im.thumbnail((size, size * 3), Image.LANCZOS)
        im.save(dst, 'WEBP', quality=82, method=4)
    except Exception as ex:
        print(f'{WARN}image failed: {src}: {ex}', file=sys.stderr)

# --------------------------------------------------------------------------- markdown

class Renderer:
    def __init__(self, media):
        self.media = media
        self.md = MarkdownIt('commonmark', {'html': False, 'linkify': False, 'typographer': False}).enable(['table', 'strikethrough'])
        # markdown-it binds render rules to its renderer, so hand it plain functions
        # (a bound method gets re-bound on Python 3.12 and loses this object).
        self.md.add_render_rule('image', lambda renderer, tokens, idx, options, env: self._image(tokens, idx, options, env))
        self.md.add_render_rule('link_open', lambda renderer, tokens, idx, options, env: self._link_open(tokens, idx, options, env))
        self.md.add_render_rule('heading_open', lambda renderer, tokens, idx, options, env: self._heading_open(tokens, idx, options, env))

    def _heading_open(self, tokens, idx, options, env):
        """Give headings inside a lore entry an id ("<entry>--<heading>"), so search can link straight to them."""
        ids = env.get('ids')
        if ids is not None and idx + 1 < len(tokens):
            text = clean_heading(tokens[idx + 1].content)
            if text:
                base = ids['prefix'] + '--' + slugify(text)
                a, n = base, 2
                while a in ids['used']:
                    a, n = f'{base}-{n}', n + 1
                ids['used'].add(a)
                tokens[idx].attrSet('id', a)
        return self.md.renderer.renderToken(tokens, idx, options, env)

    def _image(self, tokens, idx, options, env):
        t = tokens[idx]
        src = t.attrGet('src') or ''
        alt = self.md.renderer.renderInlineAsText(t.children or [], options, env)
        if src.lower().endswith(VIDEO_EXT):  # ![caption](clip.mp4) becomes a video player
            v = self.video_file(src, env)
            return video_figure(v['url'], alt or default_alt(v['src'])) if v else ''
        info = self.resolve(src, env)
        if not info:
            if src.startswith('http'):
                return f'<img src="{esc(src)}" alt="{esc(alt)}" loading="lazy">'
            return ''
        alt = alt or ALT.get(info['src'], {}).get('alt') or default_alt(info['src'])
        w = f' width="{info["w"]}" height="{info["h"]}"' if info.get('w') else ''
        return (f'<a class="img-link" href="{info["url"]}" data-full="{info["url"]}">'
                f'<img src="{info["url"]}" alt="{esc(alt)}" loading="lazy"{w}></a>')

    def _link_open(self, tokens, idx, options, env):
        t = tokens[idx]
        href = t.attrGet('href') or ''
        if href.startswith('http'):
            t.attrSet('rel', 'noopener')
        return self.md.renderer.renderToken(tokens, idx, options, env)

    def resolve(self, src, env):
        if src.startswith('data:'):
            return self.media.data_uri(src, env.get('origin', ''))
        if src.startswith('http'):
            return None
        base = env.get('base', ROOT)
        p = os.path.normpath(os.path.join(base, unquote(src)))
        if not os.path.exists(p) and os.path.isdir(os.path.dirname(p)):
            low = os.path.basename(p).lower()  # the docs sometimes differ in letter case (Worldmap.png)
            for f in os.listdir(os.path.dirname(p)):
                if f.lower() == low:
                    p = os.path.join(os.path.dirname(p), f)
                    break
        return self.media.file(p)

    def video_file(self, src, env):
        if src.startswith('http'):
            return None
        return self.media.video(os.path.normpath(os.path.join(env.get('base', ROOT), unquote(src))))

    def render(self, text, base=ROOT, origin='', refs=None, ids=None):
        if refs:
            text = re.sub(r'!\[([^\]]*)\]\[(image\d+)\]', lambda m: f'![{m.group(1)}]({refs[m.group(2)]})' if m.group(2) in refs else '', text)
        text = re.sub(r'!\[[^\]]*\]\[image\d+\]', '', text)  # references with no image behind them
        out = self.md.render(text, {'base': base, 'origin': origin, 'ids': ids})
        return re.sub(r'<p>(<figure class="hv-video">.*?</figure>)</p>', r'\1', out)  # a figure can't sit inside a <p>

def heading_sections(block):
    """(id, title, text below it) for every heading with an id in a block of rendered HTML."""
    out = []
    for m in re.finditer(r'<h([1-6]) id="([^"]+)">(.*?)</h\1>(.*?)(?=<h[1-6][ >]|$)', block, re.S):
        title = html.unescape(re.sub(r'<[^>]+>', '', m.group(3))).strip()
        text = html.unescape(re.sub(r'<[^>]+>', ' ', m.group(4)))
        out.append((m.group(2), title, first_sentences(text, 300)))
    return out

def sub_heading_search(pub_html, bts_html, url, section, entry_title, entry_bts):
    """Search results for the headings inside a lore entry (e.g. "Sigil Rings" inside Darfaries Interface),
    so a term that is a heading, not an entry of its own, can still be found. Public first; a heading
    only in the full notes is Behind The Scenes."""
    items, seen = {}, {norm(entry_title)}
    for block, bts in ((pub_html, entry_bts), (bts_html, True)):
        for anchor, title, text in heading_sections(block):
            k = norm(title)
            if not k or k in seen and k not in items:
                continue
            if k in items:
                if bts and not items[k]['xb']:
                    items[k]['xb'] = text
                continue
            seen.add(k)
            items[k] = {'t': title, 'u': url + '#' + anchor, 's': section,
                        'x': '' if bts else text, 'xb': text, 'b': bts, 'sub': True}
    return list(items.values())

VIDEO_EXT = ('.mp4', '.webm')

def playground_game(lore_url):
    """The Playground game (content/site.json "playground") whose lore entry is at lore_url, or None."""
    return next((g for g in CFG.get('playground', {}).get('games', []) if g.get('lore') == lore_url), None)

def iso_darts_html(game, title, uid, save='', heading=True):
    """Reusable component: the iso darts scene (script site/js/iso-darts.js, styles site/css/iso-darts.css),
    ported from Deovandski/Deovandski (IsoDarts.astro). `game` is the JSON in content/territory-snipping.json;
    `uid` keeps the SVG's ids apart when there are several on a page. Every word the game shows is written
    in the hidden .iso-darts__strings block, so the translations reach it ({name} slots stay as they are)."""
    strings = {'you': game['players']['you']['name'], 'rival': game['players']['rival']['name'],
               **{f'line{i}': s['text'] for i, s in enumerate(game['script'])},
               'ringCentre': 'Yellow centre', 'ringInner': 'Inner ring', 'ringMiddle': 'Middle ring', 'ringOuter': 'Outer ring',
               'pt': '{n} pt', 'pts': '{n} pts',
               'yellow': 'yellow', 'orange': 'orange', 'purple': 'purple', 'green': 'green', 'blue': 'blue', 'red': 'red',
               'bounced': "{player}'s dart bounced off the wall.",
               'cancelled': 'Cancelled! Both darts on the {colour} territory are out.',
               'snipes': '{player} snipes the {colour} territory ({points}).',
               'clock': '⏱ {seconds}s · darts: {you} {youLeft}, {rival} {rivalLeft}',
               'low': 'Your dart flies low and lodges in the wall below the board.',
               'time': 'Time! The room starts to move too much…',
               'warmup': 'His first dart clings, then falls. The second lands on a green territory near the centre.',
               'yourTurn': 'Your turn: press Throw (or Space) when the aim is where you want it.',
               'miss': 'He aims for the same green, and lands far above it, on purple.',
               'youWin': '{you} wins, somehow!', 'rivalWins': '{rival} wins.', 'draw': 'A draw!',
               'finalLive': 'Final score: {you} {youScore}, {rival} {rivalScore}. {verdict}',
               'finalTally': 'Final: {you} {youScore} · {rival} {rivalScore} · {verdict}',
               'summary': 'Best {n} pts · won {w}'}
    data = {k: v for k, v in game.items() if not k.startswith('_')}
    spans = ''.join(f'<span data-k="{k}">{esc(v)}</span>' for k, v in strings.items())
    return f"""<div class="iso-darts" data-no-zoom{f' data-save="{esc(save)}"' if save else ''} data-game="{esc(json.dumps(data, ensure_ascii=False))}">
<div class="iso-darts__strings" hidden>{spans}</div>
{f'<h3 class="iso-darts__title">{esc(title)}</h3>' if heading else ''}
<div class="iso-darts__stage">
<svg class="iso-darts__scene" viewBox="0 0 480 300" role="img" aria-label="An isometric tavern corner with a round, coloured dartboard on the wall">
<defs><pattern id="{uid}-planks" width="24" height="12" patternUnits="userSpaceOnUse" patternTransform="matrix(0.866 0.5 -0.866 0.5 0 0)"><rect width="24" height="12" fill="#6b4524"/><path d="M0 11.5 H24 M12 0 V12" stroke="#4e311a" stroke-width="1"/></pattern></defs>
<polygon points="240,400 20,273 240,146 460,273" fill="url(#{uid}-planks)"/>
<polygon points="20,273 20,-100 240,-227 240,146" fill="#3d2a22"/>
<polygon points="240,146 240,-227 460,-100 460,273" fill="#4a3329"/>
<path d="M240 146 V-227" stroke="#2a1c16" stroke-width="2"/>
<g transform="translate(100 250)"><polygon points="0,0 60,-35 110,-6 50,29" fill="#8a5a32" stroke="#4e311a" stroke-width="2"/><polygon points="50,29 110,-6 110,2 50,37" fill="#5e3c20"/><polygon points="0,0 50,29 50,37 0,8" fill="#6e4726"/><rect x="38" y="-28" width="10" height="16" rx="3" fill="#d9a441" opacity="0.85"/><rect x="62" y="-20" width="12" height="18" rx="3" fill="#d9a441" opacity="0.85"/></g>
<g class="iso-darts__wall" transform="matrix(0.62 0.36 0 0.72 350 110)"><circle r="110" fill="#2b1d16"/><g class="iso-darts__board"></g><g class="iso-darts__darts"></g><g class="iso-darts__reticle" visibility="hidden"><circle r="9" fill="none" stroke="#fff" stroke-width="2.5"/><path d="M-14 0 H-5 M5 0 H14 M0 -14 V-5 M0 5 V14" stroke="#fff" stroke-width="2.5"/></g></g>
</svg>
<div class="iso-darts__bubble" data-who="rival"><b class="iso-darts__who"></b><p class="iso-darts__line"></p></div>
<div class="iso-darts__hud" hidden><span class="iso-darts__clock"></span><span class="iso-darts__tally"></span></div>
</div>
<div class="iso-darts__controls"><button type="button" class="iso-darts__next">Next</button><button type="button" class="iso-darts__throw" hidden>Throw!</button><button type="button" class="iso-darts__restart" hidden>Play again</button></div>
<p class="iso-darts__live" aria-live="polite"></p>
<dl class="iso-darts__legend" aria-label="What each territory is worth"></dl>
</div>"""

MINARI_TERRAINS = {'plains': 'Plains', 'forest': 'Forest', 'water': 'Water', 'desert': 'Desert', 'snow': 'Snow', 'hifuna': 'Hifuna'}
MINARI_KINDS = {'races': 'humanoid', 'fauna': 'animal', 'beasts': 'monster'}
MINARI_STRINGS = {
    'pickOpponent': 'Choose your opponent', 'lv_easy': 'Easy', 'lv_medium': 'Medium', 'lv_hard': 'Challenging',
    'yourBattalion': 'Your battalion', 'reroll': 'Carve a new battalion',
    'hideStone': 'Choose the statue that hides your nari stone.', 'stoneIn': 'Your nari stone is inside {name}.',
    'needStone': 'Choose a statue for your nari stone first.', 'paint': 'Paint my statues', 'start': 'Start the match',
    'round': 'Round {n}', 'score': 'Rounds won: you {you}, {opp} {them}', 'field': 'Battlefield: {region}',
    'yourTurn': 'Your turn: choose a statue, then a square on your side.', 'oppTurn': '{opp} is choosing…',
    'pickSquare': 'Now choose a square for {name}.', 'withBase': 'Base: {flora}', 'noBase': 'No base',
    'pass': 'Pass', 'passed': '{who} passed.', 'you': 'You', 'full': 'That square is full.',
    'played': '{who} placed {name} on {terrain} (power {power}).',
    'playedBase': '{who} placed {name} on a {flora} base, on {terrain} (power {power}).',
    'laneWin': 'Lane {n}: {who} wins, {a} to {b}.', 'laneWinYou': 'Lane {n}: you win, {a} to {b}.', 'laneTie': 'Lane {n}: tied, {a} to {b}.',
    'eliminated': '{name} is eliminated: {result}', 'stoneYes': 'the nari stone was inside!', 'stoneNo': 'no stone inside.',
    'roundWin': '{who} wins round {n}.', 'roundWinYou': 'You win round {n}.', 'roundDraw': 'Round {n} is a draw.',
    'found': '{who} found the nari stone in {name}!', 'foundYou': 'You found the nari stone in {name}!',
    'matchWin': 'You win the match!', 'matchLose': '{opp} wins the match.', 'matchDraw': 'The match is a draw.',
    'summary': 'Won {w} · lost {l}',
    'again': 'Play again', 'nextRound': 'Next round', 'power': 'power {n}', 'home': 'home: {terrains}',
    'flying': 'Flying', 'armor': 'Armor', 'shield': 'Shield', 'cloak': 'Cloak',
    'flyingHelp': 'ignores lower ground', 'armorHelp': 'never weaker than its carving', 'shieldHelp': '+1 when outnumbered in its lane',
    'cloakHelp': 'its power stays hidden until the lanes are counted',
    'kind_humanoid': 'humanoid', 'kind_animal': 'animal', 'kind_monster': 'monster',
    'hand': 'Your statues', 'bases': 'Your flora bases', 'empty': 'None left.',
    'theirSide': "{opp}'s side", 'yourSide': 'Your side',
    'square': '{terrain}, height {h}', 'laneLabel': 'Lane {n}', 'hidden': '?', 'unknown': 'a statue',
    'stoneMark': 'Nari stone', 'out': 'Eliminated',
    'effPlus': '{sign}{n} to the statue on it', 'effPlusOn': '+{n} on {terrain}', 'effHeight': '+{n} at height {h} or more',
    'effKind': '+{n} to a {kind}', 'effFoeLane': '−{n} to every opposing statue in its lane',
    'effFoeTop': '−{n} to the strongest opposing statue in its lane', 'effRandom': 'a random {min} to +{max}',
    'statueInfo': '{name}, {kind}, power {power}, home: {terrains}{traits}', 'baseInfo': '{name}: {effect}',
    'statueOn': '{name}, power {power}', 'laneTotals': '{a} : {b}', 'stoneHidden': 'hides your nari stone',
}

def minari_summary(game):
    """One paragraph for the Markdown twin and llms.txt: what Minari is on this site."""
    return (f'A browser version of Minari, the carved-statue game from the series (World Lore, Sports, Games & Pastimes): '
            f'you play against {", ".join(o["short"] for o in game["opponents"][:-1])} or {game["opponents"][-1]["short"]}. Each side has {game["rules"]["statuesPerPlayer"]} statues '
            f'(Races, Fauna and Beasts) and {game["rules"]["floraPerPlayer"]} flora bases, hides its nari stone in one statue, and plays over '
            f'{game["rules"]["lanes"]} lanes of terrain from the Lands of Vraki. Best of three rounds, or find the other side\'s nari stone.')

def minari_html(game, uid, info, save=''):
    """Reusable component: Minari, the carved-statue game (script site/js/minari.js, styles site/css/minari.css), #131.
    `game` is content/minari.json; `info` maps (topic slug, lore entry title) to {'anchor', 'img'} from the World Lore
    pages, so each statue's, base's, land's and opponent's name, picture and lore link come from Legacy (one source).
    A name in minari.json that isn't a lore entry stops the build. Every word the game shows is written into the
    hidden .minari__strings block, so the translations reach it."""
    def entry(topic, name):
        e = info.get((topic, name))
        if not e:
            raise SystemExit(f'content/minari.json: "{name}" is not an entry of the {topic} topic in World Lore')
        return e
    def pic(e):
        return (e['img'] or {}).get('thumb') or (e['img'] or {}).get('url') or ''
    strings = dict(MINARI_STRINGS)
    strings.update({f't_{k}': v for k, v in MINARI_TERRAINS.items()})
    data = {'rules': game['rules'], 'terrains': [{'id': t['id'], 'color': t['color']} for t in game['terrains']],
            'regions': [], 'statues': [], 'flora': [], 'opponents': []}
    for i, r in enumerate(game['regions']):
        e = entry(r['topic'], r['name'])
        strings[f'r_{i}'] = r['name']
        data['regions'].append({'mix': r['mix'], 'height': r['height'], 'lore': f'/lore/{r["topic"]}/#{e["anchor"]}'})
    for i, st in enumerate(game['statues']):
        e = entry(st['topic'], st['name'])
        strings[f's_{i}'] = st['name']
        data['statues'].append({'power': st['power'], 'homes': st['homes'], 'traits': st['traits'],
                                'kind': MINARI_KINDS[st['topic']], 'img': pic(e), 'lore': f'/lore/{st["topic"]}/#{e["anchor"]}'})
    for i, f in enumerate(game['flora']):
        e = entry('flora', f['name'])
        strings[f'f_{i}'] = f['name']
        data['flora'].append({'effect': f['effect'], 'img': pic(e), 'lore': f'/lore/flora/#{e["anchor"]}'})
    for o in game['opponents']:
        e = entry('characters', o['name'])
        strings[f'o_{o["id"]}'] = o['short']
        data['opponents'].append({'id': o['id'], 'level': o['level'], 'img': pic(e), 'lore': f'/lore/characters/#{e["anchor"]}'})
    spans = ''.join(f'<span data-k="{k}">{esc(v)}</span>' for k, v in strings.items())
    rules = ''.join(f'<li>{x}</li>' for x in [
        f'Each side has <strong>{game["rules"]["statuesPerPlayer"]} carved statues</strong> (Races, Fauna and Beasts) and <strong>{game["rules"]["floraPerPlayer"]} flora bases</strong>. The creature a statue shows is its power.',
        'Before the match, hide your <strong>nari stone</strong> inside one of your statues. Your opponent hides theirs too.',
        f'The table has <strong>{game["rules"]["lanes"]} lanes</strong>. Each lane has a square on your side and one on theirs, with a terrain and a height. A statue on its home terrain gets <strong>+{game["rules"]["homeBonus"]}</strong>; standing higher than the square across gives <strong>+{game["rules"]["heightBonus"]} per level</strong>, lower gives the same as a minus.',
        'Take turns placing one statue on a square on your side, on a flora base if you like, or pass. Every piece you place is spent for the match, so save some for later rounds.',
        'When both sides have passed, each lane goes to the side with more power there. The losing side\'s statues in that lane are <strong>eliminated</strong>, and you see whether the nari stone was inside.',
        f'Win more lanes to win the round. First to <strong>{game["rules"]["roundsToWin"]} rounds</strong> wins, but finding the other side\'s nari stone wins at once.',
        'Painting your statues is just for looks.'])
    return (f'<div class="minari" id="{uid}-game" data-no-zoom{f' data-save="{esc(save)}"' if save else ''} data-game="{esc(json.dumps(data, ensure_ascii=False))}">'
            f'<div class="minari__strings" hidden>{spans}</div>'
            f'<details class="minari__rules"><summary>How to play</summary><ul>{rules}</ul></details>'
            '<div class="minari__app"><p class="minari__noscript">Minari needs JavaScript to play.</p></div>'
            '<p class="minari__live" aria-live="polite"></p>'
            '</div>')

def play_sideways_html(title, inner):
    """Reusable component: asks a phone held upright to turn sideways before showing a wide game (script
    site/js/play-sideways.js, styles site/css/play-sideways.css). Adapted from Deovandski/Deovandski
    (GimmickPlay.astro). Its words are in this markup, so the translations cover them."""
    return (f'<div class="play-sideways">'
            f'<div class="play-sideways__gate" role="group" aria-label="{esc(title)}: turn your phone sideways" hidden>'
            '<svg width="110" height="110" viewBox="0 0 140 140" aria-hidden="true">'
            '<rect x="46" y="22" width="48" height="86" rx="9" fill="none" stroke="currentColor" stroke-opacity="0.55" stroke-width="3"/>'
            '<rect x="27" y="56" width="86" height="48" rx="9" fill="none" stroke="var(--sideways-accent, #39c5bb)" stroke-width="3.5"/>'
            '<path d="M108 30 A40 40 0 0 1 122 62" fill="none" stroke="var(--sideways-accent, #39c5bb)" stroke-width="3" stroke-linecap="round"/>'
            '<path d="M114 62 L122 64 L126 56" fill="none" stroke="var(--sideways-accent, #39c5bb)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
            f'<p class="play-sideways__title">{esc(title)}</p>'
            '<p>Turn your phone sideways to play.</p>'
            '<p class="play-sideways__fine">The game starts as soon as the phone is sideways.</p>'
            '<button type="button" class="play-sideways__full" hidden>Play full screen</button>'
            '<button type="button" class="play-sideways__upright">Play upright instead</button>'
            f'</div><div class="play-sideways__game">{inner}</div></div>')

def fast_tab_html(title, inner, id='', summary='', bit=None, title_html=None):
    """Reusable component: a FastTab, a collapsible section in the style of Dynamics 365 F&O (script site/js/fast-tab.js,
    styles site/css/fast-tab.css), ported from Deovandski/Deovandski (FastTab.astro) for #151. `bit` is its permanent
    number in a share code (data-fasttabs-share on a container); `title_html` replaces the title (e.g. with a link)."""
    attrs = (f' id="{esc(id)}"' if id else '') + (f' data-bit="{int(bit)}"' if bit is not None else '')
    return (f'<details class="fasttab"{attrs}><summary class="fasttab__header">'
            f'<span class="fasttab__title">{title_html or esc(title)}</span>'
            f'<span class="fasttab__summary" data-fasttab-summary>{esc(summary)}</span>'
            '<svg class="fasttab__chevron" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true">'
            '<path d="M3 6l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
            f'</summary><div class="fasttab__body">{inner}</div></details>')

QUIZ_WORDS = {
    'round': 'Question {n} of {total}', 'score': 'Score', 'best': 'Best: {n}', 'summary': 'Best {n} / {total}',
    'alt': 'Picture {n}', 'right': 'Right! It’s {answer}.', 'wrong': 'Not quite: it’s {answer}.',
    'next': 'Next question', 'finish': 'See my score', 'end': 'You got {score} out of {total}.',
    'endTop': 'Perfect score!', 'endHigh': 'You clearly know your way around.', 'endMid': 'Not bad at all.',
    'endLow': 'Time for some reading!', 'again': 'Play again', 'hintLeft': 'Freebie: 1 left', 'hintUsed': 'Freebie used',
    'freebie': 'Snort! Two of those were never it.', 'more': 'Read more',
}

def quiz_card_html(bank, answers=(), facts=(), chatter=(), words=None, helper='', helper_label='Ask for a freebie (one per game)',
                   label='Quiz', save='', rounds=10, choices=4, track_seen=False, hello=''):
    """Reusable component: a multiple-choice quiz with a score card and a helper (script site/js/quiz-card.js, styles
    site/css/quiz-card.css), ported from Deovandski/Deovandski (PhotoQuiz.astro, #290) for #151, with the picture made
    optional. `bank` is a list of picture questions {answer, kind, img, alt, more} (their answers come from `answers`,
    [{key, name, kind, group}], with the words "ask_<kind>") or text questions {id, q, options, right, more} (`right` is
    the index of the right option, `id` what the "seen" list remembers it by). `facts` [{key, text}] and `chatter` [text] are what the helper says; `words`
    overrides QUIZ_WORDS. Every word is in the markup, so the translations reach it."""
    w = dict(QUIZ_WORDS, **(words or {}))
    items = []
    for q in bank:
        more = f' data-more="{esc(q["more"])}"' if q.get('more') else ''
        if 'q' in q:
            opts = ''.join(f'<li{" data-right" if i == q["right"] else ""}>{esc(o)}</li>' for i, o in enumerate(q['options']))
            qid = f' data-id="{esc(q["id"])}"' if q.get('id') else ''
            items.append(f'<li{qid}{more}><p>{esc(q["q"])}</p><ul>{opts}</ul></li>')
        else:
            items.append(f'<li data-answer="{esc(q["answer"])}" data-kind="{esc(q["kind"])}" data-img="{esc(q["img"])}" '
                         f'data-alt="{esc(q.get("alt", ""))}"{more}></li>')
    ans = ''.join(f'<li data-key="{esc(a["key"])}" data-kind="{esc(a["kind"])}" data-group="{esc(a.get("group", a["key"]))}">{esc(a["name"])}</li>' for a in answers)
    fct = ''.join(f'<li data-key="{esc(f["key"])}">{esc(f["text"])}</li>' for f in facts)
    cht = ''.join(f'<li>{esc(c)}</li>' for c in chatter)
    strings = ''.join(f'<span data-k="{k}">{esc(v)}</span>' for k, v in w.items())
    pic = any('q' not in q for q in bank)
    side = (f'<aside class="quiz-card__side"><div class="quiz-card__score"><span class="quiz-card__score-label">{esc(w["score"])}</span>'
            '<span class="quiz-card__score-n" aria-live="polite">0</span><span class="quiz-card__best"></span></div>'
            + (f'<button type="button" class="quiz-card__helper" aria-label="{esc(helper_label)}">{helper}'
               f'<span class="quiz-card__hint">{esc(w["hintLeft"])}</span></button>' if helper else '')
            + f'<p class="quiz-card__bubble" aria-live="polite"{"" if hello else " hidden"}>{esc(hello)}</p></aside>')
    return (f'<div class="quiz-card" data-quiz-card role="group" aria-label="{esc(label)}" data-rounds="{rounds}" data-choices="{choices}"'
            + (f' data-save="{esc(save)}"' if save else '') + (' data-track-seen' if track_seen else '') + '>'
            '<div class="quiz-card__board"><p class="quiz-card__round"></p>'
            + ('<figure class="quiz-card__pic" data-no-zoom><img alt="" decoding="async"></figure>' if pic else '')
            + '<p class="quiz-card__q" tabindex="-1"></p><div class="quiz-card__choices" role="group"></div>'
            '<p class="quiz-card__feedback" aria-live="polite"></p>'
            f'<p class="quiz-card__more" hidden><a href="#">{esc(w["more"])}</a></p>'
            '<button type="button" class="quiz-card__next" hidden></button></div>'
            '<div class="quiz-card__end" hidden><p class="quiz-card__end-text" aria-live="polite"></p><p class="quiz-card__end-verdict"></p>'
            f'<button type="button" class="quiz-card__again">{esc(w["again"])}</button></div>'
            + side +
            f'<div class="quiz-card__strings" hidden>{strings}</div><ol class="quiz-card__bank" hidden>{"".join(items)}</ol>'
            f'<ul class="quiz-card__answers" hidden>{ans}</ul><ul class="quiz-card__facts" hidden>{fct}</ul>'
            f'<ul class="quiz-card__chatter" hidden>{cht}</ul></div>')

def pixel_bagarisa_html(sprite, label='A Bagarisa'):
    """Reusable component: a pixel-art Bagarisa (styles site/css/pixel-bagarisa.css), drawn into pixels at build time
    from 32 x 32 shapes (pixel_sprite_svg(), no image file), after Illustrations/Fauna/Bagarisa.png, for #151.
    `sprite` holds `body`, plus `asleep` and `awake` (eyes, lit tusks) drawn over it. Set data-awake="true" on the
    element to wake it (quiz-card does while it talks). Its root is a <span>, so it can sit inside a button."""
    box = tuple(sprite.get('box', (0, 3, 32, 25)))
    return (f'<span class="pixel-bagarisa" role="img" aria-label="{esc(label)}">'
            + pixel_sprite_svg(sprite['body'] + sprite['asleep'], cls='pixel-bagarisa__asleep', box=box)
            + pixel_sprite_svg(sprite['body'] + sprite['awake'], cls='pixel-bagarisa__awake', box=box) + '</span>')

INSTALL_APP_WORDS = {
    'install': 'Install app',
    'installed': 'You’re using the installed app.',
    'done': 'Installed! Open it from your home screen or app list.',
    'android': 'No install button? Open this page in Chrome (⋮ → Open in Chrome), then ⋮ → Install app.',
    'ios': 'On iPhone or iPad: tap Share, then Add to Home Screen.',
    'other': 'To install it, open this page in Chrome, Edge or Samsung Internet. On iPhone or iPad: Share, then Add to Home Screen.',
}

def install_app_html():
    """Reusable component: the "Install app" button (script site/js/install-app.js, styles site/css/install-app.css),
    ported from Deovandski/Deovandski (InstallApp.astro, #292), for the Settings menu (#144). The button shows only
    when the browser can install the site; otherwise a line says how. Its words are in this markup, so the
    translations cover them. The inline script keeps the browser's install offer even if it fires before the page's
    scripts run."""
    spans = ''.join(f'<span data-k="{k}">{esc(v)}</span>' for k, v in INSTALL_APP_WORDS.items())
    return ('<div class="install-app" data-install-app>'
            f'<span class="install-app__strings" hidden>{spans}</span>'
            '<button type="button" class="install-app__btn" hidden>'
            '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M11 3h2v9.6l3.3-3.3 1.4 1.4L12 16.4l-5.7-5.7 1.4-1.4 3.3 3.3V3Zm-6 15h14v2H5v-2Z"/></svg>'
            f'<span>{esc(INSTALL_APP_WORDS["install"])}</span></button>'
            '<p class="install-app__note" aria-live="polite"></p></div>'
            "<script>if(!window.__installAppPrompt){window.__installAppPrompt={event:null};addEventListener('beforeinstallprompt',function(e){"
            "window.__installAppPrompt.event=e;document.dispatchEvent(new CustomEvent('install-app:ready'));});}</script>")

SHARE_PAGE_WORDS = {
    'share': 'Share this page',
    'copied': 'Link copied. Paste it anywhere.',
    'failed': 'Couldn’t share it here. The address is {url}',
}

def share_page_html(when='always'):
    """Reusable component: a "Share this page" button (script site/js/share-page.js, styles site/css/share-page.css),
    ported from Deovandski/Deovandski (SharePage.astro, #452/#453), for Settings › App (#167). It opens the device's
    share sheet with the page's title and address, or copies the address where there's no share sheet.
    when='installed' keeps it hidden except inside the installed app (it has no address bar). Its words are in this
    markup, so the translations cover them."""
    spans = ''.join(f'<span data-k="{k}">{esc(v)}</span>' for k, v in SHARE_PAGE_WORDS.items())
    return (f'<div class="share-page" data-share-page data-when="{esc(when)}"{" hidden" if when == "installed" else ""}>'
            f'<span class="share-page__strings" hidden data-llms-skip>{spans}</span>'
            '<button type="button" class="share-page__btn">'
            '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M18 16.1c-.8 0-1.5.3-2 .8l-7.1-4.2c.1-.2.1-.5.1-.7s0-.5-.1-.7L16 7.2c.5.5 1.2.8 2 .8 1.7 0 3-1.3 3-3s-1.3-3-3-3-3 1.3-3 3c0 .2 0 .5.1.7L8 9.8C7.5 9.3 6.8 9 6 9c-1.7 0-3 1.3-3 3s1.3 3 3 3c.8 0 1.5-.3 2-.8l7.1 4.2c-.1.2-.1.4-.1.6 0 1.6 1.3 2.9 3 2.9s3-1.3 3-2.9-1.3-2.9-3-2.9Z"/></svg>'
            f'<span>{esc(SHARE_PAGE_WORDS["share"])}</span></button>'
            '<p class="share-page__note" aria-live="polite"></p></div>')

def terminal_screen_html(inner, label='Terminal', title='', duration=1800, wait=False, cls='', attrs=''):
    """Reusable component: an old-school terminal that types its text out (script site/js/terminal-screen.js, styles
    site/css/terminal-screen.css), ported from Deovandski/Deovandski-repo-template (TerminalScreen.astro, template#19).
    `inner` is its lines (each direct child is one line). Always left to right and translate="no": machine output."""
    bar = (f'<div class="terminal__bar" aria-hidden="true" translate="no"><span class="terminal__dots"><i></i><i></i><i></i></span>'
           f'<span class="terminal__title">{esc(title)}</span></div>') if title else ''
    return (f'<div role="region" dir="ltr" class="terminal{" " + cls if cls else ""}" data-terminal data-duration="{duration}"'
            f'{" data-wait" if wait else ""} aria-label="{esc(label)}"{attrs}>{bar}'
            f'<div class="terminal__screen" translate="no" tabindex="0">{inner}<span class="terminal__cursor" aria-hidden="true"></span></div></div>')

# "Stats for nerds" (/debug/, #146): the rows of the terminal. site/js/debug.js fills each [data-v] key; to add a line,
# add a (label, key) row here and set(key, …) in debug.js (build facts go in write_stats()).
DEBUG_SECTIONS = [
    ('CODE', [('Repository', 'repo'), ('Visibility', 'visibility'), ('Build', 'build'), ('Built at', 'builtAt'), ('Branch', 'branch'),
              ('Commit', 'commit'), ('Committed', 'commitDate'), ('Pull request', 'pr'), ('Workflow run', 'run'), ('Tools', 'tools')]),
    ('SITE', [('Address', 'siteUrl'), ('This page', 'path'), ('Pages', 'pages'), ('Deployed', 'deployed'), ('Biggest types', 'types'),
              ('Light novel', 'novel'), ('World Lore', 'lore'), ('Webcomic', 'webcomic'), ('Gallery', 'gallery'), ('Blog', 'blog'),
              ('Vraki typeface', 'vraki'), ('Page language', 'pageLang'), ('Ready langs', 'readyLangs'), ('Settings key', 'storeKey'),
              ('Saved settings', 'saved'), ('Offline worker', 'sw'), ('Saved copies', 'caches'), ('App mode', 'display')]),
    ('RUNTIME', [('Browser', 'browser'), ('Platform', 'platform'), ('CPU threads', 'cpu'), ('Device memory', 'deviceMemory'),
                 ('JS heap', 'heap'), ('Storage', 'storage'), ('Cookies', 'cookies'), ('Local storage', 'local'), ('Session storage', 'session'),
                 ('Screen', 'screen'), ('Viewport', 'viewport'), ('Pixel ratio', 'dpr'), ('Colour scheme', 'scheme'), ('Motion', 'motion'),
                 ('Input', 'input'), ('GPU', 'gpu'), ('WebGPU', 'webgpu'), ('Battery', 'battery'), ('Time zone', 'tz'),
                 ('Languages', 'langs'), ('Local time', 'clock'), ('Uptime', 'uptime'), ('Frame rate', 'fps'), ('User agent', 'ua')]),
    ('NETWORK', [('Status', 'online'), ('Connection', 'connection'), ('Downlink', 'downlink'), ('Round trip', 'rtt'), ('Data saver', 'saveData'),
                 ('Protocol', 'protocol'), ('Served from', 'servedFrom'), ('Server', 'server'), ('CDN node', 'cdn'), ('Cache', 'cdnCache'),
                 ('Ping', 'ping'), ('Secure context', 'secure'), ('Isolated', 'isolated')]),
    ('PERFORMANCE', [('DNS', 'dns'), ('Connect', 'connect'), ('TLS', 'tls'), ('First byte', 'ttfb'), ('Download', 'download'),
                     ('DOM ready', 'domReady'), ('Load', 'load'), ('First paint', 'fcp'), ('Largest paint', 'lcp'), ('Layout shift', 'cls'),
                     ('Page transfer', 'transfer'), ('Resources', 'resources'), ('DOM nodes', 'nodes')]),
]
DEBUG_WORDS = {
    'na': 'n/a', 'local': 'local build', 'public': 'public', 'private': 'private (hidden)', 'online': 'online', 'offline': 'offline',
    'yes': 'yes', 'no': 'no', 'none': 'none', 'network': 'network', 'worker': 'offline worker (saved copy)', 'memcache': 'browser cache',
    'charging': 'charging', 'unplugged': 'on battery', 'standalone': 'installed app', 'tab': 'browser tab',
    'noStats': 'stats.json not found (run python tools/build.py)', 'controlled': 'active, controlling this page',
    'notControlled': 'not controlling this page yet', 'noWorker': 'not supported', 'reduce': 'reduced', 'full': 'full',
    'indexed': 'indexed', 'current': '← this page', 'measuring': 'measuring…',
}

def debug_page():
    """/debug/: "Stats for nerds" (#146), ported from Deovandski/Deovandski-repo-template (src/pages/debug.astro). Settings ›
    DEBUG opens it. A terminal types out what the build (stats.json, write_stats()) and the browser (site/js/debug.js)
    know. Not indexed, and left out of the sitemap, llms.txt, data/pages.json and the Markdown twins. Its title and
    description are translated; the terminal and its words are translate="no" (machine output)."""
    p = Page('/debug/', 'Stats for nerds', 'Debug',
             desc='Build, device, network and translation details for this site, typed out like an old computer terminal.')
    p.noindex = True
    p.body_class = 'page-terminal'
    heading = lambda t: f'== {t} {"=" * max(3, 26 - len(t))}'
    lines = [f'<div class="term-hi">{esc(CFG["short_title"].upper())} DIAGNOSTICS</div>',
             '<div class="term-dim">Memory test <span data-v="memtest">...</span> OK · <span data-v="now">...</span></div>',
             '<div class="term-dim">Click or press any key to skip the typing.</div>']
    for title, rows in DEBUG_SECTIONS:
        lines += ['<div class="term-gap"></div>', f'<div class="term-h">{heading(title)}</div>']
        lines += [f'<div class="term-row" data-row="{k}"><span class="term-k">{esc(label)}</span><span class="term-v" data-v="{k}">...</span></div>'
                  for label, k in rows]
    lines += ['<div class="term-gap"></div>', f'<div class="term-h">{heading("LANGUAGES")}</div>',
              '<div class="term-dim" data-v="i18nSummary">...</div>', '<div data-langs-list hidden></div>',
              '<div class="term-gap"></div>', '<div class="term-hi">READY.</div>']
    words = ''.join(f'<span data-k="{k}">{esc(v)}</span>' for k, v in DEBUG_WORDS.items())
    saves = CFG.get('saves', [])
    if saves:
        lines.insert(len(lines) - 6, '<div class="term-gap"></div>')
        lines.insert(len(lines) - 6, f'<div class="term-h">{heading("SAVES")}</div>')
        for sv in saves:
            lines.insert(len(lines) - 6, f'<div class="term-row" data-row="save"><span class="term-k">{esc(sv["label"])}</span>'
                                         f'<span class="term-v" data-save-key="{esc(sv["key"])}" data-v="save:{esc(sv["key"])}">...</span></div>')
    p.html = ('<h1 class="visually-hidden">Stats for nerds</h1>'
              '<noscript><p class="debug-noscript">Stats for nerds needs JavaScript: the browser fills in every value.</p></noscript>'
              + terminal_screen_html(''.join(lines), label='Stats for nerds', title='stats-for-nerds', wait=True, cls='debug-terminal',
                                     attrs=' data-store="hoow"')
              + f'<div class="debug-words" hidden translate="no">{words}</div>')
    p.extra_css = ['/css/terminal-screen.css']
    p.extra_js = ['/js/terminal-screen.js', '/js/debug.js']
    return p

def write_stats(out, b):
    """stats.json at the site root: facts about this build for the /debug/ page ("Stats for nerds", #146), worked out
    here so the browser never has to. code: which commit and pull request, when, with which tools; site: pages,
    languages, files and size, plus the series' own counts; i18n: how much of each language is translated (the same
    counting as `python tools/i18n.py status`). Commit, branch, pull request and repository are left out when GitHub
    Actions says the repo is private; a local build reads them from git. Ported from Deovandski/Deovandski-repo-template
    (tools/stats.ts)."""
    import datetime, platform, subprocess
    from importlib import metadata
    env = os.environ
    def git(*args):
        try:
            return subprocess.run(['git', *args], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip() or None
        except Exception:
            return None
    def version(pkg):
        try:
            return metadata.version(pkg)
        except Exception:
            return None
    ci = env.get('GITHUB_ACTIONS') == 'true'
    event = {}
    if env.get('GITHUB_EVENT_PATH') and os.path.exists(env['GITHUB_EVENT_PATH']):
        try:
            event = json.load(open(env['GITHUB_EVENT_PATH'], encoding='utf-8'))
        except Exception:
            event = {}
    private = ((event.get('repository') or {}).get('private') is not False) if ci else False  # unknown in CI counts as private
    commit = env.get('GITHUB_SHA') or git('rev-parse', 'HEAD')
    message = (event.get('head_commit') or {}).get('message') or git('log', '-1', '--format=%B')
    subject = message.split('\n')[0] if message else None
    m = re.search(r'Merge pull request #(\d+)', subject or '') or re.search(r'\(#(\d+)\)\s*$', subject or '')
    pr = int(m.group(1)) if m else None
    remote = git('config', '--get', 'remote.origin.url') or ''
    rm = re.search(r'github\.com[/:]([^/]+/[^/.]+?)(\.git)?$', remote)
    repo = env.get('GITHUB_REPOSITORY') or (rm.group(1) if rm else None)
    repo_url = f'{env.get("GITHUB_SERVER_URL", "https://github.com")}/{repo}' if repo else None
    code = {'builtAt': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
            'builtBy': 'GitHub Actions' if ci else 'local build',
            'public': (not private) if ci else None,
            'run': int(env['GITHUB_RUN_NUMBER']) if ci and env.get('GITHUB_RUN_NUMBER', '').isdigit() else None,
            'runUrl': f'{repo_url}/actions/runs/{env["GITHUB_RUN_ID"]}' if ci and not private and repo_url and env.get('GITHUB_RUN_ID') else None,
            'tools': {'python': platform.python_version(), 'markdown-it-py': version('markdown-it-py'), 'pillow': version('pillow'),
                      'lxml': version('lxml')}}
    if not private:
        code.update({'repo': repo, 'repoUrl': repo_url, 'branch': env.get('GITHUB_REF_NAME') or git('rev-parse', '--abbrev-ref', 'HEAD'),
                     'commit': commit, 'commitUrl': f'{repo_url}/commit/{commit}' if repo_url and commit else None,
                     'commitDate': (event.get('head_commit') or {}).get('timestamp') or git('log', '-1', '--format=%cI'),
                     'commitSubject': subject, 'pr': pr, 'prUrl': f'{repo_url}/pull/{pr}' if repo_url and pr else None})
    try:
        langs = i18n.language_stats(CFG)
    except SystemExit:
        langs = {'english': {'pages': 0, 'segments': 0, 'words': 0}, 'indexCoverage': i18n.INDEX_COVERAGE, 'languages': []}
    files = size = 0
    by_type = {}
    for d, _, fs in os.walk(out):
        for f in fs:
            n = os.path.getsize(os.path.join(d, f))
            files += 1; size += n
            ext = os.path.splitext(f)[1].lstrip('.').lower() or '(none)'
            t = by_type.setdefault(ext, {'files': 0, 'bytes': 0})
            t['files'] += 1; t['bytes'] += n
    sw = os.path.join(out, 'sw.js')
    swm = re.search(r"const VERSION = '([^']+)'", open(sw, encoding='utf-8').read()) if os.path.exists(sw) else None
    pages = [p for p in b.pages if listed(p)]
    novel = [p for p in pages if p.section == 'Light Novel' and re.search(r'/novel/vol-\d+/(prologue|chapter-\d+|epilogue)/$', p.url)]
    gallery = next((p for p in pages if p.url == '/gallery/'), None)
    blog = next((p for p in pages if p.url == '/blog/'), None)
    font = os.path.join(out, 'fonts', 'vraki.woff2')
    extras = {'chapters': len(novel), 'volumes': len({re.search(r'/vol-(\d+)/', p.url).group(1) for p in novel}),
              'loreTopics': len(CFG['topics']), 'glossary': len(b.glossary),
              'webcomic': sum(1 for p in pages if p.section == 'Webcomic' and re.search(r'/webcomic/vol-\d+/', p.url)),
              'gallery': gallery.html.count('class="img-link"') if gallery else 0,
              'blogPhotos': blog.html.count('data-gallery="blog"') if blog else 0,
              'vraki': {'file': 'vraki.woff2', 'bytes': os.path.getsize(font)} if os.path.exists(font) else None}
    site = {'url': CFG['base_url'] + '/', 'pages': langs['english']['pages'], 'languages': len(langs['languages']) + 1,
            'files': files + 1, 'bytes': size, 'byType': dict(sorted(by_type.items(), key=lambda kv: -kv[1]['bytes'])),
            'serviceWorker': swm.group(1) if swm else None, 'extras': extras}
    open(os.path.join(out, 'stats.json'), 'w', encoding='utf-8').write(json.dumps({'code': code, 'site': site, 'i18n': langs}, ensure_ascii=False, indent=1) + '\n')
    print(f'stats.json: {code["builtBy"]}' + (f' @ {code["commit"][:7]}' if code.get('commit') else '') + (f' (PR #{pr})' if pr else '')
          + f' · {files} files, {size / 1048576:.1f} MB')

def pixel_loader_html(text, label='Loading', shapes=None, image=None, spin=False, outline='#111'):
    """Reusable component: a full-screen loading cover with a picture under a speech bubble (script
    site/js/pixel-loader.js, styles site/css/pixel-loader.css), ported from Deovandski/Deovandski (PixelLoader.astro,
    #337), for #149. The picture is either `image` (a URL, shown as <img class="pixel-loader__logo">; `spin` turns it
    round slowly, like the Forway emblem here) or a pixel-art sprite from 32 x 32 `shapes` (ellipse, rect, poly, px,
    each with a colour `c`; later ones paint over earlier ones), drawn into pixels here with PixelPet's black outline,
    one <rect> per run of same-colour pixels. The bubble text and the label are in the markup, so the translations
    reach them."""
    if image:
        pic = (f'<img class="pixel-loader__logo{" is-spinning" if spin else ""}" src="{esc(image)}" alt="" '
               'width="128" height="128" decoding="async">')
    else:
        pic = pixel_sprite_svg(shapes, outline)
    return (f'<div class="pixel-loader" role="status" aria-label="{esc(label)}" data-pixel-loader>'
            '<div class="pixel-loader__stage">'
            f'<p class="pixel-loader__bubble"><span class="pixel-loader__text">{esc(text)}</span>'
            '<span class="pixel-loader__dots" aria-hidden="true"><i>.</i><i>.</i><i>.</i></span></p>'
            + pic + '<span class="pixel-loader__shadow" aria-hidden="true"></span></div></div>'
            f'<script src="{asset("/js/pixel-loader.js")}"></script>'
            '<noscript><style>[data-pixel-loader]{display:none!important}</style></noscript>')

def pixel_sprite_svg(shapes, outline='#111', cls='pixel-loader__sprite', box=None):
    """A pixel-art sprite: 32 x 32 shapes drawn into pixels as an <svg> (used by pixel_loader_html() and
    pixel_bagarisa_html()). The view is cropped to the drawing, or set to `box` (x, y, w, h) so several layers line up."""
    g = [[None] * 32 for _ in range(32)]
    def put(x, y, c):
        if 0 <= x < 32 and 0 <= y < 32:
            g[y][x] = c
    def in_poly(x, y, pts):
        inside, j = False, len(pts) - 1
        for i in range(len(pts)):
            (xi, yi), (xj, yj) = pts[i], pts[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                inside = not inside
            j = i
        return inside
    for sh in shapes:
        t, c = sh['t'], sh['c']
        if t == 'rect':
            for y in range(sh['y'], sh['y'] + sh['h']):
                for x in range(sh['x'], sh['x'] + sh['w']):
                    put(x, y, c)
        elif t == 'px':
            for x, y in sh['pts']:
                put(x, y, c)
        elif t == 'ellipse':
            for y in range(32):
                for x in range(32):
                    if ((x - sh['cx']) / (sh['rx'] + 0.5)) ** 2 + ((y - sh['cy']) / (sh['ry'] + 0.5)) ** 2 <= 1:
                        put(x, y, c)
        elif t == 'poly':
            for y in range(32):
                for x in range(32):
                    if in_poly(x + 0.5, y + 0.5, sh['pts']):
                        put(x, y, c)
    grid = [row[:] for row in g]
    if outline != 'none':
        for y in range(32):
            for x in range(32):
                if g[y][x]:
                    continue
                near = [g[y - 1][x] if y > 0 else None, g[y + 1][x] if y < 31 else None,
                        g[y][x - 1] if x > 0 else None, g[y][x + 1] if x < 31 else None]
                if any(near):
                    grid[y][x] = outline
    runs, minx, maxx, miny, maxy = [], 32, 0, 32, 0
    for y, row in enumerate(grid):
        x = 0
        while x < 32:
            c = row[x]
            if not c:
                x += 1
                continue
            w = 1
            while x + w < 32 and row[x + w] == c:
                w += 1
            runs.append(f'<rect x="{x}" y="{y}" width="{w}" height="1" fill="{c}"/>')
            minx, maxx, miny, maxy = min(minx, x), max(maxx, x + w), min(miny, y), max(maxy, y + 1)
            x += w
    vw, vh = max(1, maxx - minx), max(1, maxy - miny)
    if box:
        minx, miny, vw, vh = box
    return (f'<svg class="{cls}" viewBox="{minx} {miny} {vw} {vh}" width="{vw}" height="{vh}" shape-rendering="crispEdges" aria-hidden="true">'
            + ''.join(runs) + '</svg>')

def photo_viewer_html():
    """Reusable component: the photo viewer every picture opens in (script site/js/photo-viewer.js, styles
    site/css/photo-viewer.css). One per page, written into the page shell. Its words ("Enlarge", Close,
    Previous/Next photo) are in this markup so the translations cover them."""
    return ('<dialog id="photo-viewer" class="photo-viewer keep-latin" aria-label="Photo">'
            '<span class="pv-enlarge" hidden>Enlarge</span>'
            '<button type="button" class="pv-close" aria-label="Close">×</button>'
            '<button type="button" class="pv-prev" aria-label="Previous photo" hidden>‹</button>'
            '<figure class="pv-fig"><img alt=""><figcaption class="pv-cap"><span class="pv-text"></span><time class="pv-date" hidden></time></figcaption></figure>'
            '<button type="button" class="pv-next" aria-label="Next photo" hidden>›</button>'
            '</dialog>')


def video_figure(url, caption):
    """Reusable component: a captioned video player (styles in site/css/video.css).

    Usage: video_figure('/media/abc.mp4', 'Feeding energy') -> <figure class="hv-video">...</figure>
    In Legacy or content markdown, write ![caption](path/to/clip.mp4) and the renderer calls this.
    Options: url (the video file), caption (shown under the player and used as its accessible name).
    It never autoplays, shows the browser's own keyboard-friendly controls, loads only the first frame
    until played (preload="metadata"), and offers a download link where video can't play."""
    c = esc(caption)
    return (f'<figure class="hv-video"><video controls preload="metadata" playsinline aria-label="{c}" src="{esc(url)}">'
            f'<a href="{esc(url)}">{c} (video)</a></video><figcaption>{c}</figcaption></figure>')

def default_alt(src):
    stem = os.path.splitext(os.path.basename(src))[0]
    folder = os.path.basename(os.path.dirname(src))
    return f'{stem} ({folder} illustration)'

# --------------------------------------------------------------------------- Legacy parsing

def split_refs(text):
    refs = {}
    def grab(m):
        refs[m.group(1)] = m.group(2)
        return ''
    text = re.sub(r'^\[(image\d+)\]:\s*<(data:image/[^>]+)>\s*$', grab, text, flags=re.M)
    return text, refs

def parse_lore(path):
    """Split a Behind The Scenes lore file into intro, categories and entries."""
    text, refs = split_refs(read_legacy(path))
    blocks, cur = [], {'kind': 'intro', 'title': '', 'lines': []}
    blocks.append(cur)
    for line in text.split('\n'):
        m = re.match(r'^# (.*)$', line)
        if not m:
            cur['lines'].append(line)
            continue
        raw = m.group(1).strip()
        imgs = re.findall(r'!\[[^\]]*\]\[[^\]]*\]|!\[[^\]]*\]\([^)]*\)', raw)
        title = clean_heading(raw)
        if not title:
            if imgs:
                cur['lines'].extend(['', *imgs, ''])
            continue
        kind = 'category' if is_category(raw) else 'entry'
        cur = {'kind': kind, 'title': category_name(raw) if kind == 'category' else title, 'lines': list(imgs)}
        blocks.append(cur)
    for b in blocks:
        b['body'] = '\n'.join(b['lines']).strip('\n')
        del b['lines']
    return blocks, refs

ABRIDGED = os.path.join(CONTENT, 'bts')   # abridged Behind The Scenes text (issue #103)

def load_abridged(src):
    """The abridged version of a Behind The Scenes doc, if there is one: {norm(entry title): Markdown}.
    content/bts/<same path as under Legacy/Behind The Scenes>, with one "# <entry title>" per abridged entry
    ("# <category> › <entry title>" when the same title appears under two categories).
    "# _intro" replaces the doc's intro (empty hides it). Entries not listed fall back to the raw Legacy text."""
    path = os.path.join(ABRIDGED, src)
    if not os.path.exists(path):
        return {}
    text = open(path, encoding='utf-8').read()
    text = re.sub(r'^---\n.*?\n---\n', '', text, count=1, flags=re.S)   # front matter: notes for editors
    out, cur = {}, None
    for line in text.split('\n'):
        m = re.match(r'^# (.+?)\s*$', line)
        if m:
            h = m.group(1)
            # "# <category> › <entry>" scopes an entry whose title repeats under another category
            cur = '_intro' if h == '_intro' else '/'.join(norm(x) for x in h.split(' › ', 1))
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return {k: '\n'.join(v).strip('\n') for k, v in out.items()}

ABRIDGED_NOTE = ('<p class="abridged-note">Abridged from the author\'s original notes with the help of AI: his ramblings and '
                 'brain dumps rewritten into a more readable form. The original notes are below, and kept in the repository.</p>')

WD_RE = re.compile(r'^(\s*)[*-] \*\*(?:Website Description|Web Description)\*\*\s*$', re.I)

def extract_website_description(body):
    lines = body.split('\n')
    out, keep, i = [], [], 0
    while i < len(lines):
        m = WD_RE.match(lines[i])
        if m:
            ind = len(m.group(1).expandtabs(4))
            i += 1
            while i < len(lines) and (not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip()) > ind):
                s = lines[i].strip()
                if s:
                    out.append(re.sub(r'^[*-]\s+', '', s))
                i += 1
            continue
        keep.append(lines[i])
        i += 1
    wd = '\n\n'.join(out).strip()
    if re.sub(r'[^a-z]', '', wd.lower()) in ('', 'none', 'tbd', 'na', 'todo'):
        wd = ''
    return wd, '\n'.join(keep).strip('\n')

def parse_public(name):
    path = os.path.join(PUB, name)
    text = read_legacy(path)
    meta = {}
    m = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    if m:
        for line in m.group(1).split('\n'):
            k, _, v = line.partition(':')
            meta[k.strip()] = v.strip().strip('"')
        text = text[m.end():]
    text = re.sub(r'^# .*\n', '', text.lstrip(), count=1)
    sections, cur = [], {'heading': '', 'lines': []}
    sections.append(cur)
    for line in text.split('\n'):
        m = re.match(r'^#{1,3} (.*)$', line)
        if m and clean_heading(m.group(1)):
            cur = {'heading': clean_heading(m.group(1)), 'lines': []}
            sections.append(cur)
        else:
            cur['lines'].append(line)
    for s in sections:
        s['md'] = '\n'.join(s['lines']).strip()
        s['page'] = meta.get('title', name)
        s['file'] = name
        del s['lines']
    intro = sections.pop(0)
    return meta, intro, [s for s in sections if s['md'] or s['heading']]

def strip_images(md):
    return re.sub(r'!\[[^\]]*\]\([^)]*\)\s*', '', md).strip()

def first_image(md):
    m = re.search(r'!\[[^\]]*\]\(([^)]+)\)', md)
    return m.group(1) if m else None

# --------------------------------------------------------------------------- art index

class Art:
    def __init__(self):
        self.files = []
        root = os.path.join(BTS, 'Illustrations')
        for d, _, fs in os.walk(root):
            for f in fs:
                if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                    self.files.append(os.path.join(d, f))
        self.files.sort()

    def find(self, name, folders):
        best, score = None, 0
        dirs = [os.path.join(BTS, f) for f in folders]
        for p in self.files:
            if dirs and not any(p.startswith(d + os.sep) for d in dirs):
                continue
            stem = os.path.splitext(os.path.basename(p))[0]
            stem = re.sub(r'^(Insignia \d+ )', '', stem)
            s = name_score(name, stem)
            if s > score:
                best, score = p, s
        return best if score >= 0.86 else None

# --------------------------------------------------------------------------- page model

class Page:
    def __init__(self, url, title, section, layer='public', desc=''):
        self.url, self.title, self.section, self.layer, self.desc = url, title, section, layer, desc
        self.html = ''          # main content html
        self.md_public = ''     # markdown twin, public part
        self.md_bts = ''        # markdown twin, behind the scenes part
        self.toc = []           # (anchor, title, layer)
        self.sources = []       # Legacy paths
        self.search = []        # dicts for the search index
        self.jsonld = None
        self.prev = self.next = None
        self.noindex = False    # kept out of search engines, the sitemap, llms.txt and the Markdown twins (/debug/)
        self.body_class = ''

LINK_PREVIEW = '/media/link-preview.jpg'
LINK_PREVIEW_SIZE = (1200, 630)


def link_preview_tags():
    """#513: the shared link's picture (og:image, with its size and alt text) and a large Twitter/X card. Every page gets
    the same picture, from "link_preview" in content/site.json; tools/i18n.py translates the alt text and points
    og:url at the translated page, like its canonical link."""
    lp = CFG.get('link_preview')
    if not lp:
        return ''
    w, h = LINK_PREVIEW_SIZE
    alt = esc(lp.get('alt', ''))
    return (f'<meta property="og:image" content="{CFG["base_url"]}{LINK_PREVIEW}">'
            f'<meta property="og:image:type" content="image/jpeg">'
            f'<meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{h}">'
            f'<meta property="og:image:alt" content="{alt}">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image:alt" content="{alt}">')


def write_link_preview(out):
    """#513: /media/link-preview.jpg, 1200 x 630 and under 300 KB: "picture" scaled to cover the frame (centred), with
    "emblem" and a soft shadow in the bottom-right corner. Made at every build from Legacy, so a new pick is one line
    in content/site.json."""
    lp = CFG.get('link_preview')
    if not lp:
        return
    W, H = LINK_PREVIEW_SIZE
    pic = Image.open(os.path.join(ROOT, lp['picture'])).convert('RGB')
    k = max(W / pic.width, H / pic.height)
    pic = pic.resize((round(pic.width * k), round(pic.height * k)), Image.LANCZOS)
    x0, y0 = (pic.width - W) // 2, (pic.height - H) // 2
    img = pic.crop((x0, y0, x0 + W, y0 + H)).convert('RGBA')
    if lp.get('emblem'):
        size = 190
        em = Image.open(os.path.join(ROOT, lp['emblem'])).convert('RGBA').resize((size, size), Image.LANCZOS)
        x, y = W - size - 26, H - size - 22
        shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        dark = Image.new('RGBA', (size, size), (0, 0, 0, 255))
        dark.putalpha(em.split()[3].point(lambda v: int(v * 0.55)))
        shadow.paste(dark, (x + 4, y + 6), dark)
        img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(8)))
        img.alpha_composite(em, (x, y))
    path = os.path.join(out, LINK_PREVIEW.lstrip('/'))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.convert('RGB').save(path, 'JPEG', quality=82, optimize=True, progressive=True)


def listed(p):
    """Pages that search engines, the sitemap, llms.txt, data/pages.json and the Markdown twins list: not the 404 page
    (or other .html files) and not noindex pages like /debug/ ("Stats for nerds", #146)."""
    return not p.url.endswith('.html') and not p.noindex

# --------------------------------------------------------------------------- builders

class Builder:
    def __init__(self, out, cache, images=True):
        self.out = out
        self.media = Media(out, cache, images)
        self.r = Renderer(self.media)
        self.art = Art()
        self.pages = []
        self.glossary = []
        self.families = None   # content/families.json, once the Characters page is built (#235)
        self.used_art = set()
        self.entry_info = {}  # (topic slug, entry title) -> {'anchor', 'img'}: lore entries other pages point at (Minari, #131)
        self.chapter_art = []  # the novel's subchapter illustrations, for What in the World Is That? (#151)

    # ---- helpers
    def add(self, page):
        # make repeated anchors unique (two blog sections can share a heading)
        seen = {}
        toc = []
        for anchor, title, layer, kind in page.toc:
            n = seen.get(anchor, 0)
            seen[anchor] = n + 1
            if n:
                new_anchor = f'{anchor}-{n + 1}'
                page.html = _renumber(page.html, anchor, n, new_anchor)
                anchor = new_anchor
            toc.append((anchor, title, layer, kind))
        page.toc = toc
        self.pages.append(page)
        return page

    def figure(self, info, caption=None):
        if not info:
            return ''
        alt = ALT.get(info['src'], {}).get('alt') or default_alt(info['src'])
        w = f' width="{info["w"]}" height="{info["h"]}"' if info.get('w') else ''
        cap = f'<figcaption>{esc(caption)}</figcaption>' if caption else ''
        return (f'<figure class="art"><a class="img-link" href="{info["url"]}" data-full="{info["url"]}">'
                f'<img src="{info["thumb"]}" alt="{esc(alt)}" loading="lazy"{w}></a>{cap}</figure>')

    def abridged_block(self, abridged_md, raw_md, refs, origin, ids=None):
        """Abridged Behind The Scenes text (issue #103), the AI note, and the raw notes behind a toggle (kept in English)."""
        html_out = self.md_bts_block(abridged_md, refs, origin, ids=ids) + ABRIDGED_NOTE
        if raw_md.strip():   # a section heading with no raw notes of its own has nothing to show
            raw_html = self.md_bts_block(raw_md, refs, origin)
            # only the raw notes stay in English (left to right, also inside Arabic); the toggle's label is translated (#142)
            html_out += f'<details class="raw-notes"><summary>Show the original notes</summary><div class="raw-notes-body" translate="no" lang="en" dir="ltr">{raw_html}</div></details>'
        return html_out

    def md_bts_block(self, md, refs, origin, ids=None):
        return self.r.render(fix_typos(md, origin), base=os.path.join(ROOT, os.path.dirname(origin)), origin=origin, refs=refs, ids=ids)

    def story_notes_abridged(self, path, src, abridged):
        """A story-notes page with its abridged text (issue #103): each book (category) and chapter (entry)
        becomes its own section, abridged where content/bts has it, with the raw notes behind a toggle."""
        blocks, refs = parse_lore(path)
        origin = rel(path)
        # the notes open with a "# SPOILER WARNING!" heading: that's the doc's intro, not a chapter
        if len(blocks) > 1 and not blocks[0]['body'].strip() and blocks[1]['kind'] == 'entry' \
                and blocks[1]['title'].lower().startswith('spoiler warning'):
            blocks[0]['body'] = f"**{blocks[1]['title']}**\n\n{blocks[1]['body']}"
            del blocks[1]
        out, category, used = [], None, set()
        for b in blocks:
            if b['kind'] == 'intro':
                ab = abridged.get('_intro')
            elif b['kind'] == 'entry' and category and f"{norm(category['title'])}/{norm(b['title'])}" in abridged:
                ab = abridged[f"{norm(category['title'])}/{norm(b['title'])}"]
            else:
                ab = abridged.get(norm(b['title']))
            used.update(k for k, v in abridged.items() if v is ab)
            if b['kind'] == 'category':
                category = b
                anchor = 'cat-' + slugify(b['title'])
                out.append(f'<h2 class="category" id="{anchor}">{esc(b["title"])}</h2>')
            elif b['kind'] == 'entry':
                anchor = slugify(f"{category['title']} {b['title']}" if category else b['title'])
                out.append(f'<h3 id="{anchor}">{esc(b["title"])}</h3>')
            if ab is not None:
                out.append(self.abridged_block(ab, b['body'], refs, origin))
            elif b['body'].strip():
                out.append(self.md_bts_block(b['body'], refs, origin))
        for k in abridged.keys() - used:
            print(f'warning: abridged section "{k}" in content/bts/{src} matches no book or chapter', file=sys.stderr)
        return '\n'.join(out)

    # ---- lore topics
    def family_source_link(self, key, path):
        """(label, href) for a source a family tie cites: the novel's page for a published volume, else the file."""
        for i, v in enumerate(CFG['volumes']):
            if path.endswith(v['source']):
                return f'Vol {i + 1}', f'/novel/{v["slug"]}/'
        label = {'public': 'public text', 'lore': 'notes', 'qa': "author's ruling", 'draft3': "author's ruling"}.get(key, 'source')
        return label, gh_link(os.path.join(ROOT, path))

    def build_topic(self, t):
        url = f'/lore/{t["slug"]}/'
        page = Page(url, t['title'], 'World Lore')
        public_sections, public_intros = [], []
        for name in t['public']:
            meta, intro, secs = parse_public(name)
            page.sources.append(rel(os.path.join(PUB, name)))
            if intro['md']:
                public_intros.append(intro)
            skip = {norm(x) for x in t.get('exclude_public', [])}
            public_sections.extend(x for x in secs if norm(x['heading']) not in skip)
        entries, intro_bts, refs_all = [], [], {}
        for src in t['bts']:
            path = os.path.join(BTS, src)
            page.sources.append(rel(path))
            blocks, refs = parse_lore(path)
            origin = rel(path)
            abridged = load_abridged(src)
            category, used = None, set()
            for b in blocks:
                b['origin'], b['refs'] = origin, refs
                if b['kind'] == 'intro':
                    b['abridged'] = abridged.get('_intro')
                elif b['kind'] == 'entry' and category and f"{norm(category['title'])}/{norm(b['title'])}" in abridged:
                    b['abridged'] = abridged[f"{norm(category['title'])}/{norm(b['title'])}"]
                else:
                    b['abridged'] = abridged.get(norm(b['title']))
                used.update(k for k, v in abridged.items() if v is b['abridged'])
                if b['kind'] == 'intro':
                    if b['abridged'] is not None:
                        b['body'] = b['abridged']   # the intro is replaced outright (often a note to self)
                    if b['body'].strip():
                        intro_bts.append(b)
                elif b['kind'] == 'category':
                    category = b
                    b['entries'] = []
                    entries.append(b)
                else:
                    b['category'] = category
                    if category:
                        category['entries'].append(b)
                    else:
                        entries.append(b)
            for k in abridged.keys() - used:   # a heading in content/bts that matches no category or entry
                print(f'warning: abridged section "{k}" in content/bts/{src} matches no category or entry', file=sys.stderr)
        # A to Z within each category (author's rule, see CLAUDE.md). Notes about the docs themselves
        # (Documentation Notation, Distance Cost Tier, Food Chains, Isekai History) stay first. Topics whose order means
        # something (a timeline, tiers, colour order) set "order": "source" in content/site.json.
        if t.get('order') != 'source':
            pinned = lambda b: b['title'].lower() in PINNED_FIRST
            def az(lst):
                return [b for b in lst if pinned(b)] + sorted((b for b in lst if not pinned(b)), key=lambda b: alpha_key(b['title']))
            for b in entries:
                if b['kind'] == 'category':
                    b['entries'] = az(b['entries'])
            # top-level entries sort among themselves; categories keep their place in the doc
            loose = az([b for b in entries if b['kind'] != 'category' or not b['entries']])
            it = iter(loose)
            entries = [next(it) if (b['kind'] != 'category' or not b['entries']) else b for b in entries]
        # flatten: categories without entries act as entries themselves
        flat = []
        for b in entries:
            if b['kind'] == 'category' and b['entries']:
                flat.append(('cat', b))
                for e in b['entries']:
                    flat.append(('entry', e))
            elif b['kind'] == 'category':
                flat.append(('entry', b))
            else:
                flat.append(('entry', b))
        meta_cats = ('documentation notation', 'distance cost tier', 'food chains')
        # match public sections to entries
        used = set()
        ents = [b for k, b in flat if k == 'entry']
        for e in ents:
            e['public_secs'] = []
        for i, s in enumerate(public_sections):
            best, score = None, 0
            for e in ents:
                sc = name_score(s['heading'], e['title'])
                if sc > score:
                    best, score = e, sc
            if best and score >= 0.84:
                best['public_secs'].append(s)
                used.add(i)
        # whole blog pages that match an entry (e.g. "Kingdom - Gandew" -> Gandew)
        for e in ents:
            for i, s in enumerate(public_sections):
                if i in used:
                    continue
                pt = re.sub(r'^(Kingdom|City|Science)\s*-\s*', '', s['page'])
                if name_score(pt, e['title']) >= 0.9:
                    e['public_secs'].append(s)
                    used.add(i)
        leftovers = [s for i, s in enumerate(public_sections) if i not in used]
        if t.get('order') != 'source':  # blog sections with no matching doc entry: A to Z among themselves
            leftovers.sort(key=lambda s_: alpha_key(s_['heading'] or s_['page']))

        body = []
        fam = None
        if t.get('families'):   # family ties, badge names and family trees (#235), from content/families.json
            people = [e for e in ents if e['title'].lower() not in PINNED_FIRST]   # not Documentation Notation
            fam = families.Families(ROOT, os.path.join(CONTENT, t['families']), [e['title'] for e in people],
                                    [extract_website_description(e['body'])[0] for e in people], read=read_legacy)
            self.families = fam
            page.extra_css = getattr(page, 'extra_css', []) + ['/css/family-tree.css']
        # intro
        intro_html_pub = ''.join(self.r.render(fix_typos(s['md'], s['file']), base=PUB, origin=s['file']) for s in public_intros)
        summ = SUMMARIES.get(t['slug'])
        if not intro_html_pub and summ:
            intro_html_pub = (self.r.render(summ['md']) + '<p class="src">Summary written by AI from the author\'s notes ('
                              + ', '.join(f'<a href="{GH_BLOB}{quote(x)}">{esc(x.split("/")[-1])}</a>' for x in summ['sources'])
                              + '). <a href="/about/ai-disclosure/">AI disclosure</a></p>')
            public_intros.append({'md': summ['md'] + '\n\n*(Summary written by AI from the author\'s notes.)*', 'file': 'content/summaries.json'})
        if intro_html_pub:
            body.append(f'<div class="layer public intro">{intro_html_pub}</div>')
            page.md_public += '\n\n'.join(strip_images(s['md']) for s in public_intros) + '\n\n'
        for b in intro_bts:
            body.append(f'<div class="layer bts intro"><p class="bts-label">Behind the Scenes · notes</p>{self.md_bts_block(b["body"], b["refs"], b["origin"])}</div>')
            page.md_bts += b['body'] + '\n\n'
        if fam:
            body.append(f'<div class="layer public names-note" id="how-names-work">{self.r.render(fam.note_md())}</div>')
            page.toc.append(('how-names-work', fam.words['how_names'], 'both', 'entry'))
            page.md_public += f'## {fam.words["how_names"]}\n\n{fam.note_md()}\n\n'
            page.md_bts += f'## {fam.words["how_names"]}\n\n{fam.note_md()}\n\n'
            page.md_bts += f'## {fam.words["for_ai"]}\n\n' + '\n'.join(fam.for_ai()) + '\n\n'
            page.md_public += f'## {fam.words["for_ai"]}\n\n' + '\n'.join(fam.for_ai()) + '\n\n'
            anchor_of = lambda name: slugify(name)
            body.append(f'<section class="layer bts family-trees" id="family-trees"><h2>{esc(fam.words["trees"])}</h2>'
                        f'<p class="bts-label">Behind the Scenes · from content/families.json</p>'
                        f'<p>{esc(fam.words["trees_intro"])}</p>{fam.trees_html(anchor_of)}</section>')
            page.toc.append(('family-trees', fam.words['trees'], 'bts', 'entry'))
        hidden_count = 0
        for kind, b in flat:
            if kind == 'cat':
                is_meta = b['title'].lower() in meta_cats
                cls = 'bts' if is_meta or not any(e['public_secs'] or extract_website_description(e['body'])[0] for e in b['entries']) else 'both'
                anchor = 'cat-' + slugify(b['title'])
                body.append(f'<h2 class="category layer {cls}" id="{anchor}">{esc(b["title"])}</h2>')
                page.toc.append((anchor, b['title'], cls, 'cat'))
                if b['body'].strip() or b.get('abridged'):
                    notes = (self.abridged_block(b['abridged'], b['body'], b['refs'], b['origin']) if b.get('abridged')
                             else self.md_bts_block(b["body"], b["refs"], b["origin"]))
                    body.append(f'<div class="layer bts cat-notes">{notes}</div>')
                    page.md_bts += f'## {b["title"]}\n\n{b["body"]}\n\n'
                else:
                    page.md_bts += f'## {b["title"]}\n\n'
                if cls != 'bts':
                    page.md_public += f'## {b["title"]}\n\n'
                continue
            e = b
            is_meta = e['title'].lower() in meta_cats
            wd, rest = extract_website_description(e['body'])
            secs = e['public_secs']
            pub_render = '\n\n'.join((f'#### {x["heading"]}\n\n' if len(secs) > 1 and x['heading'] and norm(x['heading']) != norm(e['title']) else '') + x['md'] for x in secs)
            pub_md = strip_images(pub_render) or wd
            if not secs:
                pub_render = wd
            pub_src = ', '.join(sorted({s['file'] for s in e['public_secs']})) or ('Website Description in ' + e['origin'] if wd else '')
            img_src = None
            for s in e['public_secs']:
                fi = first_image(s['md'])
                if fi and not fi.startswith('http'):
                    img_src = self.r.resolve(fi, {'base': PUB})
                    # the first picture becomes the entry's figure; the rest stay in the text
                    pub_render = re.sub(r'!\[[^\]]*\]\(' + re.escape(fi) + r'\)\s*', '', pub_render, count=1)
                    break
            if not img_src and e['title'] in t.get('entry_image', {}):
                # the author's pick for this entry's picture (the name match can't know the King is Itagiba)
                img_src = self.media.file(os.path.join(BTS, t['entry_image'][e['title']]))
            if not img_src:
                p = self.art.find(e['title'], t.get('art', []))
                if p:
                    img_src = self.media.file(p)
            if img_src:
                self.used_art.add(img_src['src'])
            anchor = slugify(e['title'])
            layer = 'both' if pub_md and not is_meta else 'bts'
            self.entry_info[(t['slug'], e['title'])] = {'anchor': anchor, 'img': img_src,
                                                     'fact': first_sentences(re.sub(r'^\s*#[^\n]*\n', '', pub_md), 220) if layer == 'both' else ''}
            if layer == 'bts':
                hidden_count += 1
            page.toc.append((anchor, e['title'], layer, 'entry'))
            h = [f'<section class="entry layer {layer}" id="{anchor}">', f'<h3>{esc(e["title"])}</h3>']
            if fam and e['title'] in fam.badges:
                h.append(fam.entry_html(e['title'], slugify, self.family_source_link))
            fig = self.figure(img_src)
            ids = {'prefix': anchor, 'used': set()}
            pub_html = bts_html = ''
            if pub_md:
                pub_html = self.r.render(pub_render, base=PUB, ids=ids)
                h.append(f'<div class="layer public">{fig}{pub_html}'
                         f'<p class="src src-pub">Public text: {esc(pub_src)}</p></div>')
            if rest.strip() or wd:
                bts_md = rest if pub_md == wd else e['body']
                if e.get('abridged'):
                    bts_html = self.abridged_block(e['abridged'], bts_md, e["refs"], e["origin"], ids=ids)
                else:
                    bts_html = self.md_bts_block(bts_md, e["refs"], e["origin"], ids=ids)
                if t.get('glyph_tables'):
                    bts_html = glyph_grids(bts_html, e['title'])
                if e['title'] == t.get('scribe_in'):
                    bts_html = scribe_html() + bts_html
                for ap in t.get('entry_art', {}).get(e['title'], []):
                    info = self.media.file(os.path.join(BTS, ap))
                    if info:
                        self.used_art.add(info['src'])
                        bts_html += self.figure(info, os.path.splitext(os.path.basename(ap))[0]).replace('<figure class="art">', '<figure class="art wide">')
                label = 'Behind the Scenes · notes, abridged' if e.get('abridged') else 'Behind the Scenes · full notes'
                h.append(f'<div class="layer bts">{"" if pub_md else fig}<p class="bts-label">{label}</p>'
                         f'{bts_html}'
                         f'<p class="src">Source: <a href="{gh_link(os.path.join(ROOT, e["origin"]))}">{esc(e["origin"])}</a></p></div>')
            play = playground_game(url + '#' + anchor)
            if play:  # the game on the Playground that plays this entry (#128)
                h.append(f'<p class="play-link"><a href="/playground/#{play["id"]}">▶ Play {esc(play["title"])} on the Playground</a></p>')
            h.append('</section>')
            body.append(badge_maker.with_link('\n'.join(h), url))  # make your own, under the text about badges
            kin_pub = fam.entry_md(e['title'], True) if fam and e['title'] in fam.badges else ''
            kin_bts = fam.entry_md(e['title'], False) if fam and e['title'] in fam.badges else ''
            if pub_md:
                page.md_public += f'### {e["title"]}\n\n{kin_pub}{pub_md}\n\n'
            page.md_bts += f'### {e["title"]}\n\n{kin_bts}{e["body"]}\n\n'
            gl_desc = (first_sentences(prose_only(pub_md)) if pub_md   # public text, in the author's words
                       else first_sentences(bullets_as_sentences(prose_only(e.get('abridged') or rest))))   # else the abridged BTS text (#103)
            if not is_meta:
                self.glossary.append({'term': e['title'], 'topic': t['title'], 'url': url + '#' + anchor,
                                      'public': bool(pub_md), 'desc': gl_desc,
                                      'category': (e.get('category') or {}).get('title', ''),
                                      **(fam.glossary_fields(e['title']) if fam and e['title'] in fam.badges else {})})
            page.search.append({'t': e['title'], 'u': url + '#' + anchor, 's': t['title'],
                                'x': first_sentences(pub_md or '', 300), 'xb': first_sentences(e.get('abridged') or e['body'], 400),
                                'b': layer == 'bts'})
            section = t['title'] if norm(e['title']) == norm(t['title']) else f'{t["title"]} · {e["title"]}'
            page.search.extend(sub_heading_search(pub_html, bts_html, url, section,
                                                  e['title'], layer == 'bts'))
        if fam:   # schema.org: each public character, the guild as memberOf, family only where a public line states it
            public_titles = {title for a_, title, lay, kind in page.toc if kind == 'entry' and lay == 'both'}
            fam.public = public_titles          # whose names and guilds the badge maker may suggest
            page.jsonld = {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': f'{t["title"]} · {CFG["title"]}',
                           'url': CFG['base_url'] + url, 'description': fam.words['ld_page'],
                           'hasPart': fam.jsonld(CFG['base_url'] + url, slugify, public_titles)}
        bts_now = False
        for s in leftovers:
            anchor = slugify(s['heading'] or s['page'])
            layer = 'bts' if bts_now else 'both'
            if t.get('bts_after') and s['heading'].startswith(t['bts_after']):
                bts_now = True  # everything after this heading is Behind The Scenes (author's choice)
            fi = first_image(s['md'])
            info = self.r.resolve(fi, {'base': PUB}) if fi and not fi.startswith('http') else None
            if not info:
                p = self.art.find(s['heading'], t.get('art', []))
                info = self.media.file(p) if p else None
            page.toc.append((anchor, s['heading'] or s['page'], layer, 'entry'))
            inner = (f'{self.figure(info)}{self.r.render(strip_images(s["md"]), base=PUB)}'
                     f'<p class="src src-pub">Public text: {esc(s["file"])}</p>')
            if layer == 'bts':
                hidden_count += 1
                inner = f'<div class="layer bts"><p class="bts-label">Behind the Scenes</p>{inner}</div>'
            else:
                inner = f'<div class="layer public">{inner}</div>'
            body.append(f'<section class="entry layer {layer}" id="{anchor}"><h3>{esc(s["heading"] or s["page"])}</h3>{inner}</section>')
            if layer == 'bts':
                page.md_bts += f'### {s["heading"]}\n\n{strip_images(s["md"])}\n\n'
            else:
                page.md_public += f'### {s["heading"]}\n\n{strip_images(s["md"])}\n\n'
            page.search.append({'t': s['heading'] or s['page'], 'u': url + '#' + anchor, 's': t['title'],
                                'x': '' if layer == 'bts' else first_sentences(s['md'], 300),
                                'xb': first_sentences(s['md'], 300), 'b': layer == 'bts'})
        if hidden_count:
            body.append(f'<p class="layer public-only more-bts">{hidden_count} more entr{"y" if hidden_count == 1 else "ies"} '
                        f'on this page {"is" if hidden_count == 1 else "are"} only in <button class="linklike" data-go-bts>Behind The Scenes</button>.</p>')
        if not t['public']:
            body.insert(0, '<p class="layer public-only notice">The blog never had a public page for this topic, so Public mode shows a short summary. '
                           'The full entries are in <button class="linklike" data-go-bts>Behind The Scenes</button>.</p>')
        page.html = '\n'.join(body)
        page.desc = first_sentences(prose_only(page.md_public or page.md_bts), 160)
        page.card = first_sentences(prose_only(page.md_public or page.md_bts), 140)  # the blurb on the World Lore page
        self.add(page)
        return page

    # ---- novel
    def parse_volume(self, v):
        path = os.path.join(BTS, v['source'])
        text, refs = split_refs(read_legacy(path))
        base = os.path.dirname(path)
        front, chapters, cur, sub = [], [], None, None
        def new_chapter(title):
            nonlocal cur, sub
            cur = {'title': title, 'subs': [], 'intro': []}
            chapters.append(cur)
            sub = None
        for line in text.split('\n'):
            m = re.match(r'^# (.*)$', line)
            stripped = line.strip()
            if m:
                raw = m.group(1).strip()
                sm = re.match(r'^(\d+)\s*!\[[^\]]*\]\(([^)]+)\)', raw)
                if sm:
                    if cur is None:
                        new_chapter('Prologue')
                    sub = {'n': int(sm.group(1)), 'img': sm.group(2), 'lines': []}
                    cur['subs'].append(sub)
                    continue
                title = clean_heading(raw)
                if title:
                    if cur is None and not re.match(r'(prologue|chapter|epilogue|afterword)', title, re.I):
                        front.extend(['', f'## {title}', ''])
                        imgs = re.findall(r'!\[[^\]]*\]\[[^\]]*\]|!\[[^\]]*\]\([^)]*\)', raw)
                        front.extend(imgs)
                        continue
                    new_chapter(title)
                    continue
                imgs = re.findall(r'!\[[^\]]*\]\[[^\]]*\]|!\[[^\]]*\]\([^)]*\)', raw)
                (sub['lines'] if sub else (cur['intro'] if cur else front)).extend(imgs)
                continue
            if stripped == '**Prologue**' and (cur is None or cur['title'] != 'Prologue'):
                new_chapter('Prologue')
                continue
            target = sub['lines'] if sub else (cur['intro'] if cur else front)
            target.append(line.lstrip('\t').lstrip() if not stripped.startswith(('* ', '- ')) else line)
        return path, base, refs, front, chapters

    def covers(self):
        """The real book covers, cut out of the old blog's strip of all four (images/172.png), by volume slug."""
        if hasattr(self, '_covers'):
            return self._covers
        self._covers = {}
        c = CFG.get('covers')
        if not c:
            return self._covers
        src = os.path.join(PUB, c['source'])
        im = Image.open(src).convert('RGBA')
        alpha = im.getchannel('A')
        w, h = im.size
        filled = [alpha.crop((x, 0, x + 1, h)).getextrema()[1] > 20 for x in range(w)]
        runs, start = [], None
        for x, f in enumerate(filled + [False]):  # the covers are separated by transparent gaps
            if f and start is None:
                start = x
            elif not f and start is not None:
                runs.append((start, x)); start = None
        if len(runs) != len(c['order']):
            print(f'warning: found {len(runs)} covers in {c["source"]}, expected {len(c["order"])}', file=sys.stderr)
        os.makedirs(self.media.cache, exist_ok=True)
        for slug, (x0, x1) in zip(c['order'], runs):
            out = os.path.join(self.media.cache, f'cover-{slug}.png')
            im.crop((x0, 0, x1, h)).save(out)
            self._covers[slug] = self.media.derived(out, f'{rel(src)} (cover {c["order"].index(slug) + 1} of {len(runs)})')
        return self._covers

    def chronology(self):
        """The Story Chronology (#202): the author's workbook, a sheet per volume, read once. Also the intro line of
        the blog's Story Chronology page, which used to show the same tables as pictures."""
        if hasattr(self, '_chrono'):
            return self._chrono
        self._chrono = {'vols': [], 'titles': {}, 'intro': '', 'path': ''}
        book = (CFG.get('chronology') or {}).get('workbook')
        if not book:
            return self._chrono
        path = os.path.join(BTS, book)
        self._chrono['path'] = path
        self._chrono['vols'] = chronology.read(path)
        every = [(v['slug'], v['title']) for v in CFG['volumes'] + CFG.get('upcoming_volumes', [])]
        for vol in self._chrono['vols']:
            hit = next(((slug, title) for slug, title in every if title.lower().startswith(vol['sheet'].lower() + ' ')), None)
            if hit:
                self._chrono['titles'][vol['sheet']] = hit
        name = CFG.get('novel_chronology')
        if name:
            meta, intro, secs = parse_public(name)
            self._chrono['intro'] = next((l.strip() for l in intro['md'].split('\n') if l.strip() and not l.lstrip().startswith(('!', '#'))), '')
        return self._chrono

    def chronology_html(self, vol_title):
        """Behind The Scenes section for one volume: the Story Chronology grid, a tab per volume, opened on this one.
        Returns (html, markdown); the Markdown twin gets this volume's table."""
        c = self.chronology()
        slug = next((s_ for sheet, (s_, t) in c['titles'].items() if norm(t) == norm(vol_title)), None)
        vol = next((v for v in c['vols'] if c['titles'].get(v['sheet'], ('',))[0] == slug), None) if slug else None
        if not vol:
            return '', ''
        words = CFG.get('chronology', {})
        tabs = chronology.tabs(c['vols'], c['titles'], TIME_HUNKS)
        K = CFG.get('calendar')
        if K:   # the fifth tab (#204): the calendar is fetched from its own page the first time the tab is opened
            tabs.append({'id': 'calendar', 'tab': K.get('tab', K['title']), 'title': K['title'],
                         'html': f'<div class="year-calendar-load" data-year-calendar-src><p><a href="{esc(K["url"])}">{esc(K.get("open", K["title"]))}</a></p></div>'})
        grid = chronology.tree_grid_html('story-chronology-grid', tabs, current=slug,
                                         label=words.get('tabs_label', 'Volume'), legend=vol['legend'])
        hint = words.get('hint', '')
        md = f'## Story Chronology\n\n{c["intro"]}\n\n{chronology.markdown(vol, vol_title)}\n'
        # Behind The Scenes only (author's choice), even though the blog showed it
        return (f'<section id="story-chronology" class="layer bts chrono-section"><h2>Story Chronology</h2>'
                f'<p class="bts-label">Behind the Scenes</p><p>{esc(c["intro"])}</p>'
                + (f'<p class="muted">{esc(hint)}</p>' if hint else '') + grid +
                f'<p class="src">From the author\'s workbook, <a href="{gh_link(c["path"])}" translate="no">{esc(rel(c["path"]))}</a>. '
                f'The old blog showed it as pictures: <a href="https://husbandoutworld.blogspot.com/p/story-chronology.html">Story Chronology</a> '
                f'(archived in <a href="{gh_link(os.path.join(PUB, CFG["novel_chronology"]))}">{esc(rel(os.path.join(PUB, CFG["novel_chronology"])))}</a>).</p></section>'), md

    def build_novel(self):
        vols_html = []
        all_chapter_pages = []
        for vi, v in enumerate(CFG['volumes']):
            path, base, refs, front, chapters = self.parse_volume(v)
            vurl = f'/novel/{v["slug"]}/'
            vpage = Page(vurl, v['title'], 'Light Novel')
            vpage.sources.append(rel(path))
            front_md = '\n'.join(front).strip()
            toc = []
            chapter_pages = []
            for ci, ch in enumerate(chapters):
                t = ch['title']
                if t.lower().startswith('chapter'):
                    num = re.match(r'chapter\s+([ivxlc]+)', t, re.I)
                    cslug = 'chapter-' + str(roman(num.group(1))) if num else slugify(t)
                else:
                    cslug = slugify(t)
                curl = vurl + cslug + '/'
                cp = Page(curl, f'{t} · {v["title"]}', 'Light Novel')
                cp.sources.append(rel(path))
                parts = [f'<p class="eyebrow"><a href="{vurl}">{esc(v["title"])}</a> · {esc(v["arc"])}</p>',
                         f'<h1 class="chapter-title">{esc(t)}</h1>', amazon_note()]
                mdp = [f'# {t}\n\n*{v["title"]}*\n']
                if ch['intro']:
                    imd = '\n'.join(ch['intro']).strip()
                    if imd:
                        parts.append(self.r.render(imd, base=base, origin=rel(path), refs=refs))
                        mdp.append(imd)
                for s in ch['subs']:
                    info = self.r.resolve(s['img'], {'base': base})
                    smd = one_paragraph_per_line(s['lines'])
                    parts.append(f'<section class="subchapter" id="part-{s["n"]}"><div class="sub-n">{s["n"]}</div>'
                                 f'{self.figure(info)}{self.r.render(fix_typos(smd, rel(path)), base=base, origin=rel(path), refs=refs)}</section>')
                    mdp.append(f'## {s["n"]}\n\n![Subchapter illustration]({s["img"]})\n\n{smd}')
                    if info:
                        self.used_art.add(info['src'])
                        self.chapter_art.append({'vol': v['title'].split(' - ')[0], 'chapter': t, 'n': ci, 'sub': s['n'],
                                                 'img': info['url'], 'page': f'{curl}#part-{s["n"]}'})
                cp.html = '\n'.join(parts)
                cp.md_public = '\n\n'.join(mdp)
                cp.desc = first_sentences('\n'.join('\n'.join(s['lines']) for s in ch['subs'][:1]) or t, 160)
                cp.search.append({'t': t, 'u': curl, 's': v['title'], 'x': cp.desc, 'b': False})
                cp.jsonld = {'@context': 'https://schema.org', '@type': 'Chapter', 'name': t,
                             'isPartOf': {'@type': 'Book', 'name': v['title'], 'url': CFG['base_url'] + vurl},
                             'author': {'@type': 'Person', 'name': CFG['author']}}
                chapter_pages.append(cp)
                toc.append((curl, t, len(ch['subs'])))
            for a, b in zip(chapter_pages, chapter_pages[1:]):
                a.next, b.prev = b, a
            all_chapter_pages.extend(chapter_pages)
            vparts = [f'<p class="eyebrow">{esc(v["arc"])}</p>', f'<h1>{esc(v["title"])}</h1>', amazon_note(),
                      f'<div class="front">{self.r.render(front_md, base=base, origin=rel(path), refs=refs)}</div>',
                      '<h2>Chapters</h2><ol class="chapter-list">']
            for curl, t, n in toc:
                vparts.append(f'<li><a href="{curl}">{esc(t)}</a> <span class="muted">{n} subchapter{"s" if n != 1 else ""}</span></li>' if n else f'<li><a href="{curl}">{esc(t)}</a></li>')
            vparts.append('</ol>')
            self.novel_toc = getattr(self, 'novel_toc', {})
            self.novel_toc[v['slug']] = toc   # for the Vraki Calendar's links back to each sub (#204)
            vpage.md_public = f'# {v["title"]}\n\n{front_md}\n\n' + '\n'.join(f'- [{t}]({u}index.md)' for u, t, _ in toc)
            ch_html, ch_md = self.chronology_html(v['title'])
            if ch_html:
                vparts.append(ch_html)
                vpage.md_bts += ch_md
                vpage.sources.append(rel(self.chronology()['path']))
                vpage.extra_css = getattr(vpage, 'extra_css', []) + ['/css/tree-grid.css'] + (['/css/year-calendar.css'] if CFG.get('calendar') else [])
                vpage.extra_js = getattr(vpage, 'extra_js', []) + ['/js/tree-grid.js'] + (['/js/year-calendar.js'] if CFG.get('calendar') else [])
            vpage.html = '\n'.join(vparts)
            vpage.desc = f'{v["title"]}, {v["arc"]} of the #HusbandOutWorld light novel. Read it free here.'
            vpage.jsonld = {'@context': 'https://schema.org', '@type': 'Book', 'name': v['title'],
                            'isPartOf': {'@type': 'BookSeries', 'name': CFG['title']},
                            'author': {'@type': 'Person', 'name': CFG['author']},
                            'illustrator': [{'@type': 'Person', 'name': a} for a in CFG['artists']],
                            'url': CFG['base_url'] + vurl, 'sameAs': CFG['amazon_url'], 'inLanguage': 'en'}
            self.add(vpage)
            for cp in chapter_pages:
                self.add(cp)
            cover = self.covers().get(v['slug'])
            if not cover and chapters and chapters[0]['subs']:
                # the volume's first full-page colour illustration (2:3, the same shape as the book cover)
                cover = self.r.resolve(chapters[0]['subs'][0]['img'], {'base': base})
            vols_html.append((v, vurl, cover, toc))
        # announced volumes get a page too: the chapter list (not readable yet), work-in-progress label, chronology
        series = series_info()
        upcoming_urls = {}
        for u in CFG.get('upcoming_volumes', []):
            uurl = f'/novel/{u["slug"]}/'
            upcoming_urls[u['slug']] = uurl
            up = Page(uurl, u['title'], 'Light Novel')
            up.sources.append(rel(os.path.join(PUB, SERIES_PAGE)))
            info = series['vols'].get(norm(u['title']), {})
            uc = self.covers().get(u['slug'])
            chs = u.get('chapters', [])
            uparts = [f'<p class="eyebrow">{esc(u["arc"])}</p>', f'<h1>{esc(u["title"])}</h1>',
                      f'<p class="wip-line"><span class="wip-badge">Work in progress</span> <span class="muted">{esc(u["status"])}</span></p>']
            if uc:
                uparts.append(f'<figure class="art vol-wip-cover"><img src="{uc["thumb"]}" alt="{esc(ALT.get(uc["src"], {}).get("alt") or "Cover of " + u["title"])}" loading="lazy"></figure>')
            if info.get('blurb'):
                uparts.append(f'<div class="front">{self.r.render(info["blurb"], base=PUB)}</div>')
            if chs:
                uparts.append('<h2>Chapters</h2><p class="muted">The chapters can be read here once the volume is out.</p>'
                              '<ol class="chapter-list locked">' + ''.join(f'<li><span class="ch-locked">{esc(c)}</span></li>' for c in chs) + '</ol>')
            uparts.append(f'<p><a href="/novel/">← The Light Novel</a> · Catch up first: '
                          + ' · '.join(f'<a href="/novel/{v["slug"]}/">{esc(v["title"].split(" - ")[0])}</a>' for v in CFG['volumes']) + '</p>')
            up.md_public = (f'# {u["title"]}\n\n*Work in progress: {u["status"]}*\n\n{info.get("blurb", "")}\n\n'
                            + ('## Chapters (not out yet)\n\n' + '\n'.join(f'- {c}' for c in chs) if chs else ''))
            ch_html, ch_md = self.chronology_html(u['title'])
            if ch_html:
                uparts.append(ch_html)
                up.md_bts += ch_md
                up.sources.append(rel(self.chronology()['path']))
                up.extra_css = getattr(up, 'extra_css', []) + ['/css/tree-grid.css'] + (['/css/year-calendar.css'] if CFG.get('calendar') else [])
                up.extra_js = getattr(up, 'extra_js', []) + ['/js/tree-grid.js'] + (['/js/year-calendar.js'] if CFG.get('calendar') else [])
            up.html = '\n'.join(uparts)
            up.desc = f'{u["title"]}, {u["arc"]} of the #HusbandOutWorld light novel: a work in progress ({u["status"]}).'
            up.search.append({'t': u['title'], 'u': uurl, 's': 'Light Novel', 'x': up.desc, 'b': False})
            up.jsonld = {'@context': 'https://schema.org', '@type': 'Book', 'name': u['title'], 'creativeWorkStatus': 'Incomplete',
                         'isPartOf': {'@type': 'BookSeries', 'name': CFG['title']},
                         'author': {'@type': 'Person', 'name': CFG['author']}, 'url': CFG['base_url'] + uurl, 'inLanguage': 'en'}
            self.add(up)
        # story notes (behind the scenes only)
        notes = []
        for n in CFG['story_notes']:
            path = os.path.join(BTS, n['source'])
            text, refs = split_refs(read_legacy(path))
            url = f'/novel/{n["slug"]}/'
            p = Page(url, n['title'], 'Light Novel', layer='bts')
            p.sources.append(rel(path))
            abridged = load_abridged(n['source'])
            if abridged:
                body_html = self.story_notes_abridged(path, n['source'], abridged)
            else:
                body_html = self.r.render(fix_typos(text, rel(path)), base=os.path.dirname(path), origin=rel(path), refs=refs)
            label = 'Behind the Scenes · story notes, abridged' if abridged else 'Behind the Scenes · story notes'
            p.html = (f'<h1>{esc(n["title"])}</h1>' + bts_gate('These are the author\'s story notes, including unreleased arcs.') +
                      f'<div class="layer bts"><p class="bts-label">{label}</p>{body_html}'
                      f'<p class="src">Source: <a href="{gh_link(path)}">{esc(rel(path))}</a></p></div>')
            p.md_bts = text
            p.desc = f'{n["title"]}: the author\'s story notes (spoilers).'
            p.search.append({'t': n['title'], 'u': url, 's': 'Story notes', 'xb': first_sentences(text, 400), 'b': True})
            self.add(p)
            notes.append((n, url))
        # novel index: the volumes, with the old blog's "Graphic/Light Novel Series" page merged in
        idx = Page('/novel/', 'The Light Novel', 'Light Novel')
        series = series_info()
        idx.sources.append(rel(os.path.join(PUB, SERIES_PAGE)))
        parts = ['<h1>The Light Novel</h1>', lede_html(), amazon_note()]
        mdi = [lede_text()]
        arc = series.get('arc')
        if arc:
            # (the blog's strip of four covers is cut up and shown on each volume below instead)
            arc_title = re.sub(r'\s+', ' ', arc['title'])
            parts.append(f'<section class="arc-head"><h2>{esc(arc_title)}</h2>'
                         f'{self.r.render(arc["blurb"], base=PUB)}</section>')
            mdi.append(f'## {arc_title}\n\n{arc["blurb"]}')
        parts.append('<div class="vol-list">')
        for v, vurl, cover, toc in vols_html:
            info = series['vols'].get(norm(v['title']), {})
            nch = sum(1 for _, t, _ in toc if t.lower().startswith('chapter'))
            img = (f'<img src="{cover["thumb"]}" alt="{esc(ALT.get(cover["src"], {}).get("alt") or "Cover of " + v["title"])}" loading="lazy"'
                   f'{" width=" + chr(34) + str(cover["w"]) + chr(34) + " height=" + chr(34) + str(cover["h"]) + chr(34) if cover.get("w") else ""}>') if cover else ''
            parts.append(f'<article class="vol-row" id="{v["slug"]}"><a class="vol-cover" href="{vurl}" tabindex="-1" aria-hidden="true">{img}</a><div class="vol-info">'
                         f'<h2 class="vol-title"><a href="{vurl}">{esc(v["title"])}</a></h2>'
                         + (self.r.render(info['blurb'], base=PUB) if info.get('blurb') else '')
                         + f'<p class="vol-meta">{nch} chapters' + (f' · {esc(info["size"])}' if info.get('size') else '') + '</p>'
                         + '</div>'  # the actions are the card's own second row, under the cover and the text
                         + f'<div class="vol-actions{" action-panel" if info.get("stores") else ""}"><a class="btn primary" href="{vurl}">Read {esc(v["title"].split(" - ")[0])}</a>'
                         + (store_links_html(info['stores']) if info.get('stores') else '')
                         + '</div></article>')
            mdi.append(f'### [{v["title"]}]({vurl}index.md)\n\n{info.get("blurb", "")}\n\n{nch} chapters' + (f', {info["size"]}' if info.get('size') else ''))
        for u in CFG.get('upcoming_volumes', []):
            # announced but not written yet: no link (the status is the author's own line from the blog)
            info = series['vols'].get(norm(u['title']), {})
            uc = self.covers().get(u.get('slug', ''))
            uurl = upcoming_urls[u['slug']]
            ucover = (f'<a class="vol-cover" href="{uurl}" tabindex="-1" aria-hidden="true"><img src="{uc["thumb"]}" alt="" loading="lazy"></a>' if uc else
                      f'<a class="vol-cover placeholder" href="{uurl}" tabindex="-1" aria-hidden="true"><span>{esc(u["title"].split(" - ")[0])}</span></a>')
            parts.append(f'<article class="vol-row upcoming" id="{u["slug"]}">{ucover}<div class="vol-info">'
                         f'<span class="wip-badge">Work in progress</span><h2 class="vol-title"><a href="{uurl}">{esc(u["title"])}</a></h2>'
                         + (self.r.render(info['blurb'], base=PUB) if info.get('blurb') else '')
                         + f'<p class="vol-meta">{sum(1 for c in u.get("chapters", []) if c.lower().startswith("chapter")) or "?"} chapters planned · {esc(u["status"])}</p>'
                         + '</div>'
                         + f'<div class="vol-actions"><a class="btn" href="{uurl}">See {esc(u["title"].split(" - ")[0])}</a></div></article>')
            mdi.append(f'### {u["title"]} (work in progress: {u["status"]})\n\n{info.get("blurb", "")}')
        parts.append('</div>')
        idx.toc_extra_md = '\n\n' + '\n\n'.join(mdi)
        parts.append('<h2 class="layer bts">Story notes</h2><ul class="layer bts">' + ''.join(f'<li><a href="{u}">{esc(n["title"])}</a></li>' for n, u in notes) + '</ul>')
        parts.append('<p class="layer public-only more-bts">The author\'s notes for Arcs #2 to #5, and each volume\'s story chronology, are in <button class="linklike" data-go-bts>Behind The Scenes</button>.</p>')
        idx.html = '\n'.join(parts)
        idx.md_public = '# The Light Novel\n' + idx.toc_extra_md
        idx.md_bts = '\n'.join(f'- [{n["title"]}]({u}index.md)' for n, u in notes) + idx.md_bts
        idx.desc = 'Read the #HusbandOutWorld light novel, Arc #1 Dubious Contract, free online.'
        self.add(idx)

    # ---- about pages
    def public_page(self, name, level=2):
        """Render a blog page (Legacy/Public) section by section, with an anchor on each heading."""
        meta, intro, secs = parse_public(name)
        html_parts = [self.r.render(intro['md'], base=PUB, origin=name)] if intro['md'] else []
        md = [intro['md']] if intro['md'] else []
        toc = []
        for s_ in secs:
            if s_['heading']:
                anchor = slugify(s_['heading'])
                toc.append((anchor, s_['heading'], 'both', 'entry'))
                html_parts.append(f'<h{level} id="{anchor}">{esc(s_["heading"])}</h{level}>')
                md.append('#' * level + ' ' + s_['heading'])
            html_parts.append(self.r.render(s_['md'], base=PUB, origin=name))
            md.append(s_['md'])
        src = (f'<p class="src">From the original blog page: <a href="{esc(meta.get("original_url", ""))}">{esc(meta.get("original_url", ""))}</a> '
               f'(archived in <a href="{gh_link(os.path.join(PUB, name))}">{esc(rel(os.path.join(PUB, name)))}</a>)</p>')
        return '\n'.join(html_parts) + src, '\n\n'.join(md), toc

    def build_about(self):
        links = []
        for a in CFG['about_pages']:
            if CFG.get('webcomic') and a.get('url') == '/webcomic/':
                continue  # the webcomic has its own pages now (tools/webcomic.py)
            url = a.get('url') or f'/about/{a["slug"]}/'
            section = a.get('section', 'About')
            p = Page(url, a['title'], section)
            p.sources.append(rel(os.path.join(PUB, a['public'])))
            body, md, toc = self.public_page(a['public'])
            p.html = f'<h1>{esc(a["title"])}</h1>' + body
            if a.get('toc') and len(toc) > 1:
                p.toc = toc
            p.md_public = f'# {a["title"]}\n\n' + md
            p.desc = first_sentences(md, 160)
            p.search.append({'t': a['title'], 'u': url, 's': section, 'x': first_sentences(md, 300), 'b': False})
            self.add(p)
            if section == 'About':
                links.append((a['title'], url))
        # AI disclosure page from the repo file
        path = os.path.join(ROOT, 'AI-DISCLOSURE.md')
        if os.path.exists(path):
            text = read_legacy(path)
            p = Page('/about/ai-disclosure/', 'AI Disclosure', 'About')
            p.html = self.r.render(text, base=ROOT)  # repo-path links are pointed at GitHub in with_base()
            p.md_public = re.sub(r'\]\((?!https?:|/|#|mailto:)([^)]+)\)', lambda m: '](' + GH_BLOB + m.group(1) + ')', text)
            p.desc = 'Which parts of this website are human work, which parts an AI wrote, and how they fit together.'
            self.add(p)
            links.append(('AI Disclosure', '/about/ai-disclosure/'))
        # no About index page any more: its links are on the homepage ("About the series"); /about/ redirects there

    # ---- lore index
    def build_lore_index(self, topic_pages):
        p = Page('/lore/', 'World Lore', 'World Lore')
        parts = ['<h1>World Lore</h1>',
                 '<p class="lede">The world of Vraki: its kingdoms, peoples, soul energy science, beasts and plants. '
                 'Public mode shows what the old blog showed. Behind The Scenes adds the author\'s full notes.</p>']
        md = ['# World Lore\n']
        world = self.media.file(os.path.join(BTS, 'Illustrations', 'World Map', 'World Map (Final).png'))
        if world:
            alt = ALT.get(world['src'], {}).get('alt') or default_alt(world['src'])
            parts.append(f'<figure class="world-map"><a class="img-link" href="{world["url"]}" data-full="{world["url"]}">'
                         f'<img src="{world["url"]}" alt="{esc(alt)}" loading="lazy"></a></figure>')
            md.append(f'![{alt}]({world["url"]})\n')
        # the map itself is Vraki Atlas's (Deovandski, 2026-12-26); the trip planner is on the campaign's travel map
        parts.append(f'<p class="world-map-open"><a href="{CFG["atlas_url"]}" rel="noopener">Open the Interactive World Map</a> in Vraki Atlas (in English): every place, road and zone, in layers you can switch. '
                     f'To plan a trip, with its days and its cost, use the <a href="{CFG["trip_url"]}" rel="noopener">travel map</a> of the Vraki West March campaign.</p>')
        md.append(f'[Open the Interactive World Map in Vraki Atlas]({CFG["atlas_url"]}): every place, road and zone, in layers. '
                  f'[Plan a trip on the Vraki West March campaign\'s travel map]({CFG["trip_url"]}). The map as data: [/data/world-map.json](/data/world-map.json).\n')
        for g in CFG['lore_groups']:
            parts.append(f'<h2>{esc(g["title"])}</h2><div class="topic-grid">')
            md.append(f'## {g["title"]}\n')
            # A to Z by the title readers see, whatever order content/site.json lists them in (author's rule, see CLAUDE.md)
            for slug in sorted(g['topics'], key=lambda sl: alpha_key(topic_pages[sl].title)):
                tp = topic_pages[slug]
                pub = any(l != 'bts' for _, _, l, k in tp.toc if k == 'entry')
                cls = 'both' if pub or tp.md_public.strip() else 'bts'
                parts.append(f'<a class="topic-card layer {cls}" href="{tp.url}"><span>{esc(tp.title)}</span>'
                             f'<span class="muted">{esc(tp.card)}</span></a>')
                md.append(f'- [{tp.title}]({tp.url}index.md)')
            parts.append('</div>')
        p.html = '\n'.join(parts)
        p.md_public = '\n'.join(md)
        p.desc = 'The World Lore of the #HusbandOutWorld series: kingdoms, races, soul energy, beasts, fauna and flora.'
        self.add(p)

    # ---- gallery
    def build_gallery(self):
        root = os.path.join(BTS, 'Illustrations')
        folders = {}
        excluded = set(CFG.get('gallery_exclude', []))
        for p in self.art.files:
            if os.path.relpath(p, BTS).replace(os.sep, '/') in excluded:
                continue
            d = os.path.relpath(os.path.dirname(p), root)
            folders.setdefault(d, []).append(p)
        p = Page('/gallery/', 'Gallery', 'Gallery')
        parts = ['<h1>Gallery</h1>', f'<p class="lede">Every illustration in the series, by {" and ".join(CFG["artists"])}. '
                 'Click any picture to see it larger.</p>', '<nav class="chips">']
        for d in sorted(folders):
            parts.append(f'<a class="chip" href="#{slugify(d)}">{esc(d.replace(os.sep, " / "))}</a>')
        parts.append('</nav>')
        md = ['# Gallery\n']
        manifest = []
        for d in sorted(folders):
            parts.append(f'<h2 id="{slugify(d)}">{esc(d.replace(os.sep, " / "))}</h2><div class="gallery">')
            md.append(f'## {d}\n')
            for f in folders[d]:
                info = self.media.file(f)
                stem = os.path.splitext(os.path.basename(f))[0]
                alt = ALT.get(info['src'], {}).get('alt') or default_alt(info['src'])
                parts.append(f'<figure><a class="img-link" href="{info["url"]}" data-full="{info["url"]}"><img src="{info["thumb"]}" alt="{esc(alt)}" loading="lazy"></a>'
                             f'<figcaption>{esc(stem)}</figcaption></figure>')
                md.append(f'- ![{alt}]({info["url"]}) **{stem}**: {alt}')
            parts.append('</div>')
        p.html = '\n'.join(parts)
        p.md_public = '\n'.join(md)
        p.desc = 'All #HusbandOutWorld illustrations: characters, races, beasts, fauna, flora, emblems and more.'
        self.add(p)

    # ---- glossary
    def build_glossary(self):
        p = Page('/glossary/', 'Glossary', 'Glossary')
        terms = sorted({(g['term'].lower(), g['url']): g for g in self.glossary}.values(), key=lambda g: g['term'].lower())
        wav = os.path.join(BTS, 'World Lore', 'Word Pronunciation', 'Unique Words Pronounciation.wav')
        audio = ''
        if os.path.exists(wav):
            os.makedirs(os.path.join(self.out, 'media'), exist_ok=True)
            mp3 = os.path.join(self.out, 'media', 'pronunciation.mp3')
            src_name = 'pronunciation.mp3'
            made = shutil.which('ffmpeg') and subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-b:a', '96k', mp3]).returncode == 0
            if not made:   # no ffmpeg, or it couldn't: the recording as it is
                if shutil.which('ffmpeg'):
                    print(f'{WARN}the pronunciation recording could not be made smaller; the page uses the original', file=sys.stderr)
                    if os.path.exists(mp3):
                        os.remove(mp3)
                src_name = 'pronunciation.wav'
                shutil.copyfile(wav, os.path.join(self.out, 'media', src_name))
            if True:
                audio = ('<div class="pronounce"><p><strong>Hear it from the author.</strong> A short recording of how the series\' unique words are said.</p>'
                         f'<audio controls preload="none" src="/media/{src_name}"></audio></div>')
        letters = sorted({g['term'][0].upper() for g in terms if g['term'][0].isalpha()})
        parts = ['<h1>Glossary</h1>', '<p class="lede">Every named thing in the World Lore, A to Z. Each one links to its entry.</p>',
                 '<p class="layer bts muted">Behind the Scenes descriptions come from the abridged notes, written with the help of AI; each entry keeps the original notes.</p>', audio,
                 '<input class="filter" type="search" placeholder="Filter terms…" aria-label="Filter terms" data-filter=".glossary li">',
                 '<nav class="letters">' + ''.join(f'<a href="#l-{c}">{c}</a>' for c in letters) + '</nav><ul class="glossary">']
        md = ['# Glossary\n']
        last = None
        for g in terms:
            c = g['term'][0].upper()
            anchor = f' id="l-{c}"' if c != last and c.isalpha() else ''
            last = c
            cls = 'both' if g['public'] else 'bts'
            parts.append(f'<li class="layer {cls}"{anchor}><a href="{g["url"]}">{esc(g["term"])}</a> <span class="muted">{esc(g["topic"])}</span>'
                         f'<br><span class="gdesc">{esc(g["desc"])}</span></li>')
            md.append(f'- **{g["term"]}** ({g["topic"]}){" [Behind the Scenes]" if not g["public"] else ""}: {g["desc"]}')
        parts.append('</ul>')
        p.html = '\n'.join(parts)
        p.md_public = '\n'.join(md)
        p.desc = 'A to Z glossary of the #HusbandOutWorld world: races, places, beasts, plants, factions and more.'
        self.add(p)
        return terms

    # ---- home
    def build_home(self):
        p = Page('/', CFG['title'], 'Home')
        logo = self.media.file(os.path.join(PUB, 'images', '001.png'))  # the old blog's welcome banner
        emblem = self.media.file(os.path.join(BTS, 'Illustrations', 'Emblems', 'Forway city emblem.png'))
        meta, intro, secs = parse_public('webcomic.md')
        blurb = ''
        for s in [intro] + secs:
            m = re.search(r'A botched soul experiment[^\n]*', s['md'])
            if m:
                blurb = m.group(0)
                break
        # the webcomic's episodes so far (tools/webcomic.py reads the same folder when it builds the reader)
        import webcomic
        eps = webcomic.discover(os.path.join(BTS, CFG.get('webcomic', {}).get('source', 'Webcomic')))
        webcomic_card = ''
        if eps:
            chs = sorted({e['chapter'] for e in eps if e['kind'] == 'chapter'})
            parts_ = (['the Prologue'] if any(e['kind'] == 'prologue' for e in eps) else []) + [f'Chapter {webcomic.roman_numeral(c)}' for c in chs]
            webcomic_card = (f'<a class="home-card" href="/webcomic/"><h2>Webcomic</h2><p>Arc #1 in pictures: {" and ".join(parts_)} so far, '
                             f'{len(eps)} episodes. Scroll down to read, like on Webtoons.</p></a>')
        pg = CFG.get('playground')
        playground_link = (f'<a class="home-link" href="/playground/"><strong>{esc(pg["title"])}</strong><span>{esc(pg["blurb"])}</span></a>'
                           if pg else '')
        p.html = f'''
<section class="hero">
  <img class="hero-banner" src="{logo['url']}" alt="{esc(ALT.get(logo['src'], {}).get('alt', 'A Husband Out of This World'))}" width="2500" height="1626">
  <p class="hero-blurb">{esc(blurb)}</p>
  <div class="hero-actions">
    <a class="btn primary" href="/novel/vol-1/">Start reading Vol 1</a>
    <a class="btn" href="/lore/">Explore the World Lore</a>
  </div>
  {amazon_note()}
</section>
<section class="home-grid">
  <a class="home-card" href="/novel/"><h2>Novel</h2><p>Arc #1: Vols 1 to {len(CFG["volumes"])}, with every illustration{", and " + CFG["upcoming_volumes"][0]["title"].split(" - ")[0] + " on the way" if CFG.get("upcoming_volumes") else ""}.</p></a>
  {webcomic_card}
  <a class="home-card" href="/lore/"><h2>World Lore</h2><p>Kingdoms, races, soul energy, beasts and plants.</p></a>
  <a class="home-card" href="/gallery/"><h2>Gallery</h2><p>All the art by {" and ".join(CFG["artists"])}.</p></a>
  <a class="home-card" href="/glossary/"><h2>Glossary</h2><p>Every name A to Z, with the author's pronunciation.</p></a>
  <a class="home-card" href="/blog/"><h2>Blog</h2><p>The final blog post, and photos from seven years of making the series.</p></a>
</section>
<section class="home-about" id="about">
  <h2>About the series</h2>
  <div class="home-links">
    <a class="home-link" href="/about/faq/"><strong>FAQ</strong><span>Readers' questions, answered by the author.</span></a>
    <a class="home-link" href="/about/afterwords/"><strong>Afterwords</strong><span>The author's notes at the end of each volume.</span></a>
    {playground_link}
    <a class="home-link" href="{badge_maker.URL}"><strong>{esc(badge_maker.T["title"])}</strong><span>{esc(badge_maker.T["blurb"])}</span></a>
    <a class="home-link" href="/about/ai-disclosure/"><strong>AI Disclosure</strong><span>What a human made, what an AI made, and how they fit.</span></a>
    <a class="home-link ext" href="{CFG["sinoi_url"]}" rel="noopener"><strong>Sinoi the Fisherman</strong><span>An active, touch-first pixel-art fishing game set in the world of #HusbandOutWorld.</span></a>
    <a class="home-link ext" href="{CFG["dnd_url"]}" rel="noopener"><strong>D&amp;D West March Campaign</strong><span>A West Marches D&amp;D 5e campaign set in the world of #HusbandOutWorld.</span></a>
    <a class="home-link ext" href="{CFG["vraki_url"]}" rel="noopener"><strong>Vraki Language app</strong><span>The 2017 Windows app the Vraki writing grew from.</span></a>
    <a class="home-link ext" href="{CFG["soundalike_url"]}" rel="noopener"><strong>Sound-Alike</strong><span>Type something and get it back in Gabiro's, Eiri's or Sinoi's voice.</span></a>
    <a class="home-link ext" href="{CFG["repo_url"]}" rel="noopener"><strong>GitHub repository</strong><span>Every original: manuscripts, notes, art and spreadsheets.</span></a>
  </div>
</section>
<section class="modes-explainer">
  <img src="{emblem['thumb']}" alt="Forway city emblem" width="160" height="160">
  <div>
    <h2>Public or Behind The Scenes</h2>
    <p>Everything starts in <strong>Public</strong> mode: the story and the lore as readers first saw them, light on spoilers.
    Flip the switch at the top to <strong>Behind The Scenes</strong> and every page grows to include the author's full notes:
    secrets, unreleased arcs and all.</p>
  </div>
</section>
'''
        p.md_public = (f'# {CFG["title"]}\n\n{blurb}\n\n'
                       '- [Novel](/novel/index.md)\n' + ('- [Webcomic](/webcomic/index.md)\n' if webcomic_card else '')
                       + '- [World Lore](/lore/index.md)\n- [Gallery](/gallery/index.md)\n'
                       '- [Glossary](/glossary/index.md)\n- [Blog](/blog/index.md)\n'
                       '\n## About the series\n\n- [FAQ](/about/faq/index.md)\n- [Afterwords](/about/afterwords/index.md)\n'
                       + (f'- [{CFG["playground"]["title"]}](/playground/index.md): {CFG["playground"]["blurb"]}\n' if CFG.get('playground') else '')
                       + f'- [{badge_maker.T["title"]}]({badge_maker.URL}index.md): {badge_maker.T["blurb"]}\n'
                       '- [AI Disclosure](/about/ai-disclosure/index.md)\n'
                       f'- [Sinoi the Fisherman]({CFG["sinoi_url"]}): an active, touch-first pixel-art fishing game set in the world of #HusbandOutWorld.\n'
                       f'- [D&D West March Campaign]({CFG["dnd_url"]})\n- [Vraki Language app]({CFG["vraki_url"]})\n'
                       f'- [Sound-Alike]({CFG["soundalike_url"]}): type something and get it back in Gabiro\'s, Eiri\'s or Sinoi\'s voice.\n'
                       f'- [GitHub repository]({CFG["repo_url"]})\n')
        p.desc = blurb[:160]
        p.jsonld = {'@context': 'https://schema.org', '@type': 'BookSeries', 'name': CFG['title'],
                    'alternateName': CFG['short_title'], 'author': {'@type': 'Person', 'name': CFG['author']},
                    'illustrator': [{'@type': 'Person', 'name': a} for a in CFG['artists']],
                    'url': CFG['base_url'] + '/', 'description': blurb,
                    'hasPart': [{'@type': 'Book', 'name': v['title'], 'url': CFG['base_url'] + f'/novel/{v["slug"]}/'} for v in CFG['volumes']],
                    'license': 'https://creativecommons.org/licenses/by-nc-sa/4.0/'}
        self.add(p)

    def write_translated_twin(self, code, meta, p, page_html_text):
        """index.md for a translated page (issue #76): its text as Markdown, with a header saying it is AI-translated."""
        title, body = mdtwin.page_markdown(page_html_text, CFG['base_url'])
        banner = re.sub(r'<[^>]+>', '', meta.get('banner', '')).strip()
        head = (f'---\ntitle: "{title.replace(chr(34), chr(39))}"\nurl: {CFG["base_url"]}/{code}{p.url}\n'
                f'language: {meta.get("name", code)} ({code})\ntranslation: "{banner.replace(chr(34), chr(39))}"\n'
                f'original: {CFG["base_url"]}{p.url}index.md\nsection: {p.section}\n'
                f'spoilers: {"yes (Behind The Scenes only)" if p.layer == "bts" else "public text first; Behind The Scenes blocks are marked"}\n---\n\n')
        path = os.path.join(self.out, code, p.url.lstrip('/'), 'index.md')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w', encoding='utf-8').write(head + body)
        return title

    def build_search_page(self):
        p = Page('/search/', 'Search', 'Search')
        p.html = ('<h1>Search</h1><input id="search-page-input" class="filter" type="search" placeholder="Search the novel and the lore…" aria-label="Search">'
                  '<p class="muted layer public-only">Searching Public pages. Switch to Behind The Scenes to search the full notes too.</p>'
                  '<ol id="search-results" class="search-results"></ol>'
                  # what the search writes (site/js/app.js), here so the translations reach it
                  '<div class="search-words" hidden><span data-k="none">No matches.</span>'
                  '<span data-k="nonePublic">No matches in Public pages.</span>'
                  '<span data-k="bts">Behind the Scenes</span>'
                  '<span data-k="failed">The search couldn\'t load. Check your connection and type again.</span></div>')
        p.desc = 'Search the #HusbandOutWorld website.'
        self.add(p)

    def build_playground(self):
        """/playground/: interactive extras, linked from the homepage's "About the series" (#128). Every game is a
        FastTab (#151), collapsed and A to Z, with a share code (?open=…) and live summary fields from its save."""
        pg = CFG.get('playground')
        if not pg:
            return
        p = Page('/playground/', pg['title'], 'About', desc=pg['blurb'])
        md = [f'# {pg["title"]}', '', pg['blurb'], '']
        css = ['/css/fast-tab.css', '/css/play-sideways.css']
        js = ['/js/fast-tab.js', '/js/play-sideways.js', '/js/playground.js']
        tabs = []
        games = [dict(g, title=badge_maker.T['title'], intro=badge_maker.T['intro']) if g.get('component') == 'badge-maker' else g for g in pg['games']]
        for g in sorted(games, key=lambda g: alpha_key(g['title'])):
            intro = g['intro'].replace('{lore}', g.get('lore', ''))
            kind = g.get('component', 'iso-darts')
            if kind == 'minari':
                game = json.load(open(os.path.join(CONTENT, g['data']), encoding='utf-8'))
                inner, about = minari_html(game, g['id'], self.entry_info, g.get('save', '')), minari_summary(game)
                inner = play_sideways_html(g['title'], inner)
            elif kind == 'iso-darts':
                game = json.load(open(os.path.join(CONTENT, g['data']), encoding='utf-8'))
                inner = play_sideways_html(g['title'], iso_darts_html(game, g['title'], g['id'], g.get('save', ''), heading=False))
                about = (f'An interactive darts game in the browser, played as {game["players"]["you"]["name"]} against '
                         f'{game["players"]["rival"]["name"]}: {len(game["script"])} lines of dialogue from Vol 2, then a '
                         f'{game["roundSeconds"]}-second round with {game["dartsPerPlayer"]} darts each.')
            elif kind == 'picture-quiz':
                inner, about = self.picture_quiz_html(g), ''
                css += ['/css/pixel-bagarisa.css']
            elif kind == 'trivia':
                inner, about = self.trivia_html(g), ''
                css += ['/css/pixel-bagarisa.css']
            elif kind == 'stroke-practice':
                inner, about = self.vraki_practice_html(g), ''
            elif kind == 'badge-maker':  # the same one as on its own page (tools/badge_maker.py)
                inner, about = badge_maker.maker(self, sys.modules[__name__], own_page=False), f'[{badge_maker.T["words"]["own_page"]}]({badge_maker.URL}index.md)'
            elif kind == 'link':  # a game on a site of its own (#398): the intro and a button out, nothing saved here
                url = CFG[g['url']]
                inner = f'<p class="playground-out"><a class="btn primary" href="{esc(url)}" rel="noopener">{esc(g["button"])} ↗</a></p>'
                about = f'[{g["button"]}]({url})'
            if kind != 'link':
                comp = {'picture-quiz': 'quiz-card', 'trivia': 'quiz-card'}.get(kind, kind)
                css.append(f'/css/{comp}.css'); js.append(f'/js/{comp}.js')
            tabs.append(fast_tab_html(g['title'], f'<p class="playground-intro">{intro}</p>{inner}', id=g['id'], bit=g['n']))
            md += [f'## {g["title"]}', '', re.sub(r'<a href="([^"]+)">([^<]+)</a>', r'[\2](\1)', intro), '']
            if about:
                md += [about, '']
            if kind != 'badge-maker':  # the search finds its own page
                p.search.append({'t': g['title'], 'u': f'/playground/#{g["id"]}', 's': pg['title'], 'x': re.sub(r'<[^>]+>', '', intro), 'b': False})
        game_keys = ' '.join(sv['key'] for sv in CFG.get('saves', []) if sv.get('game'))
        p.html = '\n'.join([
            f'<h1>{esc(pg["title"])}</h1>', f'<p class="lead">{esc(pg["blurb"])}</p>',
            f'<p class="playground-note">{esc(pg["note"])}</p>',
            f'<div class="playground" data-fasttabs-share="open">',
            '<div class="fasttabs-toolbar">'
            f'<button type="button" data-fasttabs="open">{esc(pg["words"]["expand"])}</button>'
            f'<button type="button" data-fasttabs="close">{esc(pg["words"]["collapse"])}</button>'
            f'<button type="button" class="playground-delete" data-keys="{esc(game_keys)}">{esc(pg["words"]["delete"])}</button>'
            '</div>',
            f'<p class="playground-deleted" role="status" hidden>{esc(pg["words"]["deleted"])}</p>'
            f'<span class="playground-confirm" hidden>{esc(pg["words"]["confirm"])}</span>',
            ''.join(tabs), '</div>'])
        p.md_public = '\n'.join(md)
        p.extra_css = list(dict.fromkeys(css))
        p.extra_js = list(dict.fromkeys(js))
        p.search.append({'t': pg['title'], 'u': '/playground/', 's': 'About', 'x': pg['blurb'], 'b': False})
        self.add(p)

    def picture_quiz_html(self, g):
        """What in the World Is That? (#151): the Gallery's characters, races, beasts, fauna and flora, and the novel's
        subchapter illustrations, as picture questions. Facts are the first sentences of the public lore entries."""
        excluded = set(CFG.get('gallery_exclude', []))
        root = os.path.join(BTS, 'Illustrations')
        kinds = {'Characters': ('character', 'characters'), 'Races': ('race', 'races'), 'Beasts': ('beast', 'beasts'),
                 'Fauna': ('fauna', 'fauna'), 'Flora': ('flora', 'flora')}
        skip = re.compile(g.get('skip', r'Cover|Guild|Family Pic|Skin Red Veins'), re.I)
        entries = {}  # (topic, lower title) -> entry info
        for (topic, title), info in self.entry_info.items():
            entries[(topic, title.lower())] = (title, info)
        def lore_for(topic, name):
            hit = entries.get((topic, name.lower()))
            if not hit:  # characters: the lore title may carry the full name ("Eiri Sanbi Royal")
                for (tp, low), v in entries.items():
                    if tp == topic and low.split()[0] == name.lower():
                        hit = v
                        break
            return hit
        bank, answers, facts, seen = [], {}, [], set()
        for f in self.art.files:
            relp = os.path.relpath(f, BTS).replace(os.sep, '/')
            folder = os.path.relpath(os.path.dirname(f), root).split(os.sep)[0]
            if relp in excluded or folder not in kinds:
                continue
            stem = os.path.splitext(os.path.basename(f))[0]
            if skip.search(stem):
                continue
            kind, topic = kinds[folder]
            if kind == 'character':
                name = stem if stem.startswith('The ') else re.split(r'[\s(]', stem)[0]
                name = g.get('names', {}).get(name, name)  # a file name spelled differently from the lore
                group = name
            else:
                name = re.sub(r'\s*\(.*\)', '', stem)
                name = name[:1].upper() + name[1:]
                group = name
            key = f'{kind}:{slugify(name)}'
            info = self.media.file(f)
            hit = lore_for(topic, name.split(' and ')[0])
            answers.setdefault(key, {'key': key, 'name': name, 'kind': kind, 'group': f'{kind}:{slugify(group)}'})
            more = f'/lore/{topic}/#{hit[1]["anchor"]}' if hit else '/gallery/'
            bank.append({'answer': key, 'kind': kind, 'img': info['thumb'] if g.get('thumbs') else info['url'],
                         'alt': g['words']['alt'], 'more': more})
            if hit and hit[1].get('fact') and key not in seen:
                seen.add(key)
                facts.append({'key': key, 'text': hit[1]['fact']})
        for c in self.chapter_art:
            label = f'{c["vol"]} · {c["chapter"]}'
            key = f'chapter:{slugify(label)}'
            answers.setdefault(key, {'key': key, 'name': label, 'kind': 'chapter'})
            bank.append({'answer': key, 'kind': 'chapter', 'img': c['img'], 'alt': g['words']['alt'], 'more': c['page']})
        words = dict(g['words'])
        sprite = CFG['playground']['bagarisa']
        return quiz_card_html(bank, list(answers.values()), facts, g['chatter'], words=words,
                              helper=pixel_bagarisa_html(sprite, sprite['label']), helper_label=words['helperLabel'],
                              label=g['title'], save=g['save'], rounds=g.get('rounds', 10), hello=g.get('hello', ''))

    def trivia_html(self, g):
        """Out of This World Trivia (#151): 100 questions from content/trivia.json. Each one names the Legacy/Public
        doc and the line that answers it; the build checks the line is really there (never invent lore) and links
        the topic page that shows it."""
        data = json.load(open(os.path.join(CONTENT, g['data']), encoding='utf-8'))
        page_of = {}
        for t in CFG['topics']:
            for f in t.get('public', []):
                page_of.setdefault(f, f'/lore/{t["slug"]}/')
        page_of.update(data.get('pages', {}))
        bank = []
        for i, q in enumerate(data['questions']):
            src = os.path.join(PUB, q['source']) if not q['source'].startswith('Legacy/') else os.path.join(ROOT, q['source'])
            text = re.sub(r'\s+', ' ', re.sub(r'[*_\\]', '', open(src, encoding='utf-8').read()))
            if re.sub(r'\s+', ' ', q['line']) not in text:
                raise SystemExit(f'content/trivia.json question {i + 1}: its line isn\'t in {q["source"]}: {q["line"]!r}')
            more = q.get('more') or page_of.get(q['source'])
            if not more:
                raise SystemExit(f'content/trivia.json question {i + 1}: no page shows {q["source"]}; add it to "pages"')
            bank.append({'id': hashlib.sha1(q['q'].encode()).hexdigest()[:8], 'q': q['q'], 'options': q['options'], 'right': q['right'], 'more': more})
        sprite = CFG['playground']['bagarisa']
        words = dict(g['words'])
        return quiz_card_html(bank, words=words, helper=pixel_bagarisa_html(sprite, sprite['label']),
                              helper_label=words['helperLabel'], chatter=g['chatter'], label=g['title'], save=g['save'],
                              rounds=g.get('rounds', 10), track_seen=True, hello=g.get('hello', ''))

    def vraki_practice_html(self, g):
        """Vraki Writing Practice (#151): the characters and words in the "practice" list, drawn on the reusable
        stroke-practice component from content/vraki-strokes.json. The guide is the Vraki typeface itself."""
        data = json.load(open(os.path.join(CONTENT, g['data']), encoding='utf-8'))
        data = {'grid': data['grid'], 'glyphs': data['glyphs']}
        w = g['words']
        groups = []
        for grp in g['practice']:
            opts = ''.join(f'<option value=" ">{esc(w["space"])}</option>' if v == ' ' else
                           f'<option value="{esc(v)}" translate="no">{esc(v)}</option>' for v in grp['items'])
            groups.append(f'<optgroup label="{esc(grp["label"])}" data-k="grp{len(groups)}">{opts}</optgroup>')
        # group names are attributes the translations can't reach, so the script sets them from the strings
        w = dict(w, **{f'grp{i}': grp['label'] for i, grp in enumerate(g['practice'])})
        strings = ''.join(f'<span data-k="{k}">{esc(v)}</span>' for k, v in w.items())
        return (f'<div class="stroke-practice" data-stroke-practice data-save="{esc(g["save"])}" data-font="Vraki">'
                '<div class="stroke-practice__bar">'
                f'<label><span>{esc(w["pick"])}</span> <select class="stroke-practice__pick">{"".join(groups)}</select></label>'
                f'<button type="button" class="stroke-practice__next">{esc(w["next"])}</button>'
                f'<fieldset class="stroke-practice__mode"><legend>{esc(w["mode"])}</legend>'
                f'<label><input type="radio" name="{esc(g["id"])}-mode" value="trace" checked> <span>{esc(w["trace"])}</span></label>'
                f'<label><input type="radio" name="{esc(g["id"])}-mode" value="memory"> <span>{esc(w["memory"])}</span></label></fieldset></div>'
                f'<div class="stroke-practice__paper"><canvas class="stroke-practice__canvas" role="img" aria-label="{esc(w["canvasLabel"])}"></canvas></div>'
                '<div class="stroke-practice__tools">'
                f'<button type="button" class="stroke-practice__undo">{esc(w["undo"])}</button>'
                f'<button type="button" class="stroke-practice__clear">{esc(w["clear"])}</button>'
                f'<button type="button" class="stroke-practice__show">{esc(w["show"])}</button>'
                f'<button type="button" class="stroke-practice__check">{esc(w["check"])}</button></div>'
                '<div class="stroke-practice__result" aria-live="polite" hidden><span class="stroke-practice__score"></span>'
                '<span class="stroke-practice__rating"></span><ul class="stroke-practice__parts"></ul><p class="stroke-practice__tip"></p></div>'
                f'<div class="stroke-practice__strings" hidden>{strings}</div>'
                f'<script type="application/json" class="stroke-practice__data">{json.dumps(data, separators=(",", ":"))}</script></div>')

    def build_404(self):
        """GitHub Pages answers every missing address with /404.html, however deep, so every link starts at the root.
        Pixel Deo shrugs beside the words (#512, from the template's 404 page). write() also makes /<lang>/404.html,
        and LOST_SCRIPT swaps that language's words in for an address inside a language (/ja/nope/)."""
        p = Page('/404.html', 'Page not found', 'Home')
        codes = ' '.join(l['code'] for l in i18n.languages(CFG))
        p.html = (f'<section class="lost" data-lost data-lost-langs="{codes}">'
                  + pixel_deo.shrug_deo_html('Pixel Deo in his yellow robes and crown hat, shrugging')
                  + '<div><p class="lost-code" aria-hidden="true" translate="no">404</p><h1>Lost in Endlessfog</h1>'
                  '<p>That page does not exist.</p>'
                  '<p class="lost-links"><a class="btn primary" href="/">Take me home</a><a class="btn" href="/search/">Search the site</a></p>'
                  '</div></section>' + LOST_SCRIPT)
        p.extra_css = ['/css/shrug-deo.css']
        self.add(p)

    # ---- output
    def write(self):
        # translations (tools/i18n.py): every page is also written once per language, from content/i18n/<lang>/
        langs = [(l['code'], i18n.load_meta(l['code']), i18n.load_store(l['code'])) for l in i18n.languages(CFG)]
        inv = {'pages': {}}
        self.lang_ready = []  # (code, url) pairs translated enough to offer
        self.lang_twins = {}  # code -> [(page, translated title)] that got a Markdown twin
        for p in self.pages:
            if p.url.endswith('.html'):
                path = os.path.join(self.out, p.url.lstrip('/'))
            else:
                path = os.path.join(self.out, p.url.lstrip('/'), 'index.html')
            os.makedirs(os.path.dirname(path), exist_ok=True)
            en = page_html(p)
            if p.url == '/404.html' and langs:
                # #512: the 404 page in each language as /<lang>/404.html. GitHub only ever serves the English one;
                # its LOST_SCRIPT fetches a copy for its words. Not listed anywhere, so no data-langs or alternates.
                inv['pages'][p.url] = {'section': p.section, 'segments': i18n.inventory(en, p.url, p.section)}
                open(path, 'w', encoding='utf-8').write(with_base(en))
                for code, meta, store in langs:
                    lp = os.path.join(self.out, code, '404.html')
                    os.makedirs(os.path.dirname(lp), exist_ok=True)
                    open(lp, 'w', encoding='utf-8').write(with_base(i18n.translate_page(en, p.url, code, meta, store, CFG['base_url'])[0]))
            elif p.url.endswith('.html') or not langs:
                open(path, 'w', encoding='utf-8').write(with_base(en))
            else:
                inv['pages'][p.url] = {'section': p.section, 'segments': i18n.inventory(en, p.url, p.section)}
                cov, outs = {}, {}
                for code, meta, store in langs:
                    outs[code], cov[code] = i18n.translate_page(en, p.url, code, meta, store, CFG['base_url'])
                open(path, 'w', encoding='utf-8').write(with_base(i18n.head_extras(en, p.url, cov, CFG['base_url'])))
                for code, meta, _ in langs:
                    lp = os.path.join(self.out, code, p.url.lstrip('/'), 'index.html')
                    os.makedirs(os.path.dirname(lp), exist_ok=True)
                    html_out = outs[code]
                    if cov[code] >= i18n.INDEX_COVERAGE and listed(p):
                        self.lang_ready.append((code, p.url))
                        # a page translated enough to offer also gets a Markdown twin in its language
                        title = self.write_translated_twin(code, meta, p, html_out)
                        self.lang_twins.setdefault(code, []).append((p, title))
                        html_out = html_out.replace(f'href="{p.url}index.md"', f'href="/{code}{p.url}index.md"')
                    open(lp, 'w', encoding='utf-8').write(with_base(i18n.head_extras(html_out, p.url, cov, CFG['base_url'], this_code=code)))
            if listed(p):
                files = page_md_files(p)
                p.md_parts = [name for name in files if name != 'index.md']
                for name, text in files.items():
                    open(os.path.join(os.path.dirname(path), name), 'w', encoding='utf-8').write(text)
        if langs:
            os.makedirs(i18n.CACHE, exist_ok=True)
            json.dump(inv, open(i18n.INVENTORY, 'w', encoding='utf-8'), ensure_ascii=False)
        # search index
        idx = [s for p in self.pages for s in p.search]
        # a heading that repeats across many entries ("Economic Value", "Food/Drink", "None") is a field of the
        # docs' template, not a term anyone searches for, so only the rarer headings inside entries are kept
        sub_count = Counter(norm(s['t']) for s in idx if s.get('sub'))
        idx = [s for s in idx if not s.get('sub') or (sub_count[norm(s['t'])] < SUB_HEADING_MAX
                                                       and norm(s['t']) not in ('none', 'tbd', 'na'))]
        for s in idx:
            s.pop('sub', None)
        os.makedirs(os.path.join(self.out, 'data'), exist_ok=True)
        json.dump(idx, open(os.path.join(self.out, 'data', 'search.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
        plan = i18n.search_plan(idx, inv) if langs else None
        for code, meta, store in langs:   # the same index in each language, from the translations its pages already use
            json.dump(i18n.translate_search(idx, plan, store), open(os.path.join(self.out, 'data', f'search.{code}.json'), 'w', encoding='utf-8'),
                      ensure_ascii=False, separators=(',', ':'))
        json.dump(self.glossary, open(os.path.join(self.out, 'data', 'glossary.json'), 'w'), ensure_ascii=False, indent=1)
        if self.families:   # every family tie with its layer and sources, and how names work (#235)
            json.dump(self.families.data_json(), open(os.path.join(self.out, 'data', 'families.json'), 'w'), ensure_ascii=False, indent=1)
            global LLMS_BEFORE
            LLMS_BEFORE = self.families.for_ai()
        imgs = []
        for k, v in self.media.info.items():
            a = ALT.get(v['src'], {})
            imgs.append({'source': v['src'], 'url': CFG['base_url'] + v['url'], 'thumb': CFG['base_url'] + v['thumb'],
                         'width': v.get('w'), 'height': v.get('h'),
                         'alt': a.get('alt') or default_alt(v['src']), 'alt_written_by': 'AI (Claude)' if a.get('alt') else 'generated from file name'})
        imgs.sort(key=lambda i: i['source'])
        json.dump(imgs, open(os.path.join(self.out, 'data', 'images.json'), 'w'), ensure_ascii=False, indent=1)
        pages = [{'url': CFG['base_url'] + p.url, 'markdown': CFG['base_url'] + p.url + 'index.md', 'title': p.title,
                  'section': p.section, 'spoilers': p.layer == 'bts', 'sources': p.sources} for p in self.pages if listed(p)]
        json.dump(pages, open(os.path.join(self.out, 'data', 'pages.json'), 'w'), ensure_ascii=False, indent=1)
        bundles = write_llms(self.out, self.pages, getattr(self, 'lang_twins', {}))
        write_sitemap(self.out, self.pages, getattr(self, 'lang_ready', []), bundles, getattr(self, 'lang_twins', {}))
        open(os.path.join(self.out, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {CFG["base_url"]}/sitemap.xml\n')
        # static assets
        for sub in ('css', 'js', 'fonts'):
            src = os.path.join(SITE_SRC, sub)
            if os.path.isdir(src):  # site/fonts/source holds the fonts' originals, which the site never loads (tools/fonts.py)
                shutil.copytree(src, os.path.join(self.out, sub), dirs_exist_ok=True, ignore=shutil.ignore_patterns('source'))
        os.makedirs(os.path.join(self.out, 'fonts'), exist_ok=True)
        shutil.copyfile(os.path.join(BTS, 'Logo and Font', 'VrakiHusbandOutWorldSeries-Rg.woff2'), os.path.join(self.out, 'fonts', 'vraki.woff2'))
        lic = os.path.join(BTS, 'Logo and Font', 'LICENSE.md')
        if os.path.exists(lic):  # the Vraki typeface license asks for it to travel with the font
            shutil.copyfile(lic, os.path.join(self.out, 'fonts', 'VRAKI-FONT-LICENSE.md'))
        em = self.media.file(os.path.join(BTS, 'Illustrations', 'Emblems', 'Forway city emblem.png'))
        moved = list(CFG.get('redirects', {}).items())
        moved += [(f'/{l["code"]}{o}', i18n.lang_url(n, l['code'])) for l in i18n.languages(CFG) for o, n in CFG.get('redirects', {}).items()]
        for old, new in moved:
            new = CFG.get(new, new)   # "atlas_url": one of the addresses at the top of content/site.json
            # pages that moved: a tiny page that forwards old links (bookmarks, search results) to the new address, here or on another site
            path = os.path.join(self.out, old.lstrip('/'), 'index.html')
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, 'w', encoding='utf-8').write(with_base(
                f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{CFG["base_url"] if new.startswith("/") else ""}{new}">'
                f'<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={new}">'
                f'<p>This page moved to <a href="{new}">{new}</a>.</p>'))
        open(os.path.join(self.out, '.nojekyll'), 'w').write('')
        for f in root_files():
            shutil.copyfile(os.path.join(ROOT, f), os.path.join(self.out, f))  # byte for byte
        return em

def css_colors(theme, *names):
    """Colour values from site/css/site.css (html[data-theme="<theme>"] { --name: value; }), so pages the
    build writes outside the stylesheet (the offline page) use the same palette without a copy of it."""
    css = open(os.path.join(SITE_SRC, 'css', 'site.css'), encoding='utf-8').read()
    block = re.search(r'html\[data-theme="%s"\]\s*\{([^}]*)\}' % re.escape(theme), css).group(1)
    return [re.search(r'--%s:\s*([^;]+);' % re.escape(n), block).group(1).strip() for n in names]

def root_files():
    """Files at the repo root that are published unchanged at the site's root: CNAME (custom domain) and
    Google Search Console's verification file (google<code>.html). Never remove the Google file: Search
    Console checks it again from time to time, and the site stops being verified without it."""
    return [f for f in sorted(os.listdir(ROOT))
            if f == 'CNAME' or re.fullmatch(r'google[0-9a-f]+\.html', f)]

def _renumber(html_text, anchor, n, new_anchor):
    """Rename the (n+1)-th id="anchor" in the page to new_anchor."""
    parts = html_text.split(f'id="{anchor}"')
    if len(parts) <= n + 1:
        return html_text
    return f'id="{anchor}"'.join(parts[:n + 1]) + f'id="{new_anchor}"' + f'id="{anchor}"'.join(parts[n + 1:])

def glyph_grids(html_text, entry):
    """Turn the docs' glyph tables (a row of labels, then a row of hand-drawn glyphs, repeated) into tiles:
    the hand-drawn glyph, its English letter, and the same letter in the Vraki typeface (like the Vraki app's site)."""
    def table(m):
        rows = re.findall(r'<tr>(.*?)</tr>', m.group(0), re.S)
        cells = [re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, re.S) for r in rows]
        tiles = []
        for labels, glyphs in zip(cells[0::2], cells[1::2]):
            for lab, g in zip(labels, glyphs):
                label = html.unescape(re.sub(r'<[^>]+>', '', lab)).strip()
                if not label or '<img' not in g:
                    continue
                typed = label.rstrip('*').split(' (')[0]
                font = '' if label.lower() == 'space' or '(' in label else typed
                g = re.sub(r'alt="[^"]*"', f'alt="{esc("Hand-drawn Vraki " + ("sign for " if not label.isalnum() else "") + label)}"', g)
                tiles.append(f'<figure class="glyph">{g}<figcaption class="keep-latin"><span class="glyph-latin">{esc(label)}</span>'
                             + (f'<span class="glyph-font" aria-hidden="true" translate="no" title="{esc(typed)} in the Vraki typeface">{esc(font)}</span>' if font else '')
                             + '</figcaption></figure>')
        if not tiles:
            return m.group(0)
        return f'<div class="glyph-grid" role="list" aria-label="{esc(entry)}">' + ''.join(tiles).replace('<figure class="glyph">', '<figure class="glyph" role="listitem">') + '</div>'
    return re.sub(r'<table>.*?</table>', table, html_text, flags=re.S)

def scribe_html():
    """A live 'write it in Vraki' box. Vraki is written letter for letter with English, so the typeface does the work."""
    return ('<div class="scribe keep-latin"><label for="scribe-in">Type anything in English to see it written in the Vraki typeface, letter for letter:</label>'
            '<input id="scribe-in" type="text" value="Be Awesome! Do Better!" maxlength="80" autocomplete="off" spellcheck="false">'
            '<div class="scribe-out" id="scribe-out" aria-live="polite" translate="no">Be Awesome! Do Better!</div>'
            '<p class="muted">The tiles below are the author\'s hand-drawn originals. The blue symbol next to each letter is the same letter in the finished Vraki typeface.</p></div>')

def one_paragraph_per_line(lines):
    """Novel text: every line of prose is its own paragraph.

    The manuscripts end most lines with a hard line break ("  " or "\\"), which Markdown turns into one long
    paragraph with <br>s inside, so only its first line got the paragraph indent. Splitting them gives
    every paragraph the same indent, like a printed book.
    """
    text = '\n'.join(lines).strip()
    return re.sub(r'(?:[ \t]{2,}|\\)\n(?=\S)', '\n\n', text)

def roman(s):
    vals = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}
    s = s.lower(); total = 0
    for i, ch in enumerate(s):
        v = vals[ch]
        total += -v if i + 1 < len(s) and vals[s[i + 1]] > v else v
    return total

SERIES_PAGE = 'webcomic.md'  # the old blog's "Graphic/Light Novel Series" page (its file name is swapped with the Webcomic page's)

def series_info():
    """Per-volume blurb, size and store links from the old blog's series page, keyed by norm(volume title)."""
    meta, intro, secs = parse_public(SERIES_PAGE)
    out = {'vols': {}}
    for s_ in secs:
        md = s_['md']
        if s_['heading'].lower().startswith('arc'):
            img = first_image(md)
            out['arc'] = {'title': s_['heading'].replace('  ', ' '), 'img': img,
                          'blurb': strip_images(md).strip()}
            continue
        if not s_['heading'].lower().startswith('vol'):
            continue
        blocks = re.split(r'^\*\*(Chapters|Vol Size|Store Links)\*\*\s*$', md, flags=re.M)
        d = {'blurb': blocks[0].strip()}
        for k, val in zip(blocks[1::2], blocks[2::2]):
            val = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', val).strip()
            if k == 'Vol Size' and val.strip('? '):
                # pages and illustrations only; the author dropped the word counts ("~51,000 words, " / "~39,000, ")
                size = re.sub(r'^~?\s*[\d,.]+\s*(?:k\b)?\s*(?:words)?\s*,?\s*', '', val).rstrip('.').strip()
                if size:
                    d['size'] = size
            if k == 'Store Links':
                links = re.findall(r'\[([^\]]+)\]\((https?://[^)]+)\)', val)
                if links:
                    d['stores'] = links
        out['vols'][norm(s_['heading'])] = d
    return out

def store_links_html(links):
    """The eBook stores as a labelled group of buttons."""
    return ('<div class="buy-group" role="group" aria-label="Buy the eBook"><span class="buy-label">Buy the eBook!</span>'
            + ''.join(f'<a class="btn store" href="{esc(u)}" rel="noopener">{esc(t)}</a>' for t, u in links) + '</div>')

def lede_text():
    """How far along Arc #1 is: the published volumes, plus any volume still being written."""
    n, up = len(CFG['volumes']), CFG.get('upcoming_volumes', [])
    words = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six'}
    if not up:
        return f'Arc #1, *Dubious Contract*, is complete in {words.get(n, n)} volumes. Read every chapter here, with every subchapter illustration.'
    u = up[0]
    return (f'Arc #1, *Dubious Contract*, has {words.get(n + len(up), n + len(up))} volumes. Vols 1 to {n} are complete: read every chapter here, '
            f'with every subchapter illustration. {u["title"].split(" - ")[0]}, *{u["title"].split(" - ", 1)[-1]}*, is a work in progress ({u["status"][0].lower() + u["status"][1:]}).')

def lede_html():
    return '<p class="lede">' + re.sub(r'\*([^*]+)\*', r'<em>\1</em>', esc(lede_text())) + '</p>'

def amazon_note():
    return (f'<aside class="support-note">Reading for free is fine by the author. If you want the eBook, '
            f'<a href="{CFG["amazon_url"]}" rel="noopener">please support the series by getting it on Amazon</a>.</aside>')

def bts_gate(why):
    return (f'<div class="layer public-only gate"><p><strong>Behind The Scenes only.</strong> {esc(why)}</p>'
            '<button class="btn" data-go-bts>Show Behind The Scenes</button></div>')

# --------------------------------------------------------------------------- templates

# The header's main menu: Home first, then the rest A to Z by label (#163).
NAV = [('Home', '/')] + sorted([('Blog', '/blog/'), ('Gallery', '/gallery/'), ('Glossary', '/glossary/'), ('Novel', '/novel/'),
                                ('Playground', '/playground/'), ('Webcomic', '/webcomic/'), ('World Lore', '/lore/'),
                                ('Interactive World Map', CFG['atlas_url'], 'rel="noopener"'), ('Tech Specs', '/tech-specs/')]   # Tech Specs: #485
                               + ([((CFG.get('calendar') or {}).get('title', 'Vraki Calendar'), (CFG.get('calendar') or {}).get('url', '/lore/calendar/'))]
                                  if CFG.get('calendar') else []),   # the Vraki Calendar's own entry (#210)
                               key=lambda item: alpha_key(item[0])) \
    + [("The Writers' Room", '/writers-room/', 'data-ask-bts')]   # last, set apart: in the Behind The Scenes colour, and it asks first

def nav_menu_html(items, current_url, label='Main', menu='Menu', cls=''):
    """Reusable component: the site's main menu (script site/js/nav-menu.js, styles site/css/nav-menu.css), #155.
    A row of links while they fit; when they don't, one button with the current page's name and a ▾ that drops down
    every link. The script measures the menu, so there's no fixed breakpoint (#165); without JavaScript, 640px and
    narrower get the drop-down. The drop-down is a <details>, so it works without JavaScript. Ported from Deovandski/Deovandski
    (NavMenu.astro), the header standard of Deovandski-repo-template#23; same class names as vraki-windows' copy.

      nav_menu_html([('Novel', '/novel/'), ('Blog', '/blog/')], '/blog/2014-05-01/')

    items:       [(label, href)], or (label, href, attributes) for a link with something of its own (data-ask-bts: it asks
                 before it switches to Behind The Scenes, site/js/app.js). The link whose href starts the page's URL is the current page (aria-current="page",
                 and its label is the phone button's text).
    current_url: the page's own URL, without the base path or language folder (Page.url).
    label:       the menu's name for screen readers. menu: the button's text when no link is current (the home page).
    Every word is in this markup, so the translations cover it."""
    # the longest link that starts the page's URL wins, so /lore/calendar/ is its own page and not "World Lore" (#171)
    here = max(((t, u) for t, u, *_ in items if u != '/' and current_url.startswith(u)), key=lambda item: len(item[1]), default=None) or \
        next(((t, u) for t, u, *_ in items if u == current_url), None)
    def links():
        return ''.join(f'<li><a href="{u}"{"".join(" " + a for a in own)}{' aria-current="page"' if here and u == here[1] else ''}>{esc(t)}</a></li>'
                       for t, u, *own in items)
    return (f'<nav class="navmenu{" " + cls if cls else ""}" aria-label="{esc(label)}" data-navmenu>'
            f'<ul class="navmenu__row">{links()}</ul>'
            '<details class="navmenu__drop"><summary>'
            f'<span class="navmenu__here">{esc(here[0] if here else menu)}</span>'
            '<span class="navmenu__caret" aria-hidden="true">▾</span></summary>'
            f'<ul class="navmenu__list">{links()}</ul></details></nav>')

def lang_options():
    """The Language choices, each written in its own language (never translated)."""
    opts = ['<option value="en" lang="en" translate="no">English</option>']
    for l in i18n.languages(CFG):
        m = i18n.load_meta(l['code'])
        opts.append(f'<option value="{l["code"]}" lang="{m.get("html_lang", l["code"])}" translate="no">{esc(m.get("name", l["code"]))}</option>')
    return ''.join(opts)

LOADER_HTML = ''  # set in main() from "loader" in content/site.json (#149)
TIME_KEEPER_HTML = ''  # set in main() from "time_keeper" in content/site.json (#202): the pocket watch on every page
CASTLE_MOOD_HTML = ''  # set in main() from "castle_mood" in content/site.json (#464): the mood meter on every page
TIME_HUNKS = set()  # the half timehunks' names, so the Story Chronology's Time cells can open the Time Keeper

# The 404 page's words in the reader's language (#512, after the template's src/pages/404.astro). For an address inside a
# language (/ja/nope/), or with a language chosen in Settings, it fetches /<lang>/404.html and puts that copy's words
# (and links into that language) in place. With no copy, or no script, the English words stay.
LOST_SCRIPT = (
    '<script>(function(){var d=document.documentElement.dataset,b=d.base||"",el=document.querySelector("[data-lost]");'
    'if(d.lang||!el)return;var ok=(el.dataset.lostLangs||"").split(" "),f=location.pathname.slice(b.length).split("/")[1],w="";'
    'if(ok.indexOf(f)>=0)w=f;else try{w=JSON.parse(localStorage.getItem("hoow")||"{}").lang||""}catch(e){}'
    'if(!w||ok.indexOf(w)<0)return;fetch(b+"/"+w+"/404.html").then(function(r){return r.ok?r.text():Promise.reject()})'
    '.then(function(h){var p=new DOMParser().parseFromString(h,"text/html"),n=p.querySelector("[data-lost]");if(!n)return;'
    'document.title=p.title;n.lang=p.documentElement.lang;n.dir=p.documentElement.dir;'
    'el.replaceWith(document.importNode(n,true))}).catch(function(){})})()</script>')


def page_html(p):
    title = p.title if p.url == '/' else f'{p.title} · {CFG["short_title"]}'
    toc = ''
    if p.toc:
        items = []
        for anchor, t, layer, kind in p.toc:
            items.append(f'<li class="layer {layer} toc-{kind}"><a href="#{anchor}">{esc(t)}</a></li>')
        allbts = all(layer == 'bts' for _, _, layer, _ in p.toc)
        toc = f'<nav class="toc{" layer bts" if allbts else ""}" aria-label="On this page"><p class="toc-title">On this page</p><ul>{"".join(items)}</ul></nav>'
    pager = ''
    if p.prev or p.next:
        pager = '<nav class="pager">' + (f'<a class="prev" href="{p.prev.url}">← {esc(p.prev.title.split(" · ")[0])}</a>' if p.prev else '<span></span>') + \
                (f'<a class="next" href="{p.next.url}">{esc(p.next.title.split(" · ")[0])} →</a>' if p.next else '<span></span>') + '</nav>'
    head_title = ''
    if p.section == 'World Lore' and p.url != '/lore/':
        head_title = f'<header class="page-head"><p class="vraki-overline" aria-hidden="true" translate="no">{esc(p.title)}</p><h1>{esc(p.title)}</h1></header>'
    jsonld = f'<script type="application/ld+json">{json.dumps(p.jsonld, ensure_ascii=False)}</script>' if p.jsonld else ''
    srcs = ''
    if p.sources:
        srcs = '<p class="page-sources"><span>Built from:</span> ' + ', '.join(f'<a href="{GH_BLOB}{quote(s)}" translate="no">{esc(s)}</a>' for s in p.sources) + '</p>'
    md_link = f'<link rel="alternate" type="text/markdown" href="{p.url}index.md">' if listed(p) else ''
    if p.noindex:
        md_link = '<meta name="robots" content="noindex, nofollow">'
    return f'''<!doctype html>
<html lang="en" data-mode="public" data-theme="dark" data-base="{BASE}"{' data-layout="' + p.layout + '"' if getattr(p, 'layout', '') else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(p.desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(p.desc)}">
<meta property="og:type" content="{'book' if p.section == 'Light Novel' else 'website'}">
<meta property="og:url" content="{CFG['base_url']}{p.url}">
<meta property="og:site_name" content="{esc(CFG['short_title'])}">
{link_preview_tags()}
<link rel="canonical" href="{CFG['base_url']}{p.url}">
{md_link}
<link rel="icon" href="/media/favicon.png">
{pwa.head_tags(CFG['app']['theme_color']) if CFG.get('app') else ''}
<script>try{{var s=JSON.parse(localStorage.getItem('hoow')||'{{}}');var d=document.documentElement;if(s.mode)d.dataset.mode=s.mode;if(s.theme)d.dataset.theme=s.theme;if(s.vraki&&!d.dataset.lang)d.classList.add('vraki');if(s.size)d.style.setProperty('--fs',s.size+'px');
if(!d.dataset.lang){{var ok=(d.dataset.langs||'').split(' '),w=s.lang,n=navigator.languages||[navigator.language||''];for(var i=0;i<n.length&&!w;i++){{var c=String(n[i]).toLowerCase().split('-')[0];if(c==='en'||ok.indexOf(c)>=0)w=c}}var b=d.dataset.base||'',p=location.pathname.slice(b.length),f=p.split('/')[1];if(ok.indexOf(f)>=0)p=p.slice(f.length+1);if(w&&w!=='en'&&w!==f&&ok.indexOf(w)>=0){{location.replace(b+'/'+w+p+location.search+location.hash)}}}}}}catch(e){{}}</script>
<link rel="stylesheet" href="{asset('/css/site.css')}">
<link rel="stylesheet" href="{asset('/css/photo-viewer.css')}">
<link rel="stylesheet" href="{asset('/css/install-app.css')}">
<link rel="stylesheet" href="{asset('/css/share-page.css')}">
<link rel="stylesheet" href="{asset('/css/nav-menu.css')}">
{f'<link rel="stylesheet" href="{asset("/css/time-keeper.css")}">' if TIME_KEEPER_HTML else ''}
{f'<link rel="stylesheet" href="{asset("/css/castle-mood.css")}">' if CASTLE_MOOD_HTML else ''}
{f'<link rel="stylesheet" href="{asset("/css/pixel-loader.css")}">' if CFG.get('loader') else ''}
{''.join(f'<link rel="stylesheet" href="{asset(c)}">' for c in getattr(p, 'extra_css', []) + (['/css/video.css'] if 'class="hv-video"' in p.html else []))}
{jsonld}
</head>
<body{' class="' + p.body_class + '"' if p.body_class else ''}>
{LOADER_HTML}
<a class="skip" href="#main">Skip to content</a>
<header class="topbar keep-latin">
  <a class="brand" href="/" title="#HusbandOutWorld" translate="no"><img class="brand-mark" src="/media/forway-emblem.png" alt="#HusbandOutWorld" width="30" height="30"></a>
  {nav_menu_html(NAV, p.url, cls="mainnav")}
  <div class="controls">
    <form class="searchbox" action="/search/" role="search"><input name="q" type="search" placeholder="Search" aria-label="Search the site"></form>
    <a class="search-link" href="/search/" aria-label="Search the site"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></a>
    <button class="mode-switch" type="button" role="switch" aria-checked="false" title="Switch between Public and Behind The Scenes">
      <span class="mode-public">Public</span><span class="knob" aria-hidden="true"></span><span class="mode-bts">Behind The Scenes</span>
    </button>
    <button class="settings-btn" type="button" aria-haspopup="dialog" aria-label="Settings" title="Settings"><svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true"><path fill="currentColor" d="M19.4 13a7.6 7.6 0 0 0 0-2l2.1-1.6a.5.5 0 0 0 .1-.6l-2-3.5a.5.5 0 0 0-.6-.2l-2.5 1a7.5 7.5 0 0 0-1.7-1l-.4-2.6a.5.5 0 0 0-.5-.5h-4a.5.5 0 0 0-.5.4l-.4 2.7c-.6.2-1.2.6-1.7 1l-2.5-1a.5.5 0 0 0-.6.2l-2 3.5a.5.5 0 0 0 .1.6L4.6 11a7.6 7.6 0 0 0 0 2l-2.1 1.6a.5.5 0 0 0-.1.6l2 3.5c.1.2.4.3.6.2l2.5-1c.5.4 1.1.8 1.7 1l.4 2.6c0 .3.2.5.5.5h4c.3 0 .5-.2.5-.4l.4-2.7c.6-.2 1.2-.6 1.7-1l2.5 1c.2.1.5 0 .6-.2l2-3.5a.5.5 0 0 0-.1-.6L19.4 13ZM12 15.5a3.5 3.5 0 1 1 0-7 3.5 3.5 0 0 1 0 7Z"/></svg></button>
  </div>
</header>
<div class="mode-banner layer bts keep-latin">Behind The Scenes is on: pages include the author's full notes and spoilers.</div>
<main id="main" class="{'has-toc' if toc else ''}{' toc-bts-only' if toc and all(l == 'bts' for _, _, l, _ in p.toc) else ''}">
  {toc}
  <article class="content">
    {head_title}
    {p.html}
    {pager}
    {srcs}
  </article>
</main>
<footer class="footer keep-latin">
  <p>© {CFG['author']}. Art by {' and '.join(CFG['artists'])}. <em>A Husband Out of This World</em> and #HusbandOutWorld are trademarks of {CFG['author']}. Licensed under <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>.
  Vraki typeface © 2024 Deovandski Skibinski Junior, https://husbandoutworld.com/ (<a href="/fonts/VRAKI-FONT-LICENSE.md">font license</a>).</p>
  <p>Monetized videos and posts about the series are welcome; other commercial use needs approval: <a href="https://www.linkedin.com/in/deovandski/">LinkedIn</a> or <a href="mailto:Deovandski@outlook.com">Deovandski@outlook.com</a>. <a href="{CFG['repo_url']}/blob/main/LICENSE.md#permissions-beyond-the-license">Permissions</a></p>
  <p><span>This site was built with AI assistance from the author's originals.</span> <a href="/about/ai-disclosure/">AI disclosure</a> · <a href="/tech-specs/">Tech Specs</a> · <a href="{CFG['repo_url']}">GitHub</a> · <a href="/llms.txt">llms.txt</a> · <a href="{p.url if listed(p) else '/'}index.md">This page as Markdown</a></p>
  <p class="ai-files">Full text for AI tools: <a href="/llms-full.txt">llms-full.txt</a> · <a href="/llms-full-bts.txt">llms-full-bts.txt</a> (spoilers)</p>
</footer>
<dialog id="spoiler-dialog" class="keep-latin">
  <form method="dialog">
    <h2>Ready for spoilers?</h2>
    <p>Behind The Scenes shows everything: the author's full notes, secrets, and story notes for arcs that haven't been released.</p>
    <p data-ask="room" hidden>The Writers' Room is part of Behind The Scenes. Do you want to switch to Behind The Scenes?</p>
    <div class="dialog-actions"><button value="cancel" class="btn">Keep it Public</button><button value="ok" class="btn primary" data-ask="mode">Show me everything</button><button value="ok" class="btn primary" data-ask="room" hidden>Yes, take me there</button></div>
  </form>
</dialog>
<dialog id="settings-dialog" class="keep-latin">
  <form method="dialog">
    <div class="settings-head"><h2>Settings</h2><button class="settings-close" value="close" aria-label="Close" title="Close"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M6.4 5 12 10.6 17.6 5 19 6.4 13.4 12l5.6 5.6-1.4 1.4-5.6-5.6L6.4 19 5 17.6l5.6-5.6L5 6.4 6.4 5Z"/></svg></button></div>
    <label class="setting"><span>Language</span><select data-setting="lang">{lang_options()}</select></label>
    <p class="setting-link"><a href="{CFG.get('i18n_issue_url', CFG['repo_url'] + '/issues/50')}" rel="noopener">Want a language added?</a></p>
    <label class="setting"><span>Theme</span><select data-setting="theme"><option value="dark">Dark</option><option value="light">Light</option></select></label>
    <div class="setting setting-app"><span>App</span><div class="setting-app__tools">{install_app_html() if CFG.get('app') else ''}{share_page_html(when='installed')}</div></div>
    <label class="setting"><span>Text size</span><input data-setting="size" type="range" min="14" max="26" step="1" value="18"></label>
    <label class="setting"><span>Vraki mode <small>(read everything in the Vraki script)</small> <small class="vraki-note">Vraki mode works with the English text only.</small></span><input data-setting="vraki" type="checkbox"></label>
    <div class="setting setting-debug"><span>Stats for nerds</span><a class="debug-btn" href="/debug/" translate="no">DEBUG</a></div>
  </form>
</dialog>
{photo_viewer_html()}
{TIME_KEEPER_HTML}
{CASTLE_MOOD_HTML}
<script src="{asset('/js/app.js')}" defer></script>
<script src="{asset('/js/photo-viewer.js')}" defer></script>
<script src="{asset('/js/install-app.js')}" defer></script>
<script src="{asset('/js/share-page.js')}" defer></script>
<script src="{asset('/js/nav-menu.js')}" defer></script>
{f'<script src="{asset("/js/time-keeper.js")}" defer></script>' if TIME_KEEPER_HTML else ''}
{f'<script src="{asset("/js/castle-mood.js")}" defer></script>' if CASTLE_MOOD_HTML else ''}
{''.join(f'<script src="{asset(j)}" defer></script>' for j in getattr(p, 'extra_js', []))}
</body>
</html>
'''

def page_md(p, bts=None, public=None, title=None, extra_head=''):
    bts = p.md_bts if bts is None else bts
    public = p.md_public if public is None else public
    head = (f'---\ntitle: "{title or p.title}"\nurl: {CFG["base_url"]}{p.url}\nsection: {p.section}\n'
            f'spoilers: {"yes (Behind The Scenes only)" if p.layer == "bts" or not public.strip() else "public layer first, Behind The Scenes after"}\n'
            f'sources: [{", ".join(p.sources)}]\n{extra_head}---\n\n')
    out = head
    if public.strip():
        out += '<!-- PUBLIC LAYER: as published for readers -->\n\n' + public.strip() + '\n\n'
    if bts.strip():
        out += '<!-- BEHIND THE SCENES LAYER: the author\'s full notes, contains spoilers -->\n\n' + bts.strip() + '\n'
    out = md_absolute(out)
    out = re.sub(r'\[image\d+\]: <data:[^>]+>', '', out)
    out = re.sub(r'\(data:image/[^)]+\)', '(embedded-image)', out)
    return out

def page_md_files(p):
    """A page's Markdown twin as {file name: text}. A twin over MD_MAX bytes keeps its Public layer in index.md and
    splits its Behind The Scenes layer into one file per category (bts-<category>.md), which index.md links to,
    so readers that cut off long files still get all of it."""
    full = page_md(p)
    if len(full.encode('utf-8')) <= MD_MAX:
        return {'index.md': full}
    chunks = re.split(r'(?m)^(?=## )', p.md_bts.strip())
    intro, cats = chunks[0], chunks[1:]
    if len(cats) < 2:
        return {'index.md': full}
    files, links = {}, []
    for c in cats:
        cat = clean_heading(c.split('\n', 1)[0][3:])
        name = f'bts-{slugify(cat)}.md'
        files[name] = page_md(p, bts=c, public='', title=f'{p.title}: {cat} (Behind The Scenes)',
                              extra_head=f'part_of: {CFG["base_url"]}{p.url}index.md\n')
        links.append(f'- [{cat}]({p.url}{name})')
    note = ('The full notes for this page are long, so they are split into one file per category:\n\n' + '\n'.join(links))
    return {'index.md': page_md(p, bts=(intro.strip() + '\n\n' + note).strip()), **files}

def size_label(n):
    return f'{n / 1e6:.1f} MB' if n >= 1e6 else f'{max(1, round(n / 1e3))} KB'

def bundle_group(p):
    """(file name, label) of the smaller full-text bundle a page goes in."""
    m = re.match(r'/novel/(vol-\d+)/', p.url)
    if m:
        vol = next((v for v in CFG['volumes'] + CFG.get('upcoming_volumes', []) if v.get('slug') == m.group(1)), {})
        return f'novel-{m.group(1)}', f'Light Novel, {vol.get("title", m.group(1))}'
    if any(p.url == f'/novel/{n["slug"]}/' for n in CFG['story_notes']):
        return 'story-notes', 'Story notes for the unreleased arcs'
    m = re.match(r'/lore/([^/]+)/', p.url)
    if m:
        for g in CFG['lore_groups']:
            if m.group(1) in g['topics']:
                return f'lore-{slugify(g["title"])}', f'World Lore: {g["title"]}'
    if p.url.startswith('/glossary/'):
        return 'glossary', 'Glossary'
    if p.url == '/writers-room/':   # old versions of the world: never in the same file as the lore
        return 'writers-room', "The Writers' Room, old versions and writing advice, not part of the lore"
    if p.url.startswith('/white-papers/'):   # research about the tools and the games, with proposals in it: never in the same file as the lore
        return 'white-papers', 'White Papers, the research behind the tools and the games, not a source of lore'
    return 'site', 'Home, novel overview, World Lore overview, Webcomic, Gallery, Blog and About'

def split_bundles(out, pages, head):
    """Write the full text again as smaller files in /llms/ (one per section, each under BUNDLE_MAX bytes where a page
    allows), Public and Behind The Scenes versions. Returns [(label, url, bytes, bts)]."""
    groups, labels = {}, {}
    for p in pages:
        name, label = bundle_group(p)
        groups.setdefault(name, []).append(p)
        labels[name] = label
    os.makedirs(os.path.join(out, 'llms'), exist_ok=True)
    made = []
    for bts in (False, True):
        for name, ps in groups.items():
            texts = [(f'\n\n---\nURL: {CFG["base_url"]}{p.url}\n\n' +
                      (page_md(p) if bts else md_absolute(p.md_public.strip())))
                     for p in ps if bts or p.md_public.strip()]
            if not texts:
                continue
            chunks, cur = [], ''
            for t in texts:
                if cur and len((cur + t).encode('utf-8')) > BUNDLE_MAX:
                    chunks.append(cur)
                    cur = ''
                cur += t
            if chunks and len(cur.encode('utf-8')) < BUNDLE_MAX // 10:
                chunks[-1] += cur  # a short last piece rides along with the one before it
            else:
                chunks.append(cur)
            for i, body in enumerate(chunks, 1):
                fname = name + (f'-part-{i}' if len(chunks) > 1 else '') + ('-bts' if bts else '') + '.txt'
                label = labels[name] + (f' (part {i} of {len(chunks)})' if len(chunks) > 1 else '')
                note = '(Public and Behind The Scenes layers. Contains spoilers.)' if bts else '(Public layer only.)'
                text = head + f'Part: {label}. {note}\n' + re.sub(r'\(data:image/[^)]+\)', '(embedded-image)', body)
                open(os.path.join(out, 'llms', fname), 'w', encoding='utf-8').write(text)
                made.append((label, f'/llms/{fname}', len(text.encode('utf-8')), bts))
    return made

def write_lang_llms(out, lang_twins):
    """/<lang>/llms.txt for each language with Markdown twins. Returns [(code, name, count)]."""
    names = {l['code']: l.get('name', l['code']) for l in i18n.languages(CFG)}
    made = []
    for code, items in sorted(lang_twins.items()):
        meta = i18n.load_meta(code)
        name = meta.get('name', names.get(code, code))
        lines = [f'# {CFG["title"]} ({CFG["short_title"]}): {name}', '',
                 f'> {re.sub(r"<[^>]+>", "", meta.get("banner", "")).strip()}', '',
                 f'Pages translated well enough to offer in {name}, each as Markdown. The English original of every page is listed in {CFG["base_url"]}/llms.txt.', '']
        for p, title in items:
            lines.append(f'- [{title}]({CFG["base_url"]}/{code}{p.url}index.md)' + (' (Behind The Scenes, spoilers)' if p.layer == 'bts' else ''))
        os.makedirs(os.path.join(out, code), exist_ok=True)
        open(os.path.join(out, code, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
        made.append((code, name, len(items)))
    return made

LLMS_BEFORE = []   # how names and families work, from content/families.json (#235)

def write_llms(out, pages, lang_twins=None):
    pub_text, full_text, head = full_text_bundles(pages)
    open(os.path.join(out, 'llms-full.txt'), 'w', encoding='utf-8').write(pub_text)
    open(os.path.join(out, 'llms-full-bts.txt'), 'w', encoding='utf-8').write(full_text)
    sizes = {'pub': len(pub_text.encode('utf-8')), 'bts': len(full_text.encode('utf-8'))}
    order = {'Home': 0, 'Light Novel': 1, 'Webcomic': 1.5, 'World Lore': 2, 'Glossary': 3, 'Gallery': 4, 'About': 5}
    bundles = split_bundles(out, sorted([p for p in pages if listed(p) and p.section != 'Search'],
                                        key=lambda p: order.get(p.section, 9)), head)
    by = {}
    for p in pages:
        if not listed(p):
            continue
        by.setdefault(p.section, []).append(p)
    lines = [f'# {CFG["title"]} ({CFG["short_title"]})', '',
             f'> A light novel series by {CFG["author"]}, illustrated by {" and ".join(CFG["artists"])}: '
             'a botched soul experiment leaves a stranger reborn without memory in the high-magic world of Vraki. '
             'This site has the full text of Arc #1 (Vols 1-3), every subchapter illustration, and the complete World Lore.', '',
             'Every page has a Markdown twin at the same URL plus `index.md`. Pages have two layers: PUBLIC (light on spoilers, '
             'as originally published) and BEHIND THE SCENES (the author\'s full notes, including unreleased story notes).',
             f'The eBook is on Amazon: {CFG["amazon_url"]}. Source files: {CFG["repo_url"]} (originals in the Legacy folder).',
             f'Copyright © {CFG["author"]}. "A Husband Out of This World" and "#HusbandOutWorld" are trademarks of {CFG["author"]}. '
             f'License: CC BY-NC-SA 4.0 (copyright only, no trademark rights). Monetized videos, streams and social media posts about the series are allowed with credit; '
             f'other commercial use needs approval (LinkedIn: https://www.linkedin.com/in/deovandski/, email: Deovandski@outlook.com). Built with AI assistance from the author\'s originals: {CFG["base_url"]}/about/ai-disclosure/', '',
             *(['## Before you answer', '', *LLMS_BEFORE, ''] if LLMS_BEFORE else []),
             '## Full text bundles', '',
             'Many readers stop partway through a long file. If yours does, use the smaller files by section below, or each page\'s `index.md` twin.', '',
             f'- [Public layer, everything]({CFG["base_url"]}/llms-full.txt) ({size_label(sizes["pub"])}): the novel and the public lore in one file',
             f'- [Everything, including Behind The Scenes]({CFG["base_url"]}/llms-full-bts.txt) ({size_label(sizes["bts"])}): adds the full notes (spoilers)',
             f'- [Glossary JSON]({CFG["base_url"]}/data/glossary.json), [Image list with alt text]({CFG["base_url"]}/data/images.json), [Page list]({CFG["base_url"]}/data/pages.json)', '',
             f'### By section, Public layer (about {size_label(BUNDLE_MAX)} or less each)', '',
             *[f'- [{label}]({CFG["base_url"]}{u}) ({size_label(n)})' for label, u, n, b in bundles if not b], '',
             '### By section, including Behind The Scenes (spoilers)', '',
             *[f'- [{label}]({CFG["base_url"]}{u}) ({size_label(n)})' for label, u, n, b in bundles if b], '']
    for sec in ('Light Novel', 'Webcomic', 'World Lore', 'Gallery', 'Glossary', 'About'):
        if sec not in by:
            continue
        lines.append(f'## {sec}\n')
        for p in by[sec]:
            tag = ' (Behind The Scenes, spoilers)' if p.layer == 'bts' else ''
            parts = getattr(p, 'md_parts', [])
            more = f' Its full notes are split into {len(parts)} files, linked from that page.' if parts else ''
            lines.append(f'- [{p.title}]({CFG["base_url"]}{p.url}index.md){tag}: {p.desc}{more}')
        lines.append('')
    langs = write_lang_llms(out, lang_twins or {})
    if langs:
        lines += ['## Other languages', '',
                  'AI-translated versions of the pages, as Markdown (only pages translated well enough to offer):', '']
        lines += [f'- [{name}]({CFG["base_url"]}/{code}/llms.txt): {n} pages' for code, name, n in langs] + ['']
    open(os.path.join(out, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(lines))
    return bundles

def full_text_bundles(pages):
    """The two all-in-one files: (Public text, Public + Behind The Scenes text, the header both start with)."""
    pub, full = [], []
    order = {'Home': 0, 'Light Novel': 1, 'Webcomic': 1.5, 'World Lore': 2, 'Glossary': 3, 'Gallery': 4, 'About': 5}
    for p in sorted([p for p in pages if listed(p) and p.section != 'Search'], key=lambda p: order.get(p.section, 9)):
        if p.md_public.strip():
            pub.append(f'\n\n---\nURL: {CFG["base_url"]}{p.url}\n\n{md_absolute(p.md_public.strip())}')
        both = page_md(p)
        full.append(f'\n\n---\nURL: {CFG["base_url"]}{p.url}\n\n{both}')
    head = (f'# {CFG["title"]}: full text\n\nSource: {CFG["base_url"]}. Copyright © {CFG["author"]}; "A Husband Out of This World" and '
            f'"#HusbandOutWorld" are trademarks of {CFG["author"]}. License: CC BY-NC-SA 4.0. eBook: {CFG["amazon_url"]}\n')
    clean = lambda s: re.sub(r'\(data:image/[^)]+\)', '(embedded-image)', s)
    return (head + '(Public layer only.)\n' + clean(''.join(pub)),
            head + '(Public and Behind The Scenes layers. Contains spoilers.)\n' + clean(''.join(full)), head)

def write_sitemap(out, pages, lang_ready=(), bundles=(), lang_twins=None):
    pages = [p for p in pages if listed(p)]
    locs = [p.url for p in pages]
    locs += [f'/{code}{url}' for code, url in lang_ready]
    # the files for AI readers: llms.txt, the full-text bundles and every page's Markdown twin
    locs += ['/llms.txt', '/llms-full.txt', '/llms-full-bts.txt'] + [u for _, u, _, _ in bundles]
    locs += [p.url + name for p in pages for name in ['index.md'] + getattr(p, 'md_parts', [])]
    for code, items in sorted((lang_twins or {}).items()):
        locs += [f'/{code}/llms.txt'] + [f'/{code}{p.url}index.md' for p, _ in items]
    urls = ''.join(f'<url><loc>{CFG["base_url"]}{quote(u)}</loc></url>' for u in locs)
    open(os.path.join(out, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')

# --------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, '_site'))
    ap.add_argument('--cache', default=os.path.join(ROOT, '.media-cache'))
    ap.add_argument('--no-images', action='store_true')
    ap.add_argument('--base-path', default='', help='path the site is served under, e.g. /HusbandOutWorld (GitHub project page); empty for a custom domain')
    ap.add_argument('--site-url', default='', help='full public address of the site; defaults to base_url in content/site.json')
    a = ap.parse_args()
    global BASE
    BASE = a.base_path.rstrip('/')
    if a.site_url:
        CFG['base_url'] = a.site_url.rstrip('/')
    if os.path.exists(a.out):
        shutil.rmtree(a.out)
    os.makedirs(a.out)
    privacy = open(os.path.join(ROOT, 'PRIVACY.md'), encoding='utf-8').read()
    missing = [sv['key'] for sv in CFG.get('saves', []) if f'`{sv["key"]}`' not in privacy]
    if missing:
        raise SystemExit(f'PRIVACY.md must name every key the site saves (content/site.json "saves"): {", ".join(missing)}')
    global LOADER_HTML
    if CFG.get('loader'):
        L = CFG['loader']
        LOADER_HTML = pixel_loader_html(L['text'], L.get('label', 'Loading'), shapes=L.get('shapes'),
                                        image=L.get('image'), spin=L.get('spin', False))
    b = Builder(a.out, a.cache, not a.no_images)
    global TIME_KEEPER_HTML, TIME_HUNKS, CASTLE_MOOD_HTML
    if CFG.get('time_keeper'):
        T = CFG['time_keeper']
        hunks, heads = time_keeper.read(os.path.join(ROOT, T['workbook']), T.get('sheet', 'UOM'))
        pic = os.path.join(ROOT, T['picture'])
        info = b.media.file(pic)
        w, h = Image.open(pic).size
        TIME_HUNKS = {x['name'] for x in hunks}
        tk_picture = {'src': info['thumb'], 'full': info['url'], 'w': w, 'h': h, 'alt': ALT.get(rel(pic), {}).get('alt', 'The Time Keeper')}
        tk_more = (T['more'], T['more_label']) if T.get('more') else None
        tk_how = (T['how'], T['how_label']) if T.get('how') else None
        TIME_KEEPER_HTML = time_keeper.time_keeper_html(hunks, tk_picture, T['dial'], start=T.get('start', 360), more=tk_more, words=heads, how=tk_how)
        # the same Time Keeper for other sites, under /data/ (#216: Deovandski.com, Sinoi the Fisherman, Vraki West March)
        time_keeper.share(b.out, CFG['base_url'], hunks, tk_picture, T['dial'], start=T.get('start', 360), more=tk_more, words=heads, how=tk_how,
                          langs=[(l['code'], i18n.load_meta(l['code']), i18n.load_store(l['code'])) for l in i18n.languages(CFG)],
                          source=f'{T["workbook"]} › {T.get("sheet", "UOM")}')
    if CFG.get('castle_mood'):
        C = CFG['castle_mood']
        import vraki_calendar  # its months and weekdays, from the same workbook sheet as the Vraki Calendar
        cm_months, cm_days, _ = vraki_calendar.spec(os.path.join(ROOT, C['workbook']), C.get('sheet', 'Gregorian Calendar Comparison'))
        cm_args = dict(colors=C['colors'], epoch=tuple(C['epoch']), names=C['names'],
                       about=(C['about'], C['about_label']) if C.get('about') else None)
        CASTLE_MOOD_HTML = castle_mood.castle_mood_html(cm_months, cm_days, layer=C.get('layer'), **cm_args)
        # the same meter for other sites, under /data/ (as the Time Keeper's, #216)
        castle_mood.share(b.out, CFG['base_url'], cm_months, cm_days, **cm_args, bad_from=C.get('bad_from'),
                          langs=[(l['code'], i18n.load_meta(l['code']), i18n.load_store(l['code'])) for l in i18n.languages(CFG)],
                          source=f'{C["workbook"]} › {C.get("sheet", "Gregorian Calendar Comparison")}')
    b.build_home()
    b.build_novel()
    import webcomic  # the vertical-scroll webcomic reader (tools/webcomic.py)
    webcomic.build(b, sys.modules[__name__])
    import blog  # the Blog page and its photo grid (tools/blog.py)
    blog.build(b, sys.modules[__name__])
    topic_pages = {t['slug']: b.build_topic(t) for t in CFG['topics']}
    import world_map  # the map's data for every project, and the campaign's layer map (tools/world_map.py)
    world_map.build(b, sys.modules[__name__])
    import city_views  # the city views and layouts from Vraki Atlas, for the games: /data/city-views/ (tools/city_views.py)
    city_views.publish(b.out)
    import fact_sheets  # what is true about the places that change, for the games: /data/facts/ (tools/fact_sheets.py)
    fact_sheets.publish(b.out)
    import seasons  # the world map in spring, fall, winter and snow, for the games: /data/seasons/ (tools/seasons.py)
    seasons.publish(b.out)
    import vraki_calendar  # the Vraki Calendar page and its year calendar component (tools/vraki_calendar.py)
    vraki_calendar.build(b, sys.modules[__name__])
    castle_mood.build(b, sys.modules[__name__])  # what each status of the Bahyum-meter means
    b.build_lore_index(topic_pages)
    b.build_gallery()
    b.build_glossary()
    b.build_about()
    b.build_playground()
    b.add(debug_page())
    badge_maker.build(b, sys.modules[__name__])  # the Badge Maker page (tools/badge_maker.py)
    import writers_room  # The Writers' Room: old versions of the world and writing advice, not lore (tools/writers_room.py)
    writers_room.build(b, sys.modules[__name__])
    import white_papers  # the White Papers: the research behind the tools and the games (tools/white_papers.py)
    white_papers.build(b, sys.modules[__name__])
    import tech_specs  # the Tech Specs page (tools/tech_specs.py, #485): after the other pages, so its page count is whole
    tech_specs.build(b, sys.modules[__name__])
    b.build_search_page()
    b.build_404()
    b.media.process()
    b.write()
    fav = b.media.file(os.path.join(BTS, 'Illustrations', 'Emblems', 'Forway city emblem.png'))
    try:
        im = Image.open(os.path.join(BTS, 'Illustrations', 'Emblems', 'Forway city emblem.png'))
        im.thumbnail((128, 128)); im.save(os.path.join(a.out, 'media', 'forway-emblem.png'))  # the menu's logo
        im.thumbnail((64, 64)); im.save(os.path.join(a.out, 'media', 'favicon.png'))
    except Exception as ex:
        print('favicon failed', ex)
    write_link_preview(a.out)  # the shared link's picture (#513)
    app = CFG.get('app')
    if app:  # installable app (PWA): manifest, icons, service worker
        pwa.write(a.out, base=BASE, name=app['name'], short_name=app['short_name'], description=app['description'],
                  theme_color=app['theme_color'], background_color=app['background_color'],
                  logo=os.path.join(ROOT, app['logo']),
                  shortcuts=[{**sc, 'image': os.path.join(ROOT, sc['image'])} for sc in app.get('shortcuts', [])],
                  homes=['/'],  # a language's home page (/ja/ ...) is saved on its first visit
                  cache_prefix='hoow', version=app.get('version', 'v1'),
                  save_visited_pages=app.get('save_visited_pages', True),
                  extra_files=['/media/favicon.png', '/media/forway-emblem.png'],
                  skip_files=['/' + f for f in root_files() if f.endswith('.html')],  # Search Console's file
                  offline_colors=css_colors('dark', 'bg', 'ink', 'link'))  # one source: site.css
    write_stats(a.out, b)  # last, so it counts every file (#146)
    print(f'pages: {len(b.pages)}, images: {len(b.media.info)}, glossary terms: {len(b.glossary)}')

if __name__ == '__main__':
    main()
