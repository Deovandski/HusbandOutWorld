/* The games of the Playground and the badge maker: each is played on its real page, with dice that always fall the same. */
import test from 'node:test';
import assert from 'node:assert/strict';
import { open } from './fake-page.mjs';

/* The same dice in every run (mulberry32). */
const dice = (n) => (w) => { w.Math.random = () => { n = (n + 0x6d2b79f5) | 0; let t = Math.imul(n ^ (n >>> 15), 1 | n); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const CALM = ['(prefers-reduced-motion: reduce)'];
const play = (seed, more = {}) => open('/playground/', { before: dice(seed), ...more });
const inside = (page, id) => ({ $: (q) => page.$(`#${id} ${q}`), $$: (q) => page.$$(`#${id} ${q}`), text: (q) => page.text(`#${id} ${q}`) });

/* ---- the Playground's page */
test('an address opens the same games for whoever gets it', async () => {
  const page = await play(1);
  const tabs = page.$$('details.fasttab'), open_ = () => tabs.filter((t) => t.open).map((t) => t.id);
  assert.deepEqual(open_(), []);
  page.find('#minari').open = true;
  page.find('#trivia').open = true;
  await page.pass(50);
  assert.equal(page.here.search, '?open=k', 'bits 2 and 4 are 20, k in base 36');
  const other = await play(1, {});
  assert.equal(other.here.search, '');
  const shared = await open('/playground/?open=K#vraki-writing', { before: dice(1) });
  assert.deepEqual(shared.$$('details.fasttab').filter((t) => t.open).map((t) => t.id), ['minari', 'trivia', 'vraki-writing']);
  assert.equal((await open('/playground/?open=%21')).$$('details.fasttab[open]').length, 0, 'a broken code opens nothing');
  await page.press('[data-fasttabs="open"]');
  await page.pass(50);
  assert.equal(open_().length, tabs.length);
  await page.press('[data-fasttabs="close"]');
  await page.pass(50);
  assert.equal(page.here.search, '');
  page.here.hash = '#minari';
  await page.send(page.window, 'hashchange');
  assert.deepEqual(open_(), ['minari']);
});

test('deleting the saves asks first, and leaves the settings', async () => {
  const local = { hoow: '{"mode":"public"}', 'hoow-trivia': '{"best":7}', 'hoow-minari': '{"nina":{"w":2,"l":1}}', 'hoow-territory-snipping': '{"best":21,"w":3}' };
  const page = await play(1, { local });
  assert.match(page.text('#trivia [data-fasttab-summary]'), /7/);
  assert.match(page.text('#minari [data-fasttab-summary]'), /2.*1/);
  assert.match(page.text('#territory-snipping [data-fasttab-summary]'), /21/);
  page.yes = false;
  await page.press('.playground-delete');
  assert.equal(page.saved('hoow-trivia').best, 7);
  page.yes = true;
  await page.press('.playground-delete');
  assert.deepEqual([page.saved('hoow-trivia'), page.saved('hoow-minari'), page.saved('hoow')], [null, null, { mode: 'public' }]);
  assert.equal(page.moved.length, 1);
  const after = await open('/playground/#saves-deleted');
  assert.ok(!after.find('.playground-deleted').hidden && after.here.hash === '');
});

test('a phone held upright is asked to turn', async () => {
  const UPRIGHT = '(pointer: coarse) and (orientation: portrait) and (max-width: 600px)';
  let locked = 0, can = true;
  const phone = (w, d) => {
    dice(1)(w);
    w.screen.orientation = { lock: async () => { if (!can) throw new Error('no'); locked++; }, unlock() { locked = 0; } };
    d.documentElement.requestFullscreen = () => {};
    Object.getPrototypeOf(d.querySelector('.play-sideways')).requestFullscreen = async function () { d.fullscreenElement = this; };
    d.exitFullscreen = async () => { d.fullscreenElement = null; };
  };
  const page = await open('/playground/', { media: [UPRIGHT], before: phone });
  const box = inside(page, 'minari'), gate = box.$('.play-sideways__gate'), game = box.$('.play-sideways__game'), full = box.$('.play-sideways__full');
  assert.ok(!gate.hidden && game.hidden && !full.hidden);
  await page.turn(UPRIGHT, false);
  assert.ok(gate.hidden && !game.hidden);
  await page.turn(UPRIGHT, true);
  full.focus();
  await page.press(full);
  assert.ok(locked === 1 && gate.hidden && !game.hidden);
  page.document.fullscreenElement = null;
  await page.send(page.document, 'fullscreenchange');
  assert.ok(locked === 0 && !gate.hidden);
  can = false;
  await page.press(full);
  assert.ok(full.hidden && !gate.hidden, 'a phone that cannot lock keeps asking');
  await page.press(box.$('.play-sideways__upright'));
  assert.ok(gate.hidden && !game.hidden);
});

/* ---- the quizzes */
function rightOf(page, id) {
  const box = inside(page, id), img = box.$('.quiz-card__pic img')?.getAttribute('src'), pic = box.$('.quiz-card__pic');
  const words = (el) => el.textContent.trim();
  if (pic && !pic.hidden) {
    const q = box.$$('.quiz-card__bank > li').find((li) => li.dataset.img === img);
    return words(box.$(`.quiz-card__answers > li[data-key="${q.dataset.answer}"]`));
  }
  const asked = words(box.$('.quiz-card__q'));
  return words(box.$$('.quiz-card__bank > li').find((li) => words(li.querySelector('p')) === asked).querySelector('[data-right]'));
}
async function round(page, id, right) {
  const box = inside(page, id), want = rightOf(page, id), all = box.$$('.quiz-card__choice');
  await page.press(all.find((b) => (b.textContent.trim() === want) === right));
  assert.ok(box.$('.quiz-card__feedback').classList.contains(right ? 'is-good' : 'is-bad'));
  assert.ok(box.text('.quiz-card__feedback').includes(want), 'a wrong answer is told the right one');
  await page.press(box.$('.quiz-card__next'));
}
for (const id of ['trivia', 'what-in-the-world']) {
  test(`${id}: ten questions, each once, and the best score stays`, async () => {
    const page = await play(7), box = inside(page, id), key = box.$('.quiz-card').dataset.save, asked = new Set();
    for (let i = 0; i < 10; i++) { asked.add(rightOf(page, id) + box.text('.quiz-card__q')); await round(page, id, i < 8); }
    assert.ok(asked.size === 10 || id === 'trivia');
    assert.ok(!box.$('.quiz-card__end').hidden && box.$('.quiz-card__board').hidden);
    assert.match(box.text('.quiz-card__end-text'), /8 .*10/);
    const says = (k) => box.$(`.quiz-card__strings [data-k="${k}"]`).textContent.trim();
    assert.equal(box.text('.quiz-card__end-verdict'), says('endHigh'));
    await page.press(box.$('.quiz-card__again'));
    for (let i = 0; i < 10; i++) await round(page, id, i < 4);
    assert.equal(box.text('.quiz-card__end-verdict'), says('endMid'));
    assert.deepEqual([page.saved(key).best, page.saved(key).played], [8, 2]);
    await page.press(box.$('.quiz-card__again'));
    for (let i = 0; i < 10; i++) await round(page, id, true);
    assert.equal(box.text('.quiz-card__end-verdict'), says('endTop'));
    assert.match(box.text('[data-fasttab-summary]'), /10/);
  });
}
test('the trivia asks what somebody has not seen yet', async () => {
  const first = await play(3), all = first.$$('#trivia .quiz-card__bank > li').map((li, i) => li.dataset.id || i);
  const left = all.slice(0, 10);
  const page = await play(3, { local: { 'hoow-trivia': JSON.stringify({ seen: all.slice(10) }) } });
  for (let i = 0; i < 10; i++) await round(page, 'trivia', true);
  assert.deepEqual(page.saved('hoow-trivia').seen, [], `the last ten were ${left}: all seen, so it starts over`);
});
test('the Bagarisa takes two wrong answers away, once a game', async () => {
  const page = await play(5), box = inside(page, 'what-in-the-world'), helper = box.$('.quiz-card__helper');
  const want = rightOf(page, 'what-in-the-world');
  await page.press(helper);
  const left = box.$$('.quiz-card__choice').filter((b) => !b.disabled);
  assert.ok(left.length === 2 && left.some((b) => b.textContent.trim() === want));
  assert.ok(helper.firstElementChild.hasAttribute('data-awake') && helper.disabled);
  await page.pass(4000);
  assert.ok(!helper.firstElementChild.hasAttribute('data-awake'));
  await page.press(helper);
  assert.equal(box.$$('.quiz-card__choice').filter((b) => !b.disabled).length, 2);
});

/* ---- Territory Snipping */
test('Territory Snipping plays from the first word to the last dart', async () => {
  for (const [seed, media] of [[11, []], [12, CALM]]) {
    const page = await play(seed, { media }), box = inside(page, 'territory-snipping'), root = box.$('.iso-darts');
    const next = box.$('.iso-darts__next'), hurl = box.$('.iso-darts__throw'), words = () => box.text('.iso-darts__live');
    for (let i = 0; i < 20 && hurl.hidden; i++) { await page.press(next); await page.pass(700); }
    await page.pass(300);
    await page.press(next);
    assert.ok(!hurl.hidden, 'nobody talks past a throw');
    await page.press(hurl);
    assert.equal(words(), box.$('.iso-darts__strings [data-k="low"]').textContent.trim(), 'the first dart always flies low, as in the book');
    for (let i = 0; i < 20 && hurl.hidden; i++) { await page.press(next); await page.pass(100); }
    assert.ok(!box.$('.iso-darts__hud').hidden);
    await page.pass(1000);
    const before = box.text('.iso-darts__clock');
    page.document.hidden = true;
    await page.send(page.document, 'visibilitychange');
    await page.pass(60000);
    assert.equal(box.text('.iso-darts__clock'), before, 'the clock waits while nobody looks');
    page.document.hidden = false;
    await page.send(page.document, 'visibilitychange');
    for (let i = 0; i < 10; i++) { const ev = await page.key(root, i % 2 ? ' ' : 'Enter'); assert.ok(ev.defaultPrevented); await page.pass(150); }
    assert.ok(hurl.disabled, 'ten darts and no more');
    await page.pass(30000);
    assert.ok(hurl.hidden && !next.hidden);
    await page.press(next);
    const save = page.saved('hoow-territory-snipping'), [you, rival] = box.text('.iso-darts__tally').match(/\d+/g).map(Number);
    assert.equal(save.best, you);
    assert.deepEqual([save.w ?? 0, save.l ?? 0, save.d ?? 0], [+(you > rival), +(you < rival), +(you === rival)]);
    const again = box.$('.iso-darts__restart');
    await page.press(again);
    assert.ok(again.hidden && box.$('.iso-darts__hud').hidden && box.$$('.iso-darts__darts > g').length === 0);
  }
});

/* ---- Minari */
async function match(page, opponent, { passes = false } = {}) {
  const box = inside(page, 'minari');
  await page.press(box.$(`[data-focus="opp-${opponent}"]`));
  await page.press(box.$('[data-focus="start"]'));
  assert.ok(box.$('.minari__setup'), 'no game without a hidden stone');
  await page.pick(box.$('[data-focus="paint"]'), true);
  await page.press(box.$$('.minari__pool button')[2]);
  await page.press(box.$('[data-focus="start"]'));
  for (let i = 0; i < 200; i++) {
    const next = box.$('[data-focus="next"]');
    if (next) { if (next.textContent === box.$('.minari__strings [data-k="again"]').textContent) return box; await page.press(next); continue; }
    const hand = box.$$('.minari__hand button').filter((b) => !b.disabled);
    if (!hand.length) { await page.pass(800); continue; }
    if (passes && i % 7 === 6) { await page.press(box.$('[data-focus="pass"]')); continue; }
    const base = box.$$('.minari__bases button').slice(1)[0];
    if (base && i % 3 === 0) await page.press(base);
    await page.press(box.$$('.minari__hand button')[i % hand.length]);
    const free = box.$$('.minari__sq--you').filter((b) => !b.disabled);
    await page.press(free[i % free.length] ?? box.$('[data-focus="pass"]'));
  }
  throw new Error('The match never ended.');
}
test('Minari: a whole match against each of the three', async () => {
  for (const [opponent, seed] of [['nina', 1], ['aurora', 2], ['neferteri', 3], ['neferteri', 9], ['aurora', 14]]) {
    const page = await play(seed, { media: CALM }), box = await match(page, opponent, { passes: seed > 2 });
    const { w = 0, l = 0, d = 0 } = page.saved('hoow-minari')[opponent];
    assert.equal(w + l + d, 1);
    assert.ok(box.$$('.minari__summary li').length > 2);
    assert.ok(box.$$('.minari__row--you .minari__piece').length <= 15);
    await page.press(box.$('[data-focus="next"]'));
    assert.ok(box.$('.minari__setup'));
  }
});
/* A game of the test's own, one lane wide, so that the sums are known. Without its words, each key says itself. */
const TINY = { rules: { statuesPerPlayer: 2, floraPerPlayer: 1, lanes: 1, statuesPerSquare: 3, roundsToWin: 1, homeBonus: 2, heightBonus: 1, shieldBonus: 1 },
  terrains: [{ id: 'sand', color: '#fff' }], regions: [{ mix: { sand: 1 }, height: [2, 2], lore: '/' }], opponents: [{ id: 'nina', level: 'easy' }] };
async function tiny(statues, effect, rules = {}) {
  const game = JSON.stringify({ ...TINY, rules: { ...TINY.rules, ...rules }, statues, flora: [{ effect }] });
  const words = ['square', 'statueOn'].map((k) => `<span data-k="${k}">${k}</span>`).join('');
  const page = await open('/playground/', { media: CALM, before: dice(4), scripts: ['minari.js'],
    html: `<html><body><div class="minari" data-game='${game}'><div class="minari__strings" hidden>${words}</div><div class="minari__app"></div><p class="minari__live"></p></div></body></html>` });
  await page.press('.minari__pool button');
  await page.press('[data-focus="start"]');
  await page.press('[data-focus="base-0"]');
  await page.press('.minari__hand button');
  await page.press('[data-focus="sq-0"]');
  return page;
}
test('Minari: what a statue is worth where it stands', async () => {
  const plain = { power: 5, homes: [], traits: [], kind: 'race' }, two = (s) => [s, s], mine = '.minari__sq--you .minari__pw';
  const worth = async (statue, effect, rules) => (await tiny(two({ ...plain, ...statue }), effect, rules)).text(mine);
  assert.equal(await worth({}, { plus: 0 }), '5');
  assert.equal(await worth({ homes: ['sand'] }, { plus: 0 }), '7', 'at home');
  assert.equal(await worth({}, { plus: -2 }), '3');
  assert.equal(await worth({}, { plus: -9 }), '0', 'never under nothing');
  assert.equal(await worth({ traits: ['armor'] }, { plus: -2 }), '5', 'armor keeps its own strength');
  assert.equal(await worth({}, { plusOn: ['sand', 3] }), '8');
  assert.equal(await worth({}, { plusOn: ['sea', 3] }), '5');
  assert.equal(await worth({}, { plusHeight: [2, 4] }), '9');
  assert.equal(await worth({}, { plusHeight: [3, 4] }), '5');
  assert.equal(await worth({}, { plusKind: ['race', 1] }), '6');
  assert.equal(await worth({}, { random: [2, 2] }), '7');
  assert.equal(await worth({ traits: ['cloak'] }, { plus: 1 }), '6', 'a cloak hides it from the other side only');
});
test('Minari: a cloak hides from the reader, and the stone decides', async () => {
  const page = await tiny([{ power: 5, homes: [], traits: ['cloak'], kind: 'race' }, { power: 5, homes: [], traits: ['cloak'], kind: 'race' }], { foeTop: 1, foeLane: 1 }, { statuesPerPlayer: 1 });
  await page.pass(300);
  const theirs = '.minari__row--ai .minari__pw';
  if (!page.$('.minari__summary')) { assert.equal(page.text(theirs), 'hidden'); await page.pass(1000); }
  assert.ok(page.$('.minari__summary'));
  assert.match(page.text('.minari__summary'), /match(Win|Lose|Draw)/);
  assert.match(page.text(theirs), /^\d+$/, 'counted, it shows');
});
test('Minari: the arrow keys walk a row, the other way in Arabic', async () => {
  for (const [address, right] of [['/playground/', 1], ['/ar/playground/', -1]]) {
    const page = await open(address, { before: dice(1), local: address === '/playground/' ? {} : { hoow: '{"lang":"ar"}' } }), row = page.$$('.minari__opps button');
    row[1].focus();
    await page.key(page.find('.minari__opps'), 'ArrowRight');
    assert.ok(page.document.activeElement === row[1 + right]);
    await page.key(page.find('.minari__opps'), 'ArrowDown');
    await page.key(page.find('.minari__opps'), 'ArrowUp');
    assert.ok(page.document.activeElement === row[1 + right]);
    await page.key(page.find('.minari__opps'), 'x');
  }
});

/* ---- Vraki Writing Practice */
const WRITE = '#vraki-writing';
function hand(page) {
  const data = JSON.parse(page.find(`${WRITE} .stroke-practice__data`).textContent), G = data.grid, canvas = page.find(`${WRITE} canvas`);
  const at = (text) => Math.min(400 / ([...text].reduce((n, c) => n + (data.glyphs[c] ?? data.glyphs[c.toUpperCase()]).w, 0) + 280), 0.34);
  const api = { data, text: '', start: 0,
    spot: ([gx, gy], off = 0) => [off + G.x0 + G.dx * gx, G.y0 - G.dy * gy],
    async choose(text) { api.text = text; await page.pick(`${WRITE} .stroke-practice__pick`, text); },
    /* One stroke through the given spots, without lifting the pen. */
    async stroke(spots) {
      const s = at(api.text), px = ([x, y]) => [(x + 140) * s, (820 - y) * s];
      await page.point(canvas, 'pointerdown', ...px(spots[0]));
      for (let i = 1; i < spots.length; i++) for (let k = 1; k <= 20; k++) {
        const [a, b] = [spots[i - 1], spots[i]];
        await page.point(canvas, 'pointermove', ...px([a[0] + (b[0] - a[0]) * k / 20, a[1] + (b[1] - a[1]) * k / 20]));
      }
      await page.point(canvas, 'pointerup', 0, 0);
    },
    circle: ([x, y]) => api.stroke(Array.from({ length: 13 }, (_, i) => [x + 76 * Math.cos(i * Math.PI / 6), y + 76 * Math.sin(i * Math.PI / 6)])),
    async check() { await page.press(`${WRITE} .stroke-practice__check`); return Number(page.text(`${WRITE} .stroke-practice__score`).match(/\d+/)[0]); },
    clear: () => page.press(`${WRITE} .stroke-practice__clear`),
    tip: () => { const t = page.text(`${WRITE} .stroke-practice__tip`); return page.$$(`${WRITE} .stroke-practice__strings [data-k^="tip"]`).find((s) => s.textContent.trim() === t)?.dataset.k; }
  };
  return api;
}
test('a letter drawn right is perfect, and each mistake is named', async () => {
  const page = await play(1), me = hand(page), A = me.data.glyphs.A, line = A.lines[0].map((p) => me.spot(p)), ring = me.spot(A.circles[0]);
  await me.choose('A');
  const tries = {
    tipPerfect: async () => { await me.stroke(line); await me.circle(ring); },
    tipEmpty: async () => {},
    tipBackwards: async () => { await me.stroke([...line].reverse()); await me.circle(ring); },
    tipCirclesAfter: async () => { await me.circle(ring); await me.stroke(line); },
    tipCircles: async () => { await me.stroke(line); },
    tipOneLine: async () => { for (let i = 1; i < line.length; i++) await me.stroke([line[i - 1], line[i]]); await me.circle(ring); },
    tipShape: async () => { await me.stroke([line[0], [line[0][0] + 700, line[0][1] + 10]]); }
  };
  const got = {};
  for (const [tip, draw] of Object.entries(tries)) { await me.clear(); await draw(); got[tip] = await me.check(); assert.equal(me.tip(), tip); }
  assert.ok(got.tipPerfect >= 95 && got.tipEmpty === 0 && got.tipBackwards <= 45 && got.tipCirclesAfter <= 70 && got.tipOneLine <= 80 && got.tipShape < 60, JSON.stringify(got));
  assert.equal(page.saved('hoow-vraki-writing').best.A, got.tipPerfect, 'the best one stays');
  assert.match(page.text(`${WRITE} [data-fasttab-summary]`), /1/);
});
test('small letters have no circles, digits only have those, and a full stop is a tap', async () => {
  const page = await play(1), me = hand(page), A = me.data.glyphs.A, line = A.lines[0].map((p) => me.spot(p));
  await me.choose('a');
  await me.stroke(line);
  assert.ok(await me.check() >= 95);
  await me.circle(me.spot(A.circles[0]));
  await me.check();
  assert.equal(me.tip(), 'tipNoCircles');
  await me.choose('1');
  await me.circle(me.spot(me.data.glyphs['1'].circles[0]));
  assert.equal(await me.check(), 100);
  await me.circle([700, -100]);
  assert.ok(await me.check() < 100);
  await me.clear();
  await me.circle([700, -100]);
  await me.check();
  assert.equal(me.tip(), 'tipDigit');
  const dot = me.data.glyphs['.'];
  await me.choose('.');
  for (const l of dot.lines) await me.stroke(l.map((p) => me.spot(p)));
  for (const d of dot.dots) await me.stroke([me.spot(d)]);
  assert.ok(await me.check() >= 95);
});
test('a word runs on in one line, and Show me draws it', async () => {
  for (const media of [[], CALM]) {
    const page = await play(1, { media, local: { 'hoow-vraki-writing': '{"mode":"memory"}' } }), me = hand(page);
    const memory = page.find(`${WRITE} .stroke-practice__mode input[value="memory"]`), pen = page.find(`${WRITE} canvas`).getContext('2d');
    assert.ok(memory.checked);
    const word = page.$$(`${WRITE} option`).map((o) => o.value).find((v) => v.length > 2 && /[a-z]/.test(v));
    await me.choose(word);
    pen.drawn.length = 0;
    await page.press(`${WRITE} .stroke-practice__show`);
    await page.pass(20000);
    assert.ok(pen.drawn.filter((d) => d[0] === 'lineTo').length > 50);
    assert.ok(!pen.drawn.some((d) => d[0] === 'fillText'), 'from memory, no letter to trace');
    await page.pick(`${WRITE} .stroke-practice__mode input[value="trace"]`, true);
    assert.ok(pen.drawn.some((d) => d[0] === 'fillText' && d[1] === word));
    assert.equal(page.saved('hoow-vraki-writing').mode, 'trace');
    const was = page.find(`${WRITE} .stroke-practice__pick`).selectedIndex;
    await page.press(`${WRITE} .stroke-practice__next`);
    assert.notEqual(page.find(`${WRITE} .stroke-practice__pick`).selectedIndex, was);
    await me.stroke([[0, 0], [300, 300]]);
    await page.press(`${WRITE} .stroke-practice__undo`);
    assert.equal(await me.check(), 0);
    /* Both halves of a letter, the second one first. */
    await me.choose('A');
    const line = me.data.glyphs.A.lines[0].map((p) => me.spot(p));
    await me.stroke(line.slice(2));
    await me.stroke(line.slice(0, 3));
    await me.circle(me.spot(me.data.glyphs.A.circles[0]));
    assert.ok(await me.check() < 80 && page.find(`${WRITE} .stroke-practice__tip`).textContent);
    await page.send(page.window, 'resize');
  }
});

/* ---- the badge maker */
const field = (k) => `.badge-maker__form [name="${k}"]`;
const maker = async (address = '/badge-maker/', more = {}) => { const page = await open(address, more); await page.pass(50); return page; };
const fill = async (page, values) => { for (const [k, v] of Object.entries(values)) await page.type(field(k), v); await page.pass(500); };
const inkOf = (page) => page.find('.badge-maker canvas').getContext('2d').drawn;

test('the badge says its words, and its address opens the same one', async () => {
  const page = await maker();
  await fill(page, { name: 'zoë', place: 'sanbi', guild: 'sanbi royal', energy: '4.5' });
  assert.equal(page.text('.badge-maker [data-said] strong'), 'Zoe Sanbi Royal', "the place isn't said twice");
  assert.ok(page.find('.badge-maker [data-letters]').hidden);
  await page.pick('.badge-maker__form input[type="radio"][value="official"]', true);
  await page.pass(500);
  assert.match(page.find('.badge-maker canvas').getAttribute('aria-label'), /Zoe Sanbi.*4\.5/);
  assert.ok(page.fetched.includes('/data/badge-maker/front-black.webp') && !page.fetched.includes('/data/badge-maker/back-black.webp'), 'only what shows is loaded');
  assert.ok(inkOf(page).filter((d) => d[0] === 'stroke').length > 10);
  const again = await maker('/badge-maker/' + page.here.hash);
  assert.deepEqual(['name', 'place', 'guild', 'energy'].map((k) => again.find(field(k)).value), ['zoë', 'sanbi', 'sanbi royal', '4.5']);
  assert.equal(again.$$('.badge-maker__form input[type="radio"]').find((r) => r.checked).value, 'official');
  again.here.hash = '#n=' + 'x'.repeat(99) + '&e=99&r=king';
  await again.send(again.window, 'hashchange');
  assert.deepEqual([again.find(field('name')).value.length, again.find(field('energy')).value], [24, '10'], 'a link cannot ask for too much');
  await fill(page, { name: '日本' });
  assert.ok(!page.find('.badge-maker [data-letters]').hidden, 'letters the typeface lacks are said to be missing');
});

test('a badge from the books, turned over, with more and less energy', async () => {
  const page = await maker(), preset = page.find('[data-preset="eiri"]');
  await page.press(preset);
  await page.pass(50);
  assert.match(page.text('.badge-maker [data-said] strong'), /^Eiri Sanbi/);
  await page.press('.badge-maker [data-side] button[value="back"]');
  await page.pass(50);
  assert.ok(page.fetched.includes('/data/badge-maker/back-green.webp'));
  assert.equal(page.find('.badge-maker__save [name="part"]').value, 'back');
  await page.press('.badge-maker [data-side]');
  await page.press('.badge-maker [data-side] button[value="front"]');
  const wide = async (e) => { await fill(page, { energy: String(e) }); return page.$('.badge-maker canvas') && page.text('.badge-maker__form output'); };
  for (const e of [0, 1, 5, 7.5, 10]) assert.equal(await wide(e), String(e));
});

test('it saves in every format, both sides in the PDF', async () => {
  const page = await maker(), save = '.badge-maker__save';
  await page.press('[data-preset="eiri"]');
  const get = async (format, part = 'front') => {
    await page.pick(`${save} [name="part"]`, part);
    if (format) await page.pick(`${save} [name="format"]`, format);
    await page.send(save, 'submit');
    await page.pass(100);
    return page.downloads.at(-1);
  };
  const hidden = (k) => page.find(`${save} [data-row="${k}"]`).hidden;
  assert.deepEqual([(await get('png')).name, page.downloads.at(-1).type], ['vraki-badge-eiri-sanbi-front.png', 'image/png']);
  assert.equal((await get('jpg', 'both')).name, 'vraki-badge-eiri-sanbi.jpg');
  assert.ok(hidden('clear'), 'a JPG has no see-through background');
  const svg = await (await get('svg', 'both')).text();
  assert.ok(svg.startsWith('<svg') && svg.includes('Mitsukiven and Feiourm') && svg.includes('<mask id="heat"') && svg.match(/<path /g).length > 10);
  assert.doesNotMatch(svg, /undefined|NaN/);
  const pdf = Buffer.from(await (await get('pdf')).arrayBuffer()).toString('latin1');
  assert.ok(!hidden('pdf') && hidden('part') && hidden('size'));
  assert.ok(pdf.startsWith('%PDF-1.4'));
  const table = Number(pdf.match(/startxref\n(\d+)/)[1]);
  assert.ok(pdf.slice(table).startsWith('xref'), 'the table is where the file says');
  [...pdf.slice(table).matchAll(/^(\d{10}) 00000 n/gm)].forEach((m, i) => assert.ok(pdf.slice(Number(m[1])).startsWith(`${i + 1} 0 obj`), `object ${i + 1}`));
  await page.pass(61000);
});

test('copying and sharing, where the browser can', async () => {
  const shared = [], copied = [];
  const able = (w) => { w.ClipboardItem = class { constructor(x) { this.x = x; } }; w.navigator.clipboard.write = async (i) => copied.push(await i[0].x['image/png']); w.navigator.canShare = () => true; w.navigator.share = async (x) => shared.push(x); };
  const page = await maker('/badge-maker/#n=Peeta&p=Forway', { before: able });
  const say = (k) => page.text(`.badge-maker [data-k="${k}"]`), status = () => page.text('.badge-maker__status');
  const press = async (k) => { await page.press(`.badge-maker [data-do="${k}"]`); await page.pass(50); };
  await press('copy');
  assert.ok(copied[0].type === 'image/png' && status() === say('copied'));
  await press('link');
  assert.match(page.copied[0], /#n=Peeta&p=Forway&/);
  await press('share');
  assert.equal(shared[0].files[0].name, 'vraki-badge-peeta-forway-front.png');
  page.window.navigator.share = async () => { throw Object.assign(new Error(), { name: 'AbortError' }); };
  await press('share');
  assert.equal(status(), '', 'closing the share sheet is no mistake');
  page.window.navigator.clipboard = null;
  await press('link');
  assert.equal(status(), say('failed'));
  page.window.ClipboardItem = null;
  await press('copy');
  assert.equal(status(), say('failed'));
  const plain = await maker();
  assert.ok(plain.find('.badge-maker [data-do="copy"]').hidden && plain.find('.badge-maker [data-do="share"]').hidden);
});

test('a picture that does not load is said, and then tried again', async () => {
  const serve = { '/data/badge-maker/front-green.webp': null }, page = await maker('/badge-maker/', { serve });
  assert.equal(page.text('.badge-maker__status'), page.text('.badge-maker [data-k="broken"]'));
  delete serve['/data/badge-maker/front-green.webp'];
  await fill(page, { name: 'Peeta' });
  assert.equal(page.text('.badge-maker__status'), '');
});

test("on the Playground it leaves the page's address alone", async () => {
  const page = await maker('/playground/');
  await fill(page, { name: 'Peeta' });
  assert.equal(page.here.hash, '');
  await page.press('.badge-maker [data-do="link"]');
  assert.match(page.copied[0], /\/badge-maker\/#n=Peeta/);
});
