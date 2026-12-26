#!/usr/bin/env python3
"""The White Papers (/white-papers/): the research behind the tools and the games of #HusbandOutWorld, for anybody who wants to
read it (Deovandski, 2026-12-26). The Writers' Room links to it.

  python tools/white_papers.py --atlas ../vraki-atlas    copy Vraki Atlas's paper from a local clone of Deovandski/vraki-atlas
  python tools/white_papers.py --check                   is everything here whole? (the build and every pull request run it)

Vraki Atlas's paper is written and kept current there, in its docs/white-paper/. content/white-papers/vraki-atlas/ is a copy
that nobody edits here: .github/workflows/city-views.yml runs the first command several times a day, beside the city views,
and keeps one pull request open. Only the chapters and the pictures in its img/ are copied, and nothing is ever run. A picture
of a town (its views/) is shown from content/city-views/, which is already a copy of it. The ideas log and the research notes
stay there, and the pages link to them.

A chapter starts with "# 01. Title" (or "# Title" for the pages after the chapters), then "*Status: …*", then a paragraph
that says what it's about. This file reads all three, and stops on a chapter that starts another way.

The page's own words, and the papers it only links to, are content/white-papers.json. Called from tools/build.py:
white_papers.build(builder, build_module).
"""
import argparse
import json
import os
import posixpath
import re
import sys

from city_views import on_disk, read

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPER = 'vraki-atlas'
HERE = os.path.join(ROOT, 'content', 'white-papers', PAPER)
VIEWS = os.path.join(ROOT, 'content', 'city-views')
URL = '/white-papers/'
SOURCE = 'https://github.com/Deovandski/vraki-atlas/blob/main/'
FOLDER = 'docs/white-paper'     # where the paper is, in Vraki Atlas

CHAPTER = re.compile(r'\d\d-[a-z0-9-]+\.md')
AFTER = ('open-questions.md', 'inspired-by.md')      # the pages after the chapters. The ideas log and the README stay there
START = re.compile(r'# (?:(\d\d)\. )?([^\n]+)\n\n\*Status: ([^\n]+?)\.?\*\n\n([^\n]+)\n')
LINK = re.compile(r'(!?)\[([^\]]*)\]\(([^)\s]+)\)')
PICTURE = re.compile(r'img/[a-z0-9-]+\.(?:png|jpg|webp)')


def slug(name):
    """The page's own part of its address. A chapter's number isn't in it."""
    return re.sub(r'^\d\d-|\.md$', '', name)


def names(folder):
    """The paper's pages in the order they're read."""
    there = os.listdir(folder)
    return sorted(f for f in there if CHAPTER.fullmatch(f)) + [f for f in AFTER if f in there]


def parse(name, text):
    """(number, title, status, what it's about, the rest) of a chapter."""
    m = START.match(text)
    if not m:
        raise ValueError(f'{name} does not start with its title, its status and a paragraph')
    if (m[1] or '') != (name[:2] if CHAPTER.fullmatch(name) else ''):
        raise ValueError(f'{name}: the number in its title is not the one in its name')
    return m[1] or '', m[2], m[3], m[4], text[m.end():]


def gather(folder):
    """{path: bytes} of the paper's pages and pictures. Raises ValueError when something is missing or odd."""
    out, wrong = {}, []
    if not any(CHAPTER.fullmatch(f) for f in os.listdir(folder)):
        raise ValueError(f'There are no chapters in {folder}')
    for name in names(folder):
        try:
            out[name] = read(folder, name)
            text = out[name].decode('utf-8')
            parse(name, text)
            for bang, alt, to in LINK.findall(text):
                if bang and not alt:
                    raise ValueError(f'{name}: the picture {to} says nothing about what it shows (its alt text)')
                if bang and to.startswith('../../views/'):
                    continue
                if bang and not PICTURE.fullmatch(to):
                    raise ValueError(f'{name}: the picture {to} is neither in img/ nor one of the city views')
                if bang:
                    out[to] = read(folder, to)
        except (ValueError, OSError) as e:
            wrong.append(str(e))
    if wrong:
        raise ValueError('\n  '.join(['The white paper is not whole:'] + wrong))
    return out


def check():
    """The folder's own files, checked the same way. Returns how many pages there are."""
    files = gather(HERE)
    extra = sorted(set(on_disk(HERE)) - set(files))
    if extra:
        raise ValueError(f'content/white-papers/{PAPER}/ has files the paper does not use: {", ".join(extra)}')
    return len(names(HERE))


def missing():
    """City views a chapter shows that aren't here yet. Only a warning: they come in their own pull request, and the page
    leaves the picture out until then."""
    return sorted({f'{name}: {to}' for name in names(HERE) for bang, _, to in LINK.findall(read(HERE, name).decode('utf-8'))
                   if bang and to.startswith('../../views/') and not os.path.exists(os.path.join(VIEWS, to[len('../../views/'):]))})


def copy(atlas):
    new, old = gather(os.path.join(atlas, *FOLDER.split('/'))), on_disk(HERE)
    changed = sorted(p for p in set(new) | set(old) if new.get(p) != old.get(p))
    for p in changed:
        full = os.path.join(HERE, p)
        if p not in new:
            os.remove(full)
            continue
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, 'wb') as f:
            f.write(new[p])
    return changed


# --------------------------------------------------------------------------- the pages

def _links(text, b, plain):
    """The paper's links, pointed at this website, or at Vraki Atlas for what isn't here. With `plain` (the Markdown twin), a
    picture gets its address on this website; otherwise the builder finds it from its path."""
    def one(m):
        bang, words, to = m.groups()
        if bang:
            path = os.path.join(VIEWS, to[len('../../views/'):]) if to.startswith('../../views/') else os.path.join(HERE, to)
            if not os.path.exists(path):
                return ''
            return f'![{words}]({b.media.file(path)["url"] if plain else os.path.relpath(path, HERE)})'
        if re.match(r'https?:', to):
            return m[0]
        name, _, anchor = to.partition('#')
        anchor = f'#{anchor and "p--" + anchor}' if anchor else ''
        if not name:
            to = anchor
        elif name == 'README.md':
            to = f'{URL}#{PAPER}'
        elif CHAPTER.fullmatch(name) or name in AFTER:
            to = f'{URL}{PAPER}/{slug(name)}/{anchor}'
        else:
            to = SOURCE + posixpath.normpath(posixpath.join(FOLDER, name))
        return f'[{words}]({to})'
    return LINK.sub(one, text)


def build(b, m):
    path = os.path.join(m.ROOT, 'content', 'white-papers.json')
    if not os.path.exists(path):
        return
    with open(path, encoding='utf-8') as f:
        T = json.load(f)
    esc = m.esc
    n = check()
    inline = lambda text: re.sub(r'^<p>|</p>\s*$', '', b.r.render(text, base=HERE).strip())
    A = next(x for x in T['papers'] if x['id'] == PAPER)

    # ---- a page for each chapter
    pages, rows, rows_md = [], [], []
    for name in names(HERE):
        number, title, status, about, rest = parse(name, read(HERE, name).decode('utf-8'))
        p = m.Page(f'{URL}{PAPER}/{slug(name)}/', title, 'About', desc=re.sub(r'\s+', ' ', re.sub(r'<[^>]+>|\*|`', '', LINK.sub(r'\2', about))))
        p.body_class = 'page-white-papers'
        p.sources.append(f'content/white-papers/{PAPER}/{name}')
        body = b.r.render(_links(rest, b, False), base=HERE, ids={'prefix': 'p', 'used': set()})
        p.toc = [(a, m.html.unescape(re.sub(r'<[^>]+>', '', t)), 'public', 'entry') for a, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)]
        chapter = f'<span>{esc(T["chapter"])}</span> <span translate="no">{int(number)}</span>' if number else ''
        p.html = (f'<article class="paper"><p class="paper__up"><a href="{URL}">{esc(T["title"])}</a> <span aria-hidden="true">›</span> '
                  f'<a href="{URL}#{PAPER}">{esc(A["title"])}</a></p>'
                  + (f'<p class="paper__n">{chapter}</p>' if chapter else '')
                  + f'<h1>{esc(title)}</h1><p class="paper__status"><b>{esc(T["status"])}</b> <span>{esc(status)}</span></p>'
                  f'<p class="paper__about">{inline(_links(about, b, False))}</p>{body}</article>')
        p.md_public = '\n\n'.join([f'# {number + ". " if number else ""}{title}', f'> {T["twin"]}', f'*{T["status"]} {status}*',
                                   _links(about, b, True), _links(rest, b, True).strip()]) + '\n'
        p.search.append({'t': title, 'u': p.url, 's': 'About', 'x': p.desc, 'b': False})
        p.extra_css = ['/css/white-papers.css']
        if pages:
            p.prev, pages[-1].next = pages[-1], p
        pages.append(p)
        rows.append(f'<li><b class="papers__n" translate="no" aria-hidden="true">{int(number) if number else ""}</b><div><h3><a href="{p.url}">{esc(title)}</a></h3>'
                    f'<p>{esc(p.desc)}</p><p class="papers__status">{esc(status[0].upper() + status[1:])}</p></div></li>')
        rows_md.append(f'- [{number + ". " if number else ""}{title}]({p.url}) ({status}): {p.desc}')

    # ---- the list of papers
    p = m.Page(URL, T['title'], 'About', desc=T['desc'])
    p.body_class = 'page-white-papers'
    p.sources.append('content/white-papers.json')
    link = lambda x, cls='btn': f'<a class="{cls}" href="{esc(x["url"])}" rel="noopener">{esc(x["button"])}</a>'
    terms = ''.join(f'<div><dt>{esc(t)}</dt><dd>{esc(d)}</dd></div>' for t, d in T['terms'])
    body, md = [], []
    for x in T['papers']:
        own = x['id'] == PAPER
        body.append(f'<section class="papers__one" id="{esc(x["id"])}"><h2>{esc(x["title"])}</h2><p>{esc(x["about"])}</p>'
                    + (f'<p class="papers__note">{esc(x["note"])}</p>' if x.get('note') else '')
                    + (f'<ol class="papers__list">{"".join(rows)}</ol>' if own else '')
                    + f'<p class="papers__links">{link(x)}</p></section>')
        md.append('\n\n'.join(filter(None, [f'## {x["title"]}', x['about'], x.get('note'), '\n'.join(rows_md) if own else '', f'[{x["button"]}]({x["url"]})'])))
        p.toc.append((x['id'], x['title'], 'public', 'entry'))
    p.html = (f'<div class="papers"><h1>{esc(T["title"])}</h1><p class="paper__about">{esc(T["intro"])}</p>'
              f'<p>{esc(T["credit"])} <a href="/about/ai-disclosure/">{esc(T["disclosure"])}</a></p><dl class="papers__terms">{terms}</dl>{"".join(body)}</div>')
    p.md_public = '\n\n'.join([f'# {T["title"]}', f'> {T["twin"]}', T['intro'], f'{T["credit"]} [{T["disclosure"]}](/about/ai-disclosure/)',
                               '\n'.join(f'- **{t}** {d}' for t, d in T['terms']), *md]) + '\n'
    p.search.append({'t': T['title'], 'u': URL, 's': 'About', 'x': T['desc'], 'b': False})
    p.extra_css = ['/css/white-papers.css']
    for page in [p, *pages]:
        b.add(page)
    for x in missing():
        print(f'::warning::The white paper shows a city view that is not here yet, so the page leaves it out. {x}')
    print(f'white papers: {n} pages')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--atlas', help='a local clone of Deovandski/vraki-atlas to copy from')
    ap.add_argument('--check', action='store_true', help='only check what is here')
    a = ap.parse_args()
    if not a.atlas and not a.check:
        ap.error('say --atlas <clone> or --check')
    try:
        if a.atlas:
            changed = copy(a.atlas)
            print(f'{len(changed)} files changed' + (f': {", ".join(changed)}' if changed else ''))
        print(f'content/white-papers/{PAPER}/: {check()} pages, whole')
        for x in missing():
            print(f'::warning::A chapter shows a city view that is not here yet. Merge the city views first. {x}')
    except (ValueError, OSError) as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()
