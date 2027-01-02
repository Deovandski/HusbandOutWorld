/* For the tests of site/js (tests/*.test.mjs): opens a page of the built website in Node, without a browser, with its own
   scripts on it. What a visitor does is a press, a choice or a word typed, and time only passes when the test says so.

     import { open } from './fake-page.mjs';
     const page = await open('/lore/map/', { local: { hoow: '{"mode":"bts"}' } });
     await page.press('.mode-switch');
     await page.pass(5000);                      // five seconds, in no time

   open(address, options)
     address   the page's address ("/ar/lore/?x=1#sanbi"), from the website that pytest built (tests/.site)
     local     what the browser had saved before the visit
     now       the moment of the visit, UTC ("2027-01-02T12:00Z")
     serve     files of the test's own ("/data/x.json": an object or text; null: it's missing)
     modules   what a script gets when it imports an address ({ '/data/x.js': 'export const a = 1' })
     html      a page written in the test, in place of the website's
     scripts   the scripts a page of the test's own loads, from site/js ("line-chart.js")
     media     the media queries that are true ("(prefers-reduced-motion: reduce)")
     before    a function that gets the window before any script runs (a browser's own features, a smaller screen)
   It gives { window, document, moved, fetched, copied, asked, downloads, ... }: where the page sent the visitor, what it
   loaded, copied, asked and saved.

   Each page has a world of its own, so a test can open several. Node has no layout, so nothing here can say how something
   looks: that takes a browser. After Vraki-West-March-Campaign-D-D's tools/fake-page.js, whose scripts are modules. */
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { pathToFileURL } from 'node:url';
import { parseHTML } from 'linkedom';

process.env.TZ = 'UTC';   // the visitor's clock

export const ROOT = path.resolve(import.meta.dirname, '..');
const SITE = path.join(ROOT, 'tests', '.site', 'out');
const HOME = 'https://www.husbandoutworld.com';
const JS = path.join(ROOT, 'site', 'js');

const turn = () => new Promise((done) => setImmediate(done));
async function settle() { for (let i = 0; i < 6; i++) await turn(); }

function storage(start) {
  const kept = new Map(Object.entries(start));
  return new Proxy({
    getItem: (k) => (kept.has(String(k)) ? kept.get(String(k)) : null),
    setItem: (k, v) => void kept.set(String(k), String(v)),
    removeItem: (k) => void kept.delete(String(k)),
    key: (i) => [...kept.keys()][i] ?? null,
    clear: () => kept.clear()
  }, { get: (own, k) => (k === 'length' ? kept.size : own[k]), ownKeys: () => [...kept.keys()], getOwnPropertyDescriptor: (o, k) => (kept.has(k) ? { value: kept.get(k), enumerable: true, configurable: true } : undefined) });
}

/* Time that only moves with pass(): timers and frames run in their order, each at its own moment. */
function clock(start) {
  let now = 0, n = 0;
  const due = new Map();
  const set = (fn, ms = 0, every, ...more) => { due.set(++n, { at: now + Math.max(every ? 1 : 0, +ms || 0), fn, every: every ? Math.max(1, ms) : 0, more, n }); return n; };
  return {
    setTimeout: (fn, ms, ...more) => set(fn, ms, false, ...more),
    setInterval: (fn, ms, ...more) => set(fn, ms, true, ...more),
    requestAnimationFrame: (fn) => set(() => fn(now), 16),
    clear: (id) => void due.delete(id),
    now: () => now,
    date: () => start + now,
    async pass(ms) {
      const end = now + ms;
      await settle();
      for (;;) {
        const [next] = [...due.values()].filter((t) => t.at <= end).sort((a, b) => a.at - b.at || a.n - b.n);
        if (!next) break;
        now = Math.max(now, next.at);
        if (next.every) next.at = now + next.every; else due.delete(next.n);
        next.fn(...next.more);
        await turn();
      }
      now = end;
      await settle();
    }
  };
}

export async function open(address, { local = {}, now = '2027-01-02T12:00:00Z', serve = {}, modules = {}, html, scripts = [], media = [], before } = {}) {
  const here = new URL(address, HOME);
  if (html === undefined) {
    const file = path.join(SITE, here.pathname, 'index.html');
    if (!fs.existsSync(file)) throw new Error(`${here.pathname} isn't in tests/.site. Run "python3 -m pytest" first: it builds the website there.`);
    html = fs.readFileSync(file, 'utf8');
  }
  const page = { moved: [], fetched: [], copied: [], asked: [], downloads: [], opened: [], printed: 0, yes: true, errors: [] };
  const dom = parseHTML(html);
  const { document } = dom;
  const time = clock(Date.parse(now));

  /* ---- the window */
  const window = vm.createContext({});
  const w = { };
  const heard = {}, asks = [];
  /* turn('(orientation: portrait)', true): a media query changes. */
  page.turn = async (q, on) => { media = media.filter((m) => m !== q).concat(on ? q : []); asks.filter((a) => a[0] === q).forEach((a) => a[1]({ matches: on, media: q })); await settle(); };
  const go = (to) => void page.moved.push(new URL(to, here).href);
  Object.assign(w, {
    document, console: { ...console, warn: (...a) => page.errors.push(a.join(' ')) },
    setTimeout: time.setTimeout, clearTimeout: time.clear, setInterval: time.setInterval, clearInterval: time.clear,
    requestAnimationFrame: time.requestAnimationFrame, cancelAnimationFrame: time.clear, requestIdleCallback: (fn) => time.setTimeout(fn, 1),
    performance: { now: time.now, getEntriesByType: () => [], getEntriesByName: () => [], mark() {}, measure() {}, timeOrigin: time.date() },
    addEventListener: (type, fn) => void (heard[type] ||= new Set()).add(fn), removeEventListener: (type, fn) => void heard[type]?.delete(fn),
    dispatchEvent: (ev) => { [...(heard[ev.type] || [])].forEach((fn) => fn.call(window, ev)); return true; },
    localStorage: storage(local), sessionStorage: storage({}),
    location: {
      get href() { return here.href; }, set href(to) { go(to); }, get hash() { return here.hash; }, set hash(h) { here.hash = h; },
      get origin() { return here.origin; }, get pathname() { return here.pathname; }, get search() { return here.search; }, get host() { return here.host; },
      get hostname() { return here.hostname; }, get protocol() { return here.protocol; }, replace: go, assign: go, reload: () => go(here.href), toString: () => here.href
    },
    history: { state: null, length: 1, back() {}, pushState: (s, t, to) => void (here.href = new URL(to ?? '', here).href), replaceState: (s, t, to) => void (here.href = new URL(to ?? '', here).href) },
    navigator: { language: 'en-US', languages: ['en-US'], userAgent: 'Node', onLine: true, platform: '', maxTouchPoints: 0, clipboard: { writeText: async (t) => void page.copied.push(t) } },
    matchMedia: (q) => ({ get matches() { return media.includes(q); }, media: q, addEventListener: (t, fn) => void asks.push([q, fn]), removeEventListener() {} }),
    confirm: (q) => { page.asked.push(q); return page.yes; }, print: () => void page.printed++, open: (to) => void page.opened.push(to),
    scrollTo() {}, scrollBy() {}, scrollX: 0, scrollY: 0, innerWidth: 1280, innerHeight: 800, devicePixelRatio: 1, screen: { width: 1280, height: 800, colorDepth: 24 },
    getComputedStyle: (el) => ({ getPropertyValue: () => '', direction: document.documentElement.getAttribute('dir') || 'ltr', display: el?.style?.display || 'block' }),
    CSS: { escape: (s) => String(s).replace(/[^\w-]/g, '\\$&'), supports: () => false },
    URL, URLSearchParams, Blob, File, Response, TextEncoder, TextDecoder, atob, btoa, structuredClone, AbortController, crypto: globalThis.crypto,
    Image: class { constructor() { const img = document.createElement('img'); Object.defineProperty(img, 'src', { set(to) { this.setAttribute('src', to); time.setTimeout(() => (read(to) === null ? this.onerror?.() : this.onload?.()), 1); }, get() { return this.getAttribute('src'); }, configurable: true }); return img; } }, Path2D: class { constructor(d) { this.d = d; } },
    NodeFilter: { SHOW_ELEMENT: 1, SHOW_TEXT: 4, FILTER_ACCEPT: 1, FILTER_REJECT: 2 },
    PerformanceObserver: class { observe() {} disconnect() {} },
    /* What is watched is in sight at once. */
    IntersectionObserver: class { constructor(fn) { this.fn = fn; } observe(el) { time.setTimeout(() => this.fn([{ target: el, isIntersecting: true, intersectionRatio: 1 }], this), 0); } unobserve() {} disconnect() {} },
    ResizeObserver: class { constructor(fn) { this.fn = fn; } observe(el) { time.setTimeout(() => this.fn([{ target: el, contentRect: {} }], this), 0); } unobserve() {} disconnect() {} }
  });
  for (const name of ['Event', 'CustomEvent', 'HTMLElement', 'Element', 'Node', 'MutationObserver', 'customElements', 'DocumentFragment', 'DOMParser']) if (dom[name]) w[name] = dom[name];
  for (const k of Object.keys(w)) Object.defineProperty(window, k, { value: w[k], writable: true, configurable: true, enumerable: true });
  window.window = window.self = vm.runInContext('globalThis', window);
  window.Math = vm.runInContext('Math', window);   // reached from outside, for dice that always fall the same
  window.madeNow = time.date;
  vm.runInContext('Date = class extends Date { constructor(...a) { if (a.length) super(...a); else super(madeNow()); } static now() { return madeNow(); } }', window);
  window.URL.createObjectURL = (blob) => { page.downloads.push(blob); return 'blob:' + page.downloads.length; };
  window.URL.revokeObjectURL = () => {};

  /* ---- the website's files */
  const read = (to) => {
    const name = decodeURIComponent(new URL(to, here).pathname);
    page.fetched.push(name);
    if (name in serve) return serve[name] === null ? null : typeof serve[name] === 'string' ? serve[name] : JSON.stringify(serve[name]);
    const f = path.join(SITE, name.endsWith('/') ? name + 'index.html' : name);
    return f.startsWith(SITE) && fs.existsSync(f) && fs.statSync(f).isFile() ? fs.readFileSync(f) : null;
  };
  window.fetch = async (to) => { const body = read(to); return body === null ? new Response('', { status: 404 }) : new Response(body); };

  fillIn(dom, document, window);
  window.bring_ = (to) => {
    const name = new URL(to, here).pathname;
    page.fetched.push(name);
    if (!(name in modules)) throw new Error(`The page imports ${name}, and the test didn't give it.`);
    return import('data:text/javascript,' + encodeURIComponent(modules[name]));
  };
  /* A script of site/js runs from its own file, so that the coverage knows it. Node can't import from a
     page's world, so import( becomes a word of the same length, and every letter stays where it was. */
  const run = (src, code) => {
    const own = src && path.join(JS, path.basename(new URL(src, here).pathname));
    if (own && fs.existsSync(own)) vm.runInContext(fs.readFileSync(own, 'utf8').replace(/\bimport\(/g, 'bring_('), window, { filename: pathToFileURL(own).href });
    else if (src) { const got = read(src); if (got === null) return false; vm.runInContext(String(got), window, { filename: src }); }
    else vm.runInContext(code, window, { filename: 'the page' });
    return true;
  };
  const append = dom.Element.prototype.appendChild ?? dom.Node.prototype.appendChild;
  document.head && (document.head.appendChild = function (el) {
    const out = append.call(this, el);
    if (el.localName === 'script' && el.getAttribute('src')) time.setTimeout(() => el.dispatchEvent(new dom.Event(run(el.getAttribute('src')) ? 'load' : 'error')), 1);
    else if (el.localName === 'link') time.setTimeout(() => el.dispatchEvent(new dom.Event('load')), 1);
    return out;
  });
  before?.(window, document);
  const inPage = [...document.querySelectorAll('script')].filter((s) => !s.getAttribute('type') || s.getAttribute('type') === 'text/javascript');
  for (const s of inPage.filter((s) => !s.hasAttribute('defer'))) { document.currentScript = s; run(s.getAttribute('src'), s.textContent); }
  document.readyState = 'interactive';   // as in a browser, where the scripts with defer run
  for (const s of inPage.filter((s) => s.hasAttribute('defer'))) { document.currentScript = s; run(s.getAttribute('src')); }
  for (const s of scripts) run('/js/' + s);
  document.currentScript = null;
  document.dispatchEvent(new dom.Event('DOMContentLoaded'));
  document.readyState = 'complete';
  window.dispatchEvent(new dom.Event('load'));
  await settle();

  /* ---- what a visitor does */
  const find = (what) => {
    const el = typeof what === 'string' ? document.querySelector(what) : what;
    if (!el) throw new Error(`There is no ${what} on the page.`);
    return el;
  };
  const send = async (what, type, more = {}) => {
    const el = what === window ? window : find(what);
    const ev = new dom.Event(type, { bubbles: true, cancelable: true });
    for (const [k, v] of Object.entries(more)) Object.defineProperty(ev, k, { value: v, configurable: true });
    el.dispatchEvent(ev);
    await settle();
    return ev;
  };
  Object.assign(page, {
    window, document, here, find, send, settle, pass: time.pass, run,
    $: (q) => document.querySelector(q), $$: (q) => [...document.querySelectorAll(q)],
    text: (q) => find(q).textContent.replace(/\s+/g, ' ').trim(),
    press: (what, more) => send(what, 'click', { button: 0, ...more }),
    key: (what, name, more) => send(what, 'keydown', { key: name, ...more }),
    async type(what, text) { const el = find(what); el.value = text; await send(el, 'input'); },
    async pick(what, value) { const el = find(what); if (typeof value === 'boolean') el.checked = value; else el.value = value; await send(el, 'input'); await send(el, 'change'); },
    /* A finger or the mouse: point('canvas', 'pointerdown', 10, 20). */
    point: (what, type, x, y, more) => send(what, type, { clientX: x, clientY: y, pageX: x, pageY: y, offsetX: x, offsetY: y, pointerId: 1, pointerType: 'mouse', isPrimary: true, button: 0, buttons: type === 'pointerup' ? 0 : 1, ...more }),
    saved: (k) => JSON.parse(window.localStorage.getItem(k) ?? 'null')
  });
  return page;
}

/* What linkedom leaves out and the scripts use. */
function fillIn(dom, document, window) {
  const proto = dom.HTMLElement.prototype, all = dom.Element.prototype;
  const own = (on, name, value) => Object.defineProperty(on, name, { value, writable: true, configurable: true });
  const add = (name, value) => { if (!(name in proto)) own(proto, name, value); };
  const box = { x: 0, y: 0, left: 0, top: 0, right: 400, bottom: 300, width: 400, height: 300 };
  own(all, 'getBoundingClientRect', () => ({ ...box }));
  for (const [name, value] of Object.entries({ offsetWidth: 400, offsetHeight: 300, clientWidth: 400, clientHeight: 300, scrollWidth: 0, scrollHeight: 0, offsetTop: 0, offsetLeft: 0, scrollTop: 0, scrollLeft: 0 })) own(all, name, value);
  for (const name of ['scrollIntoView', 'setPointerCapture', 'releasePointerCapture', 'select', 'scrollTo', 'scrollBy', 'animate']) own(all, name, () => {});
  own(all, 'getComputedTextLength', function () { return this.textContent.length * 8; });
  own(all, 'hasPointerCapture', () => false);
  own(all, 'offsetParent', document.body);
  own(proto, 'showModal', function () { this.setAttribute('open', ''); });
  own(proto, 'show', function () { this.setAttribute('open', ''); });
  own(proto, 'close', function (v) { if (!this.hasAttribute('open')) return; if (v !== undefined) this.returnValue = v; this.removeAttribute('open'); this.dispatchEvent(new dom.Event('close')); });
  add('play', async () => {}); add('pause', () => {});
  Object.defineProperty(proto, 'open', { get() { return this.hasAttribute('open'); }, set(v) { const was = this.hasAttribute('open'); this.toggleAttribute('open', !!v); if (was !== !!v && this.localName === 'details') this.dispatchEvent(new dom.Event('toggle')); }, configurable: true });
  for (const [name, value] of Object.entries({ referrer: '', readyState: 'loading', visibilityState: 'visible', hidden: false, currentScript: null, fonts: { ready: Promise.resolve(), load: async () => [], status: 'loaded' } })) own(document, name, value);
  let active = null;
  Object.defineProperty(document, 'activeElement', { get: () => (active && document.contains(active) ? active : document.body), configurable: true });
  own(proto, 'focus', function () { active = this; });
  own(proto, 'blur', function () { if (active === this) active = null; });
  document.execCommand ??= () => true;
  /* A link's href is the whole address, in a browser. */
  const link = Object.getPrototypeOf(document.createElement('a')), at = () => window.location.href;
  Object.defineProperty(link, 'href', {
    get() { const to = this.getAttribute('href'); return to === null ? '' : URL.canParse(to, at()) ? new URL(to, at()).href : to; },
    set(v) { this.setAttribute('href', v); }, configurable: true
  });
  for (const k of ['pathname', 'search', 'hash', 'host', 'origin']) Object.defineProperty(link, k, { get() { return new URL(this.href, at())[k]; }, configurable: true });
  /* A list's value is its chosen option's, in a browser. */
  const select = Object.getPrototypeOf(document.createElement('select')), options = (el) => [...el.querySelectorAll('option')];
  const valueOf = (o) => (o.hasAttribute('value') ? o.getAttribute('value') : o.textContent.trim());
  Object.defineProperty(select, 'value', {
    get() { const rows = options(this), on = rows.find((o) => o.hasAttribute('selected')) || rows[0]; return on ? valueOf(on) : ''; },
    set(v) { options(this).forEach((o) => o.toggleAttribute('selected', valueOf(o) === String(v))); }, configurable: true
  });
  Object.defineProperty(select, 'selectedIndex', { get() { const rows = options(this); return Math.max(0, rows.findIndex((o) => o.hasAttribute('selected'))); }, set(i) { options(this).forEach((o, n) => o.toggleAttribute('selected', n === i)); }, configurable: true });
  Object.defineProperty(Object.getPrototypeOf(document.createElement('input')), 'valueAsDate', { get() { return Number.isNaN(Date.parse(this.value)) ? null : new Date(this.value); }, configurable: true });
  const field = Object.getPrototypeOf(document.createElement('input')), was = Object.getOwnPropertyDescriptor(field, 'value');
  Object.defineProperty(field, 'value', { get() { return String(was.get.call(this) ?? ''); }, set(v) { was.set.call(this, String(v)); }, configurable: true });
  for (const k of ['min', 'max', 'step']) Object.defineProperty(field, k, { get() { return this.getAttribute(k) ?? ''; }, set(v) { this.setAttribute(k, v); }, configurable: true });
  /* One radio button on puts the others of its name out. */
  Object.defineProperty(field, 'checked', {
    get() { return this.hasAttribute('checked'); },
    set(on) {
      if (on && this.getAttribute('type') === 'radio') document.querySelectorAll('input[type="radio"]').forEach((r) => { if (r.getAttribute('name') === this.getAttribute('name')) r.toggleAttribute('checked', false); });
      this.toggleAttribute('checked', !!on);
    }, configurable: true
  });
  Object.defineProperty(Object.getPrototypeOf(document.createElement('button')), 'value', { get() { return this.getAttribute('value') ?? ''; }, set(v) { this.setAttribute('value', v); }, configurable: true });
  /* A form's fields, by their name. */
  Object.defineProperty(Object.getPrototypeOf(document.createElement('form')), 'elements', {
    get() {
      const rows = [...this.querySelectorAll('input, select, textarea, button')];
      for (const el of rows) {
        const name = el.getAttribute('name');
        if (!name || name in rows) continue;
        const same = rows.filter((x) => x.getAttribute('name') === name);
        rows[name] = el.getAttribute('type') !== 'radio' ? el : { get value() { return same.find((x) => x.checked)?.value ?? ''; }, set value(v) { const on = same.find((x) => x.value === v); if (on) on.checked = true; } };
      }
      return rows;
    }, configurable: true
  });
  /* A canvas that remembers what was drawn on it. */
  own(Object.getPrototypeOf(document.createElement('canvas')), 'getContext', function (kind) {
    if (!/^2d$/.test(kind)) return null;
    return (this.ink ||= pen(this));
  });
  own(Object.getPrototypeOf(document.createElement('canvas')), 'toBlob', function (fn, type) { fn(new Blob(['a picture'], { type: type || 'image/png' })); });
  own(Object.getPrototypeOf(document.createElement('canvas')), 'toDataURL', () => 'data:image/png;base64,AAAA');
  /* A button in a form with method="dialog" closes its dialog. */
  document.addEventListener('click', (e) => {
    const b = e.target.closest?.('form[method="dialog"] button');
    if (b && !e.defaultPrevented && b.getAttribute('type') !== 'button') b.closest('dialog')?.close(b.getAttribute('value') ?? '');
  });
}

/* A canvas's pen: every call and its numbers, in `drawn`. */
function pen(canvas) {
  const drawn = [];
  let at = 1;
  return new Proxy({ canvas, drawn, setTransform: (...a) => { at = a[0]; drawn.push(['setTransform', ...a]); }, getTransform: () => ({ a: at }), measureText: (t) => ({ width: String(t).length * 8, actualBoundingBoxAscent: 8, actualBoundingBoxDescent: 2 }), getImageData: (x, y, w, h) => ({ width: w, height: h, data: new Uint8ClampedArray(w * h * 4) }), createImageData: (w, h) => ({ width: w, height: h, data: new Uint8ClampedArray(w * h * 4) }), createLinearGradient: () => ({ addColorStop() {} }), createRadialGradient: () => ({ addColorStop() {} }), createPattern: () => ({ setTransform() {} }), isPointInPath: () => false }, {
    get: (own, k) => (k in own ? own[k] : (...a) => void drawn.push([k, ...a]))
  });
}
