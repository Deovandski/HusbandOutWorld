"""Family ties on the Characters page (issue #235), from one source: content/families.json.

Everything a reader (or an AI) needs so a shared guild isn't mistaken for a shared family:
  - the "How names work" note at the top of the page,
  - each character's badge name split into NAME PLACE GUILD, with who else is in that guild,
  - each character's Family line: only the ties a source states, each with where it is written,
  - the Behind The Scenes family trees,
  - the page's schema.org data (Person, memberOf the guild, parent/children/sibling/spouse),
  - the "Before you answer" lines of llms.txt.

Every tie cites the line that states it; check() stops the build when a cited line isn't in its source.

Reusable component: family_tree_html() (styles site/css/family-tree.css). Usage:

    family_tree_html('Sanbi and Sundeath', [
        {'label': 'Celerino', 'partners': [], 'children': [
            {'label': 'Itagiba', 'href': '#itagiba', 'partners': [
                {'label': 'Neferteri', 'href': '#neferteri', 'rel': 'spouse', 'children': [
                    {'label': 'Eori', 'href': '#eori'}, {'label': 'Nina', 'href': '#nina'}]}],
             'children': [{'label': 'Kaiana', 'href': '#kaiana', 'note': 'neither she nor her late mother knows'}]}]}])

A node is {'label', 'href'?, 'note'?, 'ref'?: True (shown in full elsewhere in the tree), 'partners': [...], 'children': [...]};
a partner is {'label', 'href'?, 'rel'?, 'children': [...]} (the children they have together). Nested lists, so screen
readers read it as a list of lists; no script; on a phone it stays one column.
"""
import html, json, os, re

esc = lambda s: html.escape(str(s), quote=True)
ORDER = ['parent', 'spouse', 'partner', 'twin', 'sibling', 'child', 'cousin']


def _norm(s):
    return re.sub(r'\s+', ' ', re.sub(r'[*_\\]', '', s))


def badge(title, overrides):
    """A title read as Forway's naming schema, NAME PLACE GUILD (Badges, Embassies & Guilds)."""
    words = title.split()
    b = {'name': words[0], 'place': words[1] if len(words) > 1 else '', 'guild': ' '.join(words[2:]), 'other': ''}
    b.update({k: v for k, v in overrides.get(title, {}).items() if k != 'full'})
    if b.get('other'):
        b['guild'] = ''
    if b['guild'] and b['guild'] in overrides and b['place'] == 'Sanbi':
        b['full'] = overrides[b['guild']].get('full', '')
    return b


class Families:
    def __init__(self, root, path, titles, website_descriptions, read=None):
        """titles: the Characters page's entry titles. website_descriptions: their Website Description text (the
        public part of the notes), so a tie cited from there counts as public. read(path): a source as the site shows
        it, with its display-only fixes (content/fixes.json), so a tie can cite a corrected line."""
        self.read = read or (lambda p: open(p, encoding='utf-8').read())
        self.root = root
        self.data = json.load(open(path, encoding='utf-8'))
        self.titles = list(titles)
        self.words = dict(WORDS, **self.data.get('words', {}))
        self.overrides = {k: v for k, v in self.data.get('badges', {}).items() if not k.startswith('_')}
        self.badges = {t: badge(t, self.overrides) for t in self.titles}
        self.public_wd = _norm(' '.join(website_descriptions))
        self.rels = self._check()

    # ------------------------------------------------------------------ the data, checked
    def _check(self):
        d, texts, out = self.data, {}, []
        pub = set(d.get('public_sources', []))
        for i, r in enumerate(d['relations']):
            where = f'content/families.json relation {i + 1} ({r["a"]} {r["is"]} {r["b"]})'
            if r['is'] not in ('parent', 'spouse', 'partner', 'sibling', 'twin', 'cousin'):
                raise SystemExit(f'{where}: unknown "is"')
            public = True
            for n_, (key, line) in enumerate(r['cite'] + r.get('ruled', [])):   # "ruled": the author's word on a tie
                if key not in d['sources']:
                    raise SystemExit(f'{where}: unknown source "{key}"')
                if key not in texts:
                    texts[key] = _norm(self.read(os.path.join(self.root, d['sources'][key])))
                if _norm(line) not in texts[key]:   # never invent a tie: the line must really be there
                    raise SystemExit(f'{where}: its line isn\'t in {d["sources"][key]}: {line!r}')
                if n_ < len(r['cite']) and key not in pub and not (key == 'lore' and _norm(line) in self.public_wd):
                    public = False
            for side in ('a', 'b'):
                if r[side] not in self.titles and r[side].split()[0] in {t.split()[0] for t in self.titles} and len(r[side].split()) > 1:
                    raise SystemExit(f'{where}: "{r[side]}" looks like a character but isn\'t a title on the page')
            out.append(dict(r, public=public))
        return out

    def ties(self, title, public_only):
        """[(kind, other, label, note, cites)] for one character, in reading order."""
        out = []
        for r in self.rels:
            if public_only and not r['public']:
                continue
            for me, other, mine in (('a', 'b', None), ('b', 'a', None)):
                if r[me] != title:
                    continue
                kind = r['is']
                if kind == 'parent':
                    kind = 'child' if me == 'a' else 'parent'
                out.append((kind, r[other], r.get('label', ''), r.get('note', ''), r['cite'] + r.get('ruled', [])))
        return sorted(out, key=lambda x: ORDER.index(x[0]))

    def guild_mates(self, title):
        b = self.badges[title]
        if not b['guild']:
            return []
        return [t for t in self.titles if t != title and self.badges[t]['guild'] == b['guild'] and self.badges[t]['place'] == b['place']]

    # ------------------------------------------------------------------ HTML
    def _who(self, name, anchor_of):
        short = name.split()[0] if name in self.titles else name
        return f'<a href="#{anchor_of(name)}">{esc(short)}</a>' if name in self.titles else esc(short)

    def _cite_links(self, cites, link_of):
        seen, out = set(), []
        for key, line in cites:
            shown = 'public' if key == 'lore' and _norm(line) in self.public_wd else key   # a Website Description line
            if (key, shown) in seen:
                continue
            seen.add((key, shown))
            label, href = link_of(shown, self.data['sources'][key])
            out.append(f'<a href="{esc(href)}">{esc(label)}</a>')
        return '<span class="kin-src">(' + ', '.join(out) + ')</span>'

    def _family_line(self, title, public_only, anchor_of, link_of):
        w, groups = self.words, {}
        for kind, other, label, note, cites in self.ties(title, public_only):
            groups.setdefault(label or w[kind], []).append(
                self._who(other, anchor_of) + (f' <span class="kin-note">{esc(note)}</span>' if note else '')
                + ' ' + self._cite_links(cites, link_of))
        if not groups:
            return f'<p class="kin-family"><span class="kin-k">{esc(w["family"])}</span> {esc(w["none_public" if public_only else "none"])}</p>'
        plural = lambda k, n: w.get(next((x for x in ORDER if w[x] == k), '') + '_pl', k) if n > 1 else k
        body = '; '.join(f'{esc(plural(k, len(v))[0].upper() + plural(k, len(v))[1:])}: ' + ', '.join(v) for k, v in groups.items())
        return f'<p class="kin-family"><span class="kin-k">{esc(w["family"])}</span> {body}</p>'

    def _badge_line(self, title, anchor_of):
        w, b = self.words, self.badges[title]
        parts = [(w['name'], b['name']), (w['place'], b['place'])]
        if len(title.split()) == 1:   # a one-word name (Lick): nothing more to split
            parts = parts[:1]
        elif b['guild']:
            parts.append((w['guild'], b['guild'] + (f' ({b["full"]})' if b.get('full') else '')))
        elif b.get('other'):
            parts.append(('', b['other']))
        else:
            parts.append((w['guild'], w['no_guild']))
        cells = ''.join(f'<span class="kin-part">{f"<small>{esc(k)}</small>" if k else ""}{esc(v)}</span>' for k, v in parts if v)
        out = f'<p class="kin-badge"><a class="kin-k" href="#how-names-work">{esc(w["badge"])}</a> {cells}</p>'
        mates = self.guild_mates(title)
        if mates:
            out += (f'<p class="kin-guild">{esc(w["also_in"].format(guild=b["guild"]))} '
                    + ', '.join(self._who(t, anchor_of) for t in mates) + f'. {esc(w["not_kin"])}</p>')
        return out

    def entry_html(self, title, anchor_of, link_of):
        """The block under a character's name: badge name, guild mates and Family line. The public mode shows only
        the public ties; Behind The Scenes shows all of them."""
        top = self._badge_line(title, anchor_of)
        pub = self._family_line(title, True, anchor_of, link_of)
        full = self._family_line(title, False, anchor_of, link_of)
        if pub == full:
            return f'<div class="kin">{top}{pub}</div>'
        return (f'<div class="kin">{top}<div class="layer public-only">{pub}</div>'
                f'<div class="layer bts kin-bts">{full}</div></div>')

    def entry_md(self, title, public_only):
        w, b = self.words, self.badges[title]
        guild = b['guild'] + (f' ({b["full"]})' if b.get('full') else '') if b['guild'] else (b.get('other') or w['no_guild'])
        lines = [f'*{w["badge"]}: {w["name"]} {b["name"]} · {w["place"]} {b["place"] or "?"} · {w["guild"]} {guild}*']
        mates = self.guild_mates(title)
        if mates:
            lines.append(f'*{w["also_in"].format(guild=b["guild"])} {", ".join(t.split()[0] for t in mates)}. {w["not_kin"]}*')
        ties = self.ties(title, public_only)
        fam = '; '.join(f'{(label or w[kind])}: {other.split()[0] if other in self.titles else other}' + (f' ({note})' if note else '')
                        for kind, other, label, note, _ in ties) or w['none_public' if public_only else 'none']
        lines.append(f'*{w["family"]}: {fam}*')
        return '\n\n'.join(lines) + '\n\n'

    def note_md(self):
        return '\n\n'.join(self.data['note'])

    def for_ai(self):
        return list(self.data['for_ai'])

    # ------------------------------------------------------------------ the trees
    def trees(self, public_only=False):
        """The family trees as family_tree_html() nodes: one per connected family, biggest first."""
        rels = [r for r in self.rels if r['public'] or not public_only]
        people = sorted({r[s] for r in rels for s in ('a', 'b')})
        parents = {p: [r['a'] for r in rels if r['is'] == 'parent' and r['b'] == p] for p in people}
        kids = {p: [r['b'] for r in rels if r['is'] == 'parent' and r['a'] == p] for p in people}
        pair = lambda kinds: {p: [(r['b'] if r['a'] == p else r['a'], r) for r in rels if r['is'] in kinds and p in (r['a'], r['b'])] for p in people}
        partners, sibs = pair(('spouse', 'partner')), pair(('sibling', 'twin', 'cousin'))
        # families: people joined by any tie
        group = {p: {p} for p in people}
        for r in rels:
            g = group[r['a']] | group[r['b']]
            for p in g:
                group[p] = g
        done, out = set(), []

        def size(p, seen=None):
            seen = seen if seen is not None else set()
            if p in seen:
                return 0
            seen.add(p)
            return 1 + sum(size(k, seen) for k in kids[p]) + sum(size(o, seen) for o, _ in partners[p])

        def node(p, note=''):
            if p in done:
                return {'label': p.split()[0] if p in self.titles else p, 'href': p, 'ref': True, 'note': note}
            done.add(p)
            if not note:   # a twin says so, next to the other twin
                note = ', '.join(self.words['twin_of'].format(name=o.split()[0] if o in self.titles else o)
                                 for o, r in sibs[p] if r['is'] == 'twin')
            n = {'label': p.split()[0] if p in self.titles else p, 'href': p, 'note': note, 'partners': [], 'children': []}
            co = [o for o, _ in partners[p]] + [q for k in kids[p] for q in parents[k] if q != p]
            for o in dict.fromkeys(co):
                r = next((r for x, r in partners[p] if x == o), None)
                rel = (r.get('label') or self.words[r['is']]) if r else ''
                together = [k for k in kids[p] if o in parents[k]]
                first = o not in done
                pn = {'label': o.split()[0] if o in self.titles else o, 'href': o, 'rel': rel, 'ref': not first, 'children': []}
                done.add(o)
                if first:   # the partner's brothers and sisters with no parents in the notes (Laramy's Melada)
                    pn['beside'] = [node(x, (r.get('label') or self.words[r['is']]) + (f', {r["note"]}' if r.get('note') else ''))
                                    for x, r in sibs[o] if not parents[x] and x not in done and r['is'] != 'cousin']
                pn['children'] = [node(k) for k in together] + extra_sibs(together)
                if first:   # the partner's children with someone else, so they aren't lost (Itagiba's Kaiana)
                    other = [k for k in kids[o] if p not in parents[k] and k not in done]
                    if other:
                        pn['others'] = {'label': self.words['other_kids'].format(name=pn['label']), 'children': [node(k) for k in other]}
                n['partners'].append(pn)
            alone = [k for k in kids[p] if len(parents[k]) == 1]
            n['children'] = [node(k) for k in alone] + extra_sibs(alone)
            return n

        def extra_sibs(children):
            """A child's siblings who have no parents of their own in the notes (Seti) stand with the children."""
            out_ = []
            for c in children:
                for s, r in sibs[c]:
                    if not parents[s] and s not in done and r['is'] != 'cousin':
                        out_.append(node(s, (r.get('label') or self.words[r['is']]) + (f', {r["note"]}' if r.get('note') else '')))
            return out_

        seen_groups = []
        for g in sorted({frozenset(g) for g in group.values() if len(g) > 1}, key=lambda g: (-len(g), min(g))):
            roots = [p for p in g if not parents[p]
                     and (kids[p] or partners[p] or any(r['is'] != 'cousin' for _, r in sibs[p]))
                     and not any(parents[o] for o, _ in partners[p])
                     and not any(parents[s] for s, r in sibs[p] if r['is'] != 'cousin')]
            roots.sort(key=lambda p: (-len(partners[p]), -size(p), p))
            nodes = []
            for p in roots:
                if p in done:
                    continue
                n = node(p)
                for s, r in sibs[p]:   # brothers and sisters with no parents in the notes stand side by side
                    if s not in done:
                        nodes_s = node(s, (r.get('label') or self.words[r['is']]) + (f', {r["note"]}' if r.get('note') else ''))
                        n.setdefault('beside', []).append(nodes_s)
                nodes.append(n)
            for p in sorted(g):   # anyone a tie reaches only sideways (a cousin)
                if p not in done:
                    nodes.append(node(p, next((self.words['cousin_of'].format(name=o.split()[0] if o in self.titles else o)
                                               for o, r in sibs[p]), '')))
            seen_groups.append(nodes)
        return seen_groups

    def trees_html(self, anchor_of):
        fix = lambda n: dict(n, href=('#' + anchor_of(n['href'])) if n.get('href') in self.titles else '',
                             partners=[fix(x) for x in n.get('partners', [])],
                             children=[fix(x) for x in n.get('children', [])],
                             beside=[fix(x) for x in n.get('beside', [])],
                             **({'others': dict(n['others'], children=[fix(x) for x in n['others']['children']])} if n.get('others') else {}))
        return '\n'.join(family_tree_html('', [fix(n) for n in nodes], self.words) for nodes in self.trees())

    def glossary_fields(self, title):
        """For /data/glossary.json: the badge name's parts and the public family ties, in words."""
        b = self.badges[title]
        ties = [f'{label or kind}: {other.split()[0] if other in self.titles else other}' for kind, other, label, note, _ in self.ties(title, True)]
        return {'badge': {k: v for k, v in b.items() if v}, 'family': ties or [self.words['none_public']]}

    # ------------------------------------------------------------------ schema.org
    def jsonld(self, page_url, anchor_of, public_titles):
        def ref(name):
            return {'@id': f'{page_url}#{anchor_of(name)}'} if name in public_titles else {'@type': 'Person', 'name': name}
        graph = []
        for t in self.titles:
            if t not in public_titles:
                continue
            b = self.badges[t]
            p = {'@type': 'Person', '@id': f'{page_url}#{anchor_of(t)}', 'name': t, 'givenName': b['name'],
                 'url': f'{page_url}#{anchor_of(t)}',
                 'additionalType': 'https://www.wikidata.org/wiki/Q95074',   # fictional character
                 'description': self.words['ld_desc']}
            if b['place']:
                p['homeLocation'] = {'@type': 'Place', 'name': b['place']}
            if b['guild']:
                p['memberOf'] = {'@type': 'Organization', 'name': f'{b.get("full") or b["guild"]} guild',
                                 'description': self.words['ld_guild']}
            for kind, other, label, note, _ in self.ties(t, True):
                prop = {'parent': 'parent', 'child': 'children', 'spouse': 'spouse', 'sibling': 'sibling', 'twin': 'sibling'}.get(kind, 'relatedTo')
                if label.startswith('sibling by circumstance'):
                    prop = 'relatedTo'
                p.setdefault(prop, []).append(ref(other))
            graph.append(p)
        return graph

    def data_json(self):
        """/data/families.json: every tie with its layer and its sources, and the naming rules, for other sites and AIs."""
        return {'about': self.for_ai(),
                'names': {t: {k: v for k, v in self.badges[t].items() if v} for t in self.titles},
                'relations': [{'a': r['a'], 'is': r['is'], 'b': r['b'], 'label': r.get('label', ''), 'note': r.get('note', ''),
                               'layer': 'public' if r['public'] else 'behind-the-scenes',
                               'sources': [{'file': self.data['sources'][k], 'line': line} for k, line in r['cite'] + r.get('ruled', [])]}
                              for r in self.rels]}


WORDS = {
    'badge': 'Badge name', 'name': 'name', 'place': 'place', 'guild': 'guild', 'no_guild': 'none in the name',
    'also_in': 'Also in the {guild} guild:', 'not_kin': 'A guild is a registered household, not a bloodline.',
    'family': 'Family', 'none': 'no ties stated in the sources.',
    'none_public': 'no ties stated in the public text.',
    'parent': 'parent', 'child': 'child', 'spouse': 'spouse', 'partner': 'partner', 'sibling': 'sibling', 'twin': 'twin',
    'cousin': 'cousin', 'twin_of': 'twin of {name}', 'cousin_of': 'cousin of {name}', 'other_kids': "{name}'s child with someone else:", 'parent_pl': 'parents', 'child_pl': 'children', 'spouse_pl': 'spouses', 'partner_pl': 'partners',
    'sibling_pl': 'siblings', 'twin_pl': 'twins', 'cousin_pl': 'cousins', 'see_above': 'shown above',
    'how_names': 'How names work', 'for_ai': 'For AI readers', 'trees': 'Family trees',
    'trees_intro': 'Every tie the novels and the notes state, drawn as trees. Names link to the character; "+" is a spouse, a partner or the other parent, with their children together below. A name shown twice points back to where it first appears.',
    'ld_page': 'Every #HusbandOutWorld character. A name is NAME PLACE GUILD; a guild is a registered household, not a surname, so a shared guild is not a shared family.',
    'ld_desc': 'A character of the #HusbandOutWorld light novel series.',
    'ld_guild': 'A guild: a registered household, "whether bonded by blood or not". Not a surname.',
}


def family_tree_html(title, nodes, words=None):
    """Reusable component: a family tree as nested lists. See the top of this file and site/css/family-tree.css."""
    w = dict(WORDS, **(words or {}))

    def pill(n):
        label = f'<a href="{esc(n["href"])}">{esc(n["label"])}</a>' if n.get('href') else esc(n['label'])
        extra = f' <span class="family-tree__note">{esc(n["note"])}</span>' if n.get('note') else ''
        ref = f' <span class="family-tree__ref">({esc(w["see_above"])})</span>' if n.get('ref') else ''
        return f'<span class="family-tree__person">{label}</span>{extra}{ref}'

    def li(n):
        out = [f'<li class="family-tree__node">{pill(n)}']
        for b in n.get('beside', []):
            out.append(f' <span class="family-tree__beside">&amp; {pill(b)}</span>')
        sub = []
        for p in n.get('partners', []):
            kids = ''.join(li(k) for k in p.get('children', []))
            rel = f' <span class="family-tree__rel">{esc(p["rel"])}</span>' if p.get('rel') else ''
            other = p.get('others')
            more = (f'<p class="family-tree__other">{esc(other["label"])}</p><ul class="family-tree__kids">'
                    + ''.join(li(k) for k in other['children']) + '</ul>') if other else ''
            rel += ''.join(f' <span class="family-tree__beside">&amp; {pill(b)}</span>' for b in p.get('beside', []))
            sub.append(f'<li class="family-tree__couple"><span class="family-tree__with">+ {pill(p)}{rel}</span>'
                       + (f'<ul class="family-tree__kids">{kids}</ul>' if kids else '') + more + '</li>')
        sub += [li(k) for k in n.get('children', [])]
        if sub:
            out.append(f'<ul class="family-tree__branch">{"".join(sub)}</ul>')
        return ''.join(out) + '</li>'

    head = f'<p class="family-tree__title">{esc(title)}</p>' if title else ''
    return f'<div class="family-tree">{head}<ul class="family-tree__root">{"".join(li(n) for n in nodes)}</ul></div>'
