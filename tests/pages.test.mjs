/* The scripts of single pages: search, glossary, the world map's page, the webcomic, The Writers' Room, Stats for nerds. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { open, ROOT } from './fake-page.mjs';

const BTS = { hoow: '{"mode":"bts"}' };
const REDUCED = '(prefers-reduced-motion: reduce)';

/* ---- search */
const INDEX = [
  { t: 'Forway', s: 'Places', u: '/lore/cities/#forway', x: 'The great city. ' + 'Roads and more roads. '.repeat(20) + 'Its harbour is old.', xb: 'A secret tunnel.' },
  { t: 'The road to Forway', s: 'Novel', u: '/novel/vol-1/', x: 'Walking.' },
  { t: 'Hidden <b>Forway</b>', s: 'Notes', u: '/lore/x/', x: 'For later.', b: 1 }
];
const found = (page) => page.$$('#search-results a').map((a) => a.textContent);
const serve = { '/data/search.json': INDEX };

test('the search finds by title first, and keeps Behind The Scenes for who asked', async () => {
  const page = await open('/search/?q=forway', { serve });
  assert.equal(page.find('#search-page-input').value, 'forway');
  assert.deepEqual(found(page), ['Forway', 'The road to Forway']);
  await page.type('#search-page-input', 'harbour old');
  assert.deepEqual(found(page), ['Forway']);
  assert.match(page.text('#search-results .muted'), /^….*Its harbour is old\.$/, 'the part of the text with the word in it');
  await page.type('#search-page-input', 'tunnel');
  assert.deepEqual(found(page), []);
  const nothing = page.text('#search-results');
  await page.press('.mode-switch');
  page.find('#spoiler-dialog').close('ok');
  assert.deepEqual(found(page), ['Forway'], 'the results follow the switch');
  assert.equal(page.saved('hoow').mode, 'bts', 'and the choice is kept');
  await page.type('#search-page-input', 'forway');
  assert.deepEqual(found(page), ['Forway', 'The road to Forway', 'Hidden <b>Forway</b>'], 'markup stays text');
  await page.type('#search-page-input', 'f');
  assert.equal(page.$$('#search-results li').length, 0, 'one letter is too little');
  await page.type('#search-page-input', 'zzz');
  assert.ok(nothing && page.text('#search-results') && page.text('#search-results') !== nothing, 'each mode has its own words for nothing');
});

test('Settings on the search page are kept too', async () => {
  const page = await open('/search/', { serve });
  await page.pick('[data-setting="theme"]', 'light');
  assert.equal(page.saved('hoow').theme, 'light');
});

test('a search that could not load says so, and tries again', async () => {
  const files = { '/data/search.json': null };
  const page = await open('/search/?q=forway', { serve: files });
  assert.ok(page.text('#search-results .muted'));
  files['/data/search.json'] = INDEX;
  await page.type('#search-page-input', 'forwa');
  assert.equal(found(page).length, 2);
});

test('a translated page searches in its language, or else in English', async () => {
  const ar = [{ t: 'فورواي', e: 'Forway', s: 'مدن', u: '/lore/cities/#forway', x: 'مدينة' }];
  const local = { hoow: '{"lang":"ar"}' };
  const page = await open('/ar/search/?q=forway', { local, serve: { '/data/search.ar.json': ar } });
  assert.deepEqual(found(page), ['فورواي'], 'its English name finds it too');
  assert.equal(page.$$('#search-results a')[0].getAttribute('href'), '/ar/lore/cities/#forway');
  const without = await open('/ar/search/?q=forway', { local, serve: { '/data/search.ar.json': null, ...serve } });
  assert.equal(found(without).length, 2);
});

test('the real search index finds the famous ones', async () => {
  const page = await open('/search/?q=sinoi');
  assert.ok(found(page).some((t) => t.includes('Sinoi')));
});

test('the glossary narrows down as somebody types', async () => {
  const page = await open('/glossary/');
  const box = page.find('input[data-filter]'), rows = page.$$(box.dataset.filter), shown = () => rows.filter((li) => li.style.display !== 'none');
  await page.type(box, 'Forway');
  assert.ok(shown().length > 0 && shown().length < rows.length / 2);
  assert.ok(shown().every((li) => /forway/i.test(li.textContent)));
  await page.type(box, '');
  assert.equal(shown().length, rows.length);
});

test('the scribe writes what is typed, in the Vraki letters', async () => {
  const page = await open('/', { html: '<html><body><input id="scribe-in" value="Hello"><p id="scribe-out"></p></body></html>', scripts: ['app.js'] });
  assert.equal(page.text('#scribe-out'), 'Hello');
  await page.type('#scribe-in', 'Peeta');
  assert.equal(page.text('#scribe-out'), 'Peeta');
});

/* ---- the Interactive World Map's page: the map itself is Vraki Atlas's, and tested there */
const MODULES = {
  '/data/shared-map/map/vraki-map.js': `export const mount = async (host, options) => { host.its = options; host.opened = [];
    host.vrakiMap = { open: async (key) => { host.opened.push(key); return key !== 'places/nowhere'; } }; };`,
  '/data/shared-map/map/vraki-travel.js': 'export const mount = async (host, options) => { host.its = options; };'
};
test('the world map gets its words, links, layers and day from the page', async () => {
  const page = await open('/lore/map/', { modules: MODULES, now: '2019-01-05T12:00Z' });
  await page.pass(20);
  const world = page.find('.map-world'), its = world.its;
  assert.deepEqual([...its.day], [5, 1, 1039]);
  assert.equal(its.snow, 0);
  assert.ok(its.on.includes('roads') && its.offer.includes('seasons') && !its.on.includes('towns'));
  assert.equal(its.remember, 'hoow-world-map');
  assert.match(its.words['layer-towns'], /draft/i, 'the pictures of the towns say that they are drafts');
  assert.ok(its.links['places/forway'].href.includes('/lore/'));
  assert.equal(page.find('.map-travel').its.rules, '/lore/economy/?mode=bts#cat-travel');
  assert.match(page.text('[data-cm-date]'), /1039 A\.G\. Asa 5$/, "the Bahyum-meter shows the map's day");
});

test('what the map says about a place is its card', async () => {
  const page = await open('/lore/map/', { modules: MODULES });
  await page.pass(20);
  const world = page.find('.map-world'), about = page.find('.map-about');
  const [one, ...more] = world.its.actions({ list: 'places', id: 'forway' });
  assert.equal(more.length, 0);
  one.run();
  assert.ok(about.open && /Forway/.test(about.textContent));
  await page.press(about);
  assert.ok(!about.open, 'a press beside it closes it');
  assert.equal(world.its.actions({ list: 'places', id: 'nowhere' }).length, 0);
  const shared = page.$$('.map-card[data-circles]').map((c) => c.dataset.circles.split(' ')).flat().find((c, i, all) => all.indexOf(c) !== i);
  const roads = world.its.actions({ list: 'circles', id: shared });
  assert.ok(roads.length > 1 && new Set(roads.map((r) => r.words)).size === roads.length, 'a circle on two roads offers both');
  await page.press(page.find('#forway .map-card__show'));
  assert.deepEqual(world.opened, ['places/forway']);
});

test("an old link still finds its place on the map", async () => {
  const page = await open('/lore/map/#forway', { modules: MODULES });
  await page.pass(20);
  const world = page.find('.map-world');
  page.here.hash = '#sanbi-the-market';
  await page.send(page.window, 'hashchange');
  page.here.hash = '#nowhere';
  await page.send(page.window, 'hashchange');
  assert.deepEqual(world.opened, ['places/forway', 'places/sanbi-the-market', 'places/nowhere']);
  const ar = await open('/ar/lore/map/', { modules: MODULES, local: { hoow: '{"lang":"ar"}' } });
  await ar.pass(20);
  assert.ok(ar.find('.map-travel').its.rules.startsWith('/ar/lore/economy/'));
  assert.match(ar.find('.map-world').its.names['places/forway'] ?? '', /[\u0600-\u06ff]/, 'names in its language');
});

/* ---- the webcomic */
const EPISODE = '/webcomic/vol-1/chapter-1-1/';
test('the webcomic keeps the place, and the list shows what was read', async () => {
  const tall = (at) => (w, d) => {
    d.querySelector('.wc-strip').getBoundingClientRect = () => ({ top: at.y, bottom: at.y + 40000, height: 40000 });
    d.querySelectorAll('.wc-strip img').forEach((img, i) => { img.getBoundingClientRect = () => ({ top: at.y + i * 550 }); });
  };
  const at = { y: 0 };
  const page = await open(EPISODE, { before: tall(at) });
  const root = page.document.documentElement;
  const scroll = async (y) => { at.y = -y; page.window.scrollY = y; await page.send(page.window, 'scroll'); await page.pass(400); };
  await scroll(5500);
  assert.ok(root.classList.contains('wc-hide'), 'reading on hides the bars');
  assert.equal(page.saved('hoow-webcomic').last.slice, 11);
  await scroll(5400);
  assert.ok(!root.classList.contains('wc-hide'));
  await page.press('.wc-strip');
  assert.ok(root.classList.contains('wc-hide'));
  const list = await open('/webcomic/', { local: { 'hoow-webcomic': page.window.localStorage.getItem('hoow-webcomic') } });
  assert.ok(!list.find('[data-wc-continue]').hidden);
  assert.ok(list.find('[data-wc-continue]').href.endsWith(EPISODE + '#s-11'));
  assert.equal(list.$$('.ep-card.read').length, 0);
  await scroll(39900);
  assert.equal(page.find('.wc-progress span').style.width, '100.0%');
  assert.deepEqual(page.saved('hoow-webcomic').done, [EPISODE]);
  const read = await open('/webcomic/', { local: { 'hoow-webcomic': page.window.localStorage.getItem('hoow-webcomic') } });
  assert.deepEqual(read.$$('.ep-card.read').map((a) => a.getAttribute('href')), [EPISODE]);
  await page.key('body', 'ArrowRight');
  await page.key('body', 'ArrowLeft');
  await page.key('body', 'ArrowLeft', { altKey: true });
  assert.deepEqual(page.moved.map((to) => new URL(to).pathname), ['/webcomic/vol-1/chapter-1-2/', '/webcomic/vol-1/prologue/']);
});

/* ---- The Writers' Room */
test('the graph counts words, then lines, by mouse and by keys', async () => {
  const page = await open('/writers-room/', { local: BTS });
  await page.pass(20);
  const plot = page.find('.line-chart__plot'), rows = page.$$('[data-line-chart] tr[data-date]');
  const cells = (tr, what = 0) => [...tr.querySelectorAll('td')].map((td) => (td.dataset.v ? Number(td.dataset.v).toLocaleString('en-US') : '')).filter((v, i) => i % 2 === what);
  const now = () => [0, 1].map((i) => page.text(`[data-lc-value="${i}"]`));
  assert.deepEqual(now(), cells(rows.at(-1)));
  await page.key(plot, 'Home');
  assert.deepEqual(now(), cells(rows[0]));
  await page.key(plot, 'ArrowRight');
  assert.deepEqual(now(), cells(rows[1]));
  await page.point(plot, 'pointermove', 399, 9);
  assert.deepEqual(now(), cells(rows.at(-1)));
  await page.point(plot, 'pointerdown', 0, 9);
  assert.deepEqual(now(), cells(rows[0]));
  await page.press('[data-lc-measure="1"]');
  assert.deepEqual(now(), cells(rows.at(-1), 1));
  assert.equal(page.$$('.line-chart__line').length, 2);
  assert.ok(page.$$('.line-chart__mark').length >= 3);
});

test('the raw notes and the sheet to copy', async () => {
  const page = await open('/writers-room/', { local: BTS });
  const pick = page.find('[data-pick]'), name = pick.dataset.pick;
  const shown = () => page.$$(`[data-pick-show^="${name}:"]`).filter((p) => !p.hidden).map((p) => p.dataset.pickShow);
  const before = shown();
  await page.press(pick.children[1]);
  assert.ok(before.every((s) => !shown().includes(s)) && shown().every((s) => s === `${name}:${pick.children[1].dataset.value}`));
  await page.press('[data-room-copy]');
  assert.equal(page.copied[0].split('\n').length, page.find('[data-room-sheet]').children.length);
  const say = () => page.$$('[data-room-copy] [data-k]').filter((s) => !s.hidden).map((s) => s.dataset.k);
  assert.deepEqual(say(), ['copied']);
  await page.pass(2500);
  assert.deepEqual(say(), ['copy']);
  page.window.navigator.clipboard = null;
  page.window.getSelection = () => ({ selectAllChildren: (el) => { page.selected = el; } });
  await page.press('[data-room-copy]');
  assert.ok(say()[0] === 'failed' && page.selected === page.find('[data-room-sheet]'));
});

/* ---- the seasons of the world map */
/* A graphics card that remembers the numbers it was given. */
function card() {
  const told = {}, calls = [];
  const gl = new Proxy({}, { get: (_, k) => (k === 'getProgramParameter' ? () => true : k === 'getUniformLocation' ? (p, n) => n : k === 'uniform1f' ? (at, v) => { told[at] = v; }
    : /^[A-Z]/.test(k) ? 1 : (...a) => { calls.push(k); return k.startsWith('create') ? {} : 0; }) });
  return { gl, told, calls };
}
const withCard = (made) => (w, d) => {
  w.WebGLRenderingContext = class {};
  Object.getPrototypeOf(d.createElement('canvas')).getContext = (kind) => (kind === 'webgl' ? made.gl : null);
};
const ROOM = { local: BTS, now: '2027-01-02T12:00Z' };

test('the year slider draws the day, and only loads what the day needs', async () => {
  const made = card(), page = await open('/writers-room/', { ...ROOM, before: withCard(made) });
  assert.ok(!page.find('.season-map__tools').hidden);
  assert.ok(!page.fetched.some((f) => f.includes('/seasons/')), 'nothing loads before somebody moves it');
  const move = async (day) => { await page.pick('[data-season-day]', String(day)); await page.pass(20); };
  const rules = JSON.parse(fs.readFileSync(path.join(ROOT, 'content/seasons/seasons.json'), 'utf8'));
  await move(0);
  const look = page.window.SeasonMap.steps(rules).look;
  for (const day of [0, 100, 200, 300]) {
    await move(day);
    const l = look(day);
    assert.equal(made.told.part, l.from === l.to ? 0 : l.part, String(day));
    assert.equal(made.told.aIsSummer, l.from === 'summer' ? 1 : 0);
    assert.equal(made.told.snow, 0, 'snow never comes by itself');
  }
  await page.pick('[data-season-snow]', '50');
  await page.pass(20);
  assert.equal(made.told.snow, 0.5);
  assert.equal(page.find('[data-season-snow]').getAttribute('aria-valuetext'), '50%');
  assert.equal(new Set(page.fetched.filter((f) => f.endsWith('.webp'))).size, page.fetched.filter((f) => f.endsWith('.webp')).length, 'each picture once');
  await page.pass(1000);
  assert.match(page.text('[data-cm-date]'), new RegExp(`^.*${page.find('[data-season-map]').dataset.year} A\\.G\\.`), 'the Bahyum-meter follows the slider');
  const canvas = page.find('.season-map canvas'), was = made.calls.length;
  await page.send(canvas, 'webglcontextlost');
  await page.send(canvas, 'webglcontextrestored');
  await page.pass(20);
  assert.ok(made.calls.length > was && made.told.snow === 0.5, 'it draws again after the browser takes the card away');
});

test('the year plays day after day until somebody stops it', async () => {
  const page = await open('/writers-room/', { ...ROOM, before: withCard(card()) });
  const day = page.find('[data-season-day]'), start = Number(day.value), play = '[data-season-play]';
  await page.press(play);
  await page.pass(1000);
  assert.ok(Number(day.value) > start + 5);
  assert.equal(page.find(play).getAttribute('aria-pressed'), 'true');
  await page.press(play);
  const at = day.value;
  await page.pass(1000);
  assert.equal(day.value, at);
  const spots = page.$$('[data-season-spot]');
  await page.press(spots[1]);
  assert.match(page.find('.season-map__inner').style.transform, /scale\((?!1\))/);
  await page.press(spots[0]);
  assert.match(page.find('.season-map__inner').style.transform, /scale\(1\)/);
});

test('a season that cannot load says so, and an old browser keeps the picture', async () => {
  const page = await open('/writers-room/', { ...ROOM, serve: { '/data/seasons/winter.webp': null }, before: withCard(card()) });
  await page.pick('[data-season-day]', '300');
  await page.pass(50);
  assert.equal(page.text('[data-season-name]'), page.text('.season-map__words [data-k="failed"]'));
  const old = await open('/writers-room/', ROOM);
  assert.ok(old.find('.season-map__tools').hidden);
  await assert.rejects(old.window.SeasonMap.cover('/data/seasons'), /no WebGL/);
  assert.throws(() => old.window.SeasonMap.steps({ format: 2 }), /newer than this script/);
});

test("the steps of the seasons give Vraki Atlas's own examples", async () => {
  const read = (name) => JSON.parse(fs.readFileSync(path.join(ROOT, 'content/seasons', name), 'utf8'));
  const page = await open('/writers-room/', ROOM), S = page.window.SeasonMap.steps(read('seasons.json')), all = read('examples.json').look;
  assert.ok(all.length > 100);
  for (const [day, from, to, part] of all) {
    const got = S.look(day);
    assert.ok(got.from === from && got.to === to && Math.abs(got.part - part) < 1e-3, `day ${day}`);
  }
  assert.equal(S.day(S.months[1][0], 1), S.months[0][1]);
  assert.throws(() => S.day('May', 1), /no month May/);
});

/* ---- Stats for nerds */
const line = (page, k) => page.text(`[data-v="${k}"]`);
test('the terminal types every line, and leaves none open', async () => {
  const page = await open('/debug/', { local: { hoow: '{"mode":"bts"}' } });
  await page.pass(1000);
  const term = page.find('.debug-terminal');
  await page.pass(6000);
  assert.ok(!term.hasAttribute('data-typing'));
  const values = page.$$('.debug-terminal [data-v]');
  assert.ok(values.length > 50);
  assert.deepEqual(values.filter((v) => ['', '...'].includes(v.textContent.trim())).map((v) => v.dataset.v), []);
  assert.match(line(page, 'saved'), /bts/);
  assert.equal(line(page, 'viewport'), '1280×800');
  assert.match(line(page, 'pages'), /^\d+ × \d+ languages$/);
  const before = line(page, 'uptime');
  await page.pass(5000);
  assert.notEqual(line(page, 'uptime'), before, 'the clock goes on');
  assert.deepEqual(page.saved('hoow'), { mode: 'bts' }, 'it saves nothing');
});

test('a key or a press types the rest at once', async () => {
  for (const stop of [(p) => p.send(p.window, 'keydown', { key: 'a' }), (p) => p.press('.terminal__screen')]) {
    const page = await open('/debug/');
    const term = page.find('.debug-terminal');
    for (let i = 0; i < 400 && !term.hasAttribute('data-typing'); i++) await page.pass(10);
    assert.ok(term.hasAttribute('data-typing'));
    await stop(page);
    assert.ok(!term.hasAttribute('data-typing') && line(page, 'path') === '/debug/');
  }
  const calm = await open('/debug/', { media: [REDUCED] });
  for (let i = 0; i < 50; i++) await calm.pass(10);
  assert.ok(!calm.find('.debug-terminal').hasAttribute('data-typing'));
});

const STATS = { code: { repo: 'A/B', repoUrl: 'javascript:alert(1)', public: true, run: 7, runUrl: 'https://github.com/A/B/actions/runs/7', builtBy: 'CI', builtAt: '2027-01-02T10:00:00Z', branch: 'main', commit: '0123456789', commitSubject: 'A change', commitUrl: 'https://github.com/A/B/commit/0123456789', commitDate: '2027-01-02T09:00:00Z', pr: 3, prUrl: 'https://github.com/A/B/pull/3', tools: { node: '22', astro: '' } },
  site: { url: 'https://www.husbandoutworld.com/', pages: 100, languages: 15, files: 2000, bytes: 5 * 1024 * 1024, byType: { webp: { bytes: 2048 } }, serviceWorker: 'v9' },
  i18n: { indexCoverage: 0.9, english: { pages: 100, segments: 400, words: 12345 }, languages: [{ code: 'ja', name: '日本語', percent: 25, segments: 100, pagesIndexed: 1 }, { code: 'en', name: 'English', percent: 100, segments: 400, pagesIndexed: 100 }] } };
const RICH = (w) => {
  Object.assign(w.navigator, { userAgent: 'Mozilla/5.0 Firefox/140.0', hardwareConcurrency: 8, deviceMemory: 8, cookieEnabled: true, connection: { type: 'wifi', effectiveType: '4g', downlink: 10, rtt: 50, saveData: false },
    storage: { estimate: async () => ({ usage: 2048, quota: 4096 }), persisted: async () => true }, getBattery: async () => ({ level: 0.5, charging: true }),
    serviceWorker: { controller: {}, getRegistration: async () => ({ scope: 'https://www.husbandoutworld.com/' }), register: async () => ({}), addEventListener() {} } });
  w.caches = { keys: async () => ['pages'], open: async () => ({ keys: async () => [1, 2, 3] }) };
  const entry = { nextHopProtocol: 'h2', workerStart: 0, transferSize: 0, domainLookupStart: 0, domainLookupEnd: 3, connectStart: 3, connectEnd: 9, secureConnectionStart: 5, startTime: 0, responseStart: 20, responseEnd: 30, domContentLoadedEventEnd: 50, loadEventEnd: 90, decodedBodySize: 1000 };
  w.performance.getEntriesByType = (t) => (t === 'navigation' ? [entry] : [{ transferSize: 1024 }]);
  w.performance.getEntriesByName = () => [{ startTime: 42 }];
  w.performance.memory = { usedJSHeapSize: 1048576, totalJSHeapSize: 2097152, jsHeapSizeLimit: 4194304 };
  w.PerformanceObserver = class { static supportedEntryTypes = ['layout-shift']; observe({ type }) { this.type = type; } takeRecords() { return this.type === 'layout-shift' ? [{ value: 0.01 }, { value: 1, hadRecentInput: true }] : [{ startTime: 60 }]; } disconnect() {} };
};
test('what a browser shares is said, and a link only ever goes somewhere safe', async () => {
  const page = await open('/debug/', { serve: { '/stats.json': STATS }, before: RICH, media: [REDUCED] });
  await page.pass(3000);
  const says = { repo: 'A/B', visibility: 'public', build: '#7 · CI', commit: '0123456 A change', pr: '#3', tools: 'node 22', deployed: '2000 files · 5.0 MB', types: 'webp 2.0 KB', novel: 'n/a', browser: 'Firefox 140.0', cpu: '8 logical cores',
    connection: 'wifi · 4g', rtt: '50 ms (estimate)', battery: /^50% · /, caches: 'pages: 3 files', storage: /^2\.0 KB used of 4\.0 KB/, sw: /v9 · scope \/$/, protocol: 'h2', tls: '4 ms', load: '90 ms', fcp: '42 ms', lcp: '60 ms', cls: '0.010', heap: /^1\.0 MB used/, ping: /3 HEAD requests/ };
  for (const [k, want] of Object.entries(says)) want instanceof RegExp ? assert.match(line(page, k), want, k) : assert.equal(line(page, k), want, k);
  assert.ok(!page.$('[data-v="repo"] a'), 'a script is no address');
  assert.equal(page.find('[data-v="pr"] a').getAttribute('href'), 'https://github.com/A/B/pull/3');
  const langs = page.$$('.term-bar').map((b) => b.textContent);
  assert.match(langs[0], /^\[███░{9}\]  25\.0%$/);
  const gone = await open('/debug/', { serve: { '/stats.json': null }, media: [REDUCED], before: (w) => { w.navigator.userAgent = 'Version/18.1 Safari'; } });
  await gone.pass(3000);
  assert.equal(line(gone, 'repo'), gone.text('.debug-words [data-k="noStats"]'));
  assert.equal(line(gone, 'browser'), 'Safari 18.1');
});
