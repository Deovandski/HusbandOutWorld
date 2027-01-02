/* site/sw.js, the worker that keeps the website working with no signal: what it saves, what it answers with, what it
   leaves alone. The build fills in its __PLACEHOLDERS__ (tools/pwa.py); here they are values of a small website. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { pathToFileURL } from 'node:url';
import { ROOT } from './fake-page.mjs';

const FILE = path.join(ROOT, 'site', 'sw.js');
const HOME = 'https://hoow.test/';
const html = (body, langs = 'ja pt') => `<!doctype html><html lang="en" data-langs="${langs}">${body}`;

/* A worker, the pages its server has, and the copies on the reader's device. `signal: false` is no network at all,
   `slow` a server that never answers. */
function worker(server = {}, kept = new Map()) {
  const heard = {};
  const me = { server, kept, signal: true, slow: false, asked: [], claimed: false, ready: false };
  const href = (r) => (typeof r === 'string' ? new URL(r, HOME).href : r.url);
  const cache = (box) => ({
    match: async (r) => box.get(href(r))?.clone(),
    put: async (r, res) => { box.set(href(r), res); },
    delete: async (r) => box.delete(href(r)),
    keys: async () => [...box.keys()].map((url) => ({ url }))
  });
  const world = vm.createContext({
    URL, Response, console,
    setTimeout: (go, ms) => { me.waited = ms; if (me.slow) setImmediate(go); },
    self: {
      registration: { scope: HOME },
      addEventListener: (kind, go) => { heard[kind] = go; },
      skipWaiting: async () => { me.ready = true; },
      clients: { claim: async () => { me.claimed = true; } }
    },
    caches: {
      open: async (name) => { if (!kept.has(name)) kept.set(name, new Map()); return cache(kept.get(name)); },
      keys: async () => [...kept.keys()],
      delete: async (name) => kept.delete(name)
    },
    fetch: async (r, how) => {
      me.asked.push([href(r).replace(HOME, '/'), how?.cache]);
      if (!me.signal) throw new TypeError('no signal');
      if (me.slow) return new Promise(() => {});
      const address = href(r).replace(HOME, '/');
      const page = server[address] ?? server[address.replace(/\/[?#].*/, '/')];
      if (page?.to) return Object.defineProperties(new Response('moved'), { redirected: { value: true }, url: { value: new URL(page.to, HOME).href } });
      return page === undefined ? new Response('gone', { status: 404 }) : new Response(page);
    },
    __HOMES__: ['', 'ja/'], __EXTRA__: ['favicon.ico', 'site.webmanifest'], __SKIP__: ['google.html'],
    __SAVE_VISITED__: true, __OFFLINE_COLORS__: ['#111', '#eee', '#fc0']
  });
  vm.runInContext(fs.readFileSync(FILE, 'utf8'), world, { filename: pathToFileURL(FILE).href });
  const wait = async (kind) => { let all; heard[kind]({ waitUntil: (p) => { all = p; } }); await all; };
  me.install = () => wait('install');
  me.activate = () => wait('activate');
  /* What a page gets for an address, or nothing when the worker leaves it to the browser. */
  me.get = async (address, { mode = 'no-cors', destination = '', method = 'GET' } = {}) => {
    let answer;
    heard.fetch({ request: { url: new URL(address, HOME).href, mode, destination, method }, respondWith: (p) => { answer = p; } });
    const res = await answer;
    await new Promise((done) => setImmediate(done));
    return res;
  };
  me.visit = (address) => me.get(address, { mode: 'navigate' });
  me.copies = () => [...(kept.get('__PREFIX__-__VERSION__') ?? new Map()).keys()].map((u) => u.replace(HOME, '/')).sort();
  return me;
}

const SITE = {
  '/': html('<link rel="stylesheet" href="/css/site.css?v=1&amp;x=2"><link rel="alternate" href="/index.md"><script src="/js/app.js?v=1"></script><script src="https://other.test/a.js"></script><img src="/big.png">'),
  '/ja/': html('<script defer src="/js/app.js?v=1"></script>'),
  '/css/site.css?v=1&x=2': 'body{}', '/js/app.js?v=1': 'one', '/favicon.ico': 'icon', '/site.webmanifest': '{}',
  '/lore/': html('The lore'), '/big.png': 'picture'
};

test('the build leaves none of its blanks open', () => {
  const built = fs.readFileSync(path.join(ROOT, 'tests', '.site', 'out', 'sw.js'), 'utf8');
  assert.deepEqual(built.replace(/^\/\/.*$/gm, '').match(/__[A-Z_]+__/g), null);
  new vm.Script(built);
});

test('installing saves the home pages with their styles and scripts, once each, and no pictures', async () => {
  const me = worker({ ...SITE });
  await me.install();
  assert.deepEqual(me.copies(), ['/', '/css/site.css?v=1&x=2', '/favicon.ico', '/ja/', '/js/app.js?v=1', '/site.webmanifest']);
  assert.equal(me.asked.filter(([a]) => a === '/js/app.js?v=1').length, 1);
  assert.ok(me.asked.every(([, how]) => how === 'no-cache'), 'it asks the server, not the browser\'s own copy');
  assert.ok(me.ready);
});

test('installing with no signal, or with a page missing, still works', async () => {
  const none = worker({ ...SITE });
  none.signal = false;
  await none.install();
  assert.ok(none.ready && none.copies().length === 0);
  const some = worker({ '/ja/': SITE['/ja/'] });
  await some.install();
  assert.deepEqual(some.copies(), ['/ja/']);
});

test('a new version throws the older copies away, and nothing of another app', async () => {
  const me = worker({}, new Map([['__PREFIX__-old', new Map()], ['__PREFIX__-__VERSION__', new Map()], ['somebody-else', new Map()]]));
  await me.activate();
  assert.deepEqual([...me.kept.keys()], ['__PREFIX__-__VERSION__', 'somebody-else']);
  assert.ok(me.claimed);
});

test('a page that was read opens again with no signal, whatever came after its address', async () => {
  const me = worker({ ...SITE });
  assert.match(await (await me.visit('/lore/?x=1#top')).text(), /The lore/);
  assert.deepEqual(me.copies(), ['/lore/']);
  me.signal = false;
  assert.match(await (await me.visit('/lore/')).text(), /The lore/);
});

test('the newest page wins over the saved one, and a slow server loses to it after four seconds', async () => {
  const me = worker({ ...SITE });
  await me.visit('/lore/');
  me.server['/lore/'] = html('New lore');
  assert.match(await (await me.visit('/lore/')).text(), /New lore/);
  me.slow = true;
  assert.match(await (await me.visit('/lore/')).text(), /New lore/);
  assert.equal(me.waited, 4000);
});

test('a page that moved takes the address along, and a missing one isn\'t saved', async () => {
  const me = worker({ ...SITE, '/lore': { to: '/lore/' } });
  const moved = await me.visit('/lore');
  assert.equal(moved.status, 302);
  assert.equal(moved.headers.get('location'), `${HOME}lore/`);
  assert.equal((await me.visit('/nowhere/')).status, 404);
  assert.deepEqual(me.copies(), []);
});

test('with no signal, a translated page that was never read opens in English, and any other says so', async () => {
  const me = worker({ ...SITE });
  await me.visit('/lore/');
  me.signal = false;
  assert.match(await (await me.visit('/ja/lore/')).text(), /The lore/);
  for (const address of ['/xx/lore/', '/ja/novel/', '/novel/']) {
    const res = await me.visit(address);
    assert.equal(res.status, 503, address);
    assert.match(await res.text(), /You're offline[\s\S]*href="https:\/\/hoow\.test\/"/);
  }
});

test('a style or script with its version comes from the saved copy, and a new version replaces the old one', async () => {
  const me = worker({ ...SITE, '/js/app.js?v=2': 'two' });
  const script = { destination: 'script' };
  assert.equal(await (await me.get('/js/app.js?v=1', script)).text(), 'one');
  me.asked.length = 0;
  assert.equal(await (await me.get('/js/app.js?v=1', script)).text(), 'one');
  assert.equal(me.asked.length, 0);
  assert.equal(await (await me.get('/js/app.js?v=2', script)).text(), 'two');
  assert.deepEqual(me.copies(), ['/js/app.js?v=2']);
});

test('a font, whose address stays the same, comes from the server first', async () => {
  const me = worker({ '/fonts/a.woff2': 'old' });
  const font = { destination: 'font' };
  await me.get('/fonts/a.woff2', font);
  me.server['/fonts/a.woff2'] = 'new';
  assert.equal(await (await me.get('/fonts/a.woff2', font)).text(), 'new');
  me.signal = false;
  assert.equal(await (await me.get('/fonts/a.woff2', font)).text(), 'new');
  assert.equal((await me.get('/fonts/b.woff2', font)).type, 'error');
});

test('pictures, other websites, the Search Console file and anything sent are left to the browser', async () => {
  const me = worker({ ...SITE });
  assert.equal(await me.get('/big.png', { destination: 'image' }), undefined);
  assert.equal(await me.get('https://other.test/a.js', { destination: 'script' }), undefined);
  assert.equal(await me.visit('/google.html'), undefined);
  assert.equal(await me.get('/lore/', { mode: 'navigate', method: 'POST' }), undefined);
  assert.equal(me.asked.length, 0);
});
