/* The Bahyum-meter, its past weeks, the Time Keeper and the two calendars. The numbers they are held to come from the
   build's own data (/data/castle-mood.json, /data/time-keeper.json), which Python works out. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { open, ROOT } from './fake-page.mjs';

const data = (name) => JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/.site/out/data', name), 'utf8'));
const meter = data('castle-mood.json'), watch = data('time-keeper.json');
const REDUCED = '(prefers-reduced-motion: reduce)';

/* ---- the Bahyum-meter */
test('the meter says the mood that Python works out, on every example day', async () => {
  const page = await open('/lore/');
  assert.ok(meter.examples.length > 5);
  for (const e of meter.examples) {
    const m = page.window.CastleMood.mood(new Date(e.utc + 'T23:59:00Z'));
    assert.ok(Math.abs(m.mood - e.mood) < 1e-6, e.utc);
    assert.deepEqual([m.band, m.name, m.vraki.year, m.vraki.month, m.vraki.name, m.vraki.day, m.vraki.doy],
      [e.band, e.name, e.vraki.year, e.vraki.month, e.vraki.name, e.vraki.day, e.vraki.doy], e.utc);
  }
});

test('the meter is the same everywhere, and turns at midnight UTC', async () => {
  const page = await open('/lore/', { now: '2019-12-31T23:58:30Z' });
  const root = page.find('[data-castle-mood-root]');
  await page.press('.castle-mood__btn');
  assert.equal(page.text('[data-cm-name]'), 'Bad Mood');
  assert.match(page.text('[data-cm-date]'), /1093 A\.G\..*Adrian 85/);
  assert.equal(page.text('[data-cm-earth]'), 'December 31, 2019');
  assert.equal(root.getAttribute('data-band'), '4');
  await page.pass(120000);
  assert.match(page.text('[data-cm-date]'), /1094 A\.G\. Asa 1$/);
  assert.equal(page.find('[data-cm-earth]').getAttribute('datetime'), '2020-01-01');
});

test('the board opens, closes and links to what its status means', async () => {
  const page = await open('/lore/', { media: [REDUCED], now: '2019-01-01T00:00Z' });
  const btn = page.find('.castle-mood__btn'), panel = page.find('.castle-mood__panel');
  assert.match(btn.getAttribute('aria-label'), /: Furious$/);
  const shut = () => { assert.ok(panel.hidden && btn.getAttribute('aria-expanded') === 'false'); };
  await page.press(btn);
  assert.ok(!panel.hidden && page.document.activeElement.className.includes('castle-mood__close'));
  assert.ok(page.find('[data-cm-name]').getAttribute('href').endsWith('/lore/bahyum-meter/#status-5'));
  await page.key('body', 'Escape');
  shut();
  assert.ok(page.document.activeElement === btn);
  for (const way of ['.castle-mood__close', '.castle-mood__btn', 'main']) { await page.press(btn); await page.press(way); shut(); }
  page.window.CastleMood.open();
  assert.ok(!panel.hidden);
  page.window.CastleMood.close();
  shut();
});

test("a page with a map gives the meter the map's day", async () => {
  const page = await open('/lore/');
  page.window.CastleMood.follow({ year: 1039, doy: 1 });
  assert.match(page.text('[data-cm-date]'), /1039 A\.G\. Asa 1$/);
  assert.equal(page.find('[data-castle-mood-root]').getAttribute('data-band'), '1');
  assert.ok(page.find('[data-cm-earth]').parentNode.hidden, "the map's day isn't today");
  page.window.CastleMood.follow({ year: 1039, doy: 400 });
  assert.match(page.text('[data-cm-date]'), /1101 A\.G\./, 'a day that is not in the year means today');
});

const EXAMPLE = (name) => fs.readFileSync(path.join(ROOT, 'tests/.site/out/data', name), 'utf8');

test('another website shows the meter and the watch from one tag', async () => {
  for (const [name, api, close] of [['castle-mood', 'CastleMood', 'castle-mood'], ['time-keeper', 'TimeKeeper', 'time-keeper']]) {
    const html = `<html lang="en"><body><div data-${name}-src="/data/${name}.html" data-place="inline" data-panel="above"></div></body></html>`;
    const page = await open('/', { html, scripts: [`${name}.js`] });
    assert.ok(page.$(`.${close}--ready.${close}--inline`), name);
    assert.ok(page.fetched.includes(`/data/${name}.html`));
    assert.ok(page.window[api].mountAll() === undefined && page.$$(`[data-${name}-root]`).length === 1, 'one per page');
    page.window[api].open();
    assert.equal(page.find(`.${name}__panel`).style.position, 'fixed', 'right above the sign');
    await page.send(page.window, 'resize');
    const gone = await open('/', { html, scripts: [`${name}.js`], serve: { [`/data/${name}.html`]: null } });
    await gone.pass(10);
    assert.match(gone.errors.join(), /answered 404/);
    const empty = await open('/', { html, scripts: [`${name}.js`], serve: { [`/data/${name}.html`]: '<html><body>no</body></html>' } });
    await empty.pass(10);
    assert.match(empty.errors.join(), /: no /);
    assert.ok(EXAMPLE(`${name}-example.html`).includes(`data-${name}-src`));
  }
});

/* ---- the past three weeks */
test('the graph of the past weeks asks the meter for each day', async () => {
  const page = await open('/lore/bahyum-meter/', { now: '2026-12-31T22:00Z' });
  await page.pass(50);
  const rows = page.$$('.mood-history tbody tr');
  const count = Number(page.find('[data-mood-history]').getAttribute('data-mood-history')) || 21;
  assert.equal(rows.length, count);
  rows.forEach((tr, i) => {
    const m = page.window.CastleMood.mood(new Date(Date.UTC(2026, 11, 31 - i)));
    assert.deepEqual([tr.children[0].textContent, tr.children[2].textContent.trim()], [m.said, m.name]);
  });
  assert.equal(page.$$('.mood-history__dot:not(.is-hover)').length, count);
  assert.ok(page.$('.mood-history.is-seen, [data-mood-history].is-seen'));
  assert.equal(page.text('[data-mh-vraki]'), rows[0].children[0].textContent, 'it starts on today');
  const plot = page.find('.mood-history__plot');
  await page.key(plot, 'Home');
  assert.equal(page.text('[data-mh-vraki]'), rows.at(-1).children[0].textContent);
  await page.key(plot, 'ArrowRight');
  assert.equal(page.text('[data-mh-vraki]'), rows.at(-2).children[0].textContent);
  await page.key(plot, 'x');
  await page.point(plot, 'pointermove', 399, 20);
  assert.equal(page.text('[data-mh-vraki]'), rows[0].children[0].textContent);
  await page.point(plot, 'pointermove', 0, 20);
  assert.equal(page.text('[data-mh-vraki]'), rows.at(-1).children[0].textContent);
  await page.send(plot, 'pointerleave');
  assert.equal(page.text('[data-mh-vraki]'), rows[0].children[0].textContent);
  assert.equal(page.$$('[data-cm-row].is-today').length, 1);
  await page.pass(3 * 3600000);
  assert.match(page.find('[data-mh-earth]').getAttribute('datetime') || page.find('[data-mh-earth]').dateTime, /^2027-01-01/, 'a new day comes in by itself');
});

/* ---- the Time Keeper */
test('each half timehunk begins on its minute', async () => {
  for (const h of watch.hunks) {
    const at = (m) => `2027-01-02T${String(Math.floor(m / 60) % 24).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}:00Z`;
    const first = await open('/404/', { now: at(h.from), html: PAGE, scripts: ['time-keeper.js'] });
    assert.equal(first.window.TimeKeeper.now(), h.n, h.name);
    first.window.TimeKeeper.follow(h.from + 89);
    assert.equal(first.window.TimeKeeper.now(), h.n, h.name);
    first.window.TimeKeeper.follow(h.from + 90);
    assert.equal(first.window.TimeKeeper.now(), (h.n + 1) % 16, h.name);
  }
});
const PAGE = `<html lang="en"><body><main>Hello <a href="#" data-time-keeper="Monnalow">Monnalow</a></main>${EXAMPLE('time-keeper.html').replace(/^[\s\S]*?<body[^>]*>|<\/body>[\s\S]*$/g, '')}</body></html>`;

test('the watch opens on the clock, and a word on the page opens its own time', async () => {
  const page = await open('/', { html: PAGE, scripts: ['time-keeper.js'], now: '2027-01-02T07:29:50Z' });
  const btn = page.find('.time-keeper__btn'), panel = page.find('.time-keeper__panel');
  await page.press(btn);
  assert.equal(page.text('[data-tk-name]'), 'Sunnalow');
  assert.equal(page.text('[data-tk-part]'), 'Daytime');
  await page.pass(20000);
  assert.equal(page.text('[data-tk-name]'), 'Sunnahigh', 'it goes on with the clock');
  await page.press('[data-time-keeper]');
  assert.equal(page.text('[data-tk-name]'), 'Monnalow');
  assert.ok(page.find('[data-tk-lead="now"]').hidden && !page.find('[data-tk-lead="picked"]').hidden);
  assert.match(page.find('.time-keeper__lit').getAttribute('d'), /^M.*A.*L.*Z$/);
  await page.press('[data-tk-now]');
  assert.equal(page.text('[data-tk-name]'), 'Sunnahigh');
  await page.press(page.$$('[data-tk-pick]')[15]);
  assert.equal(page.text('[data-tk-name]'), watch.hunks[15].name);
  await page.key('body', 'Escape');
  assert.ok(panel.hidden);
  for (const way of ['.time-keeper__close', '.time-keeper__btn', 'main']) { await page.press(btn); assert.ok(!panel.hidden); await page.press(way); assert.ok(panel.hidden, way); }
  page.window.TimeKeeper.open('no such time');
  assert.equal(page.text('[data-tk-name]'), 'Sunnahigh');
  page.window.TimeKeeper.follow(1080);
  assert.equal(page.text('[data-tk-name]'), 'Monnalow', "a map's clock");
  page.window.TimeKeeper.close();
  assert.ok(panel.hidden);
});

test('the small watch can light up, and says when the time changes', async () => {
  const said = [];
  const html = PAGE.replace('data-time-keeper-root', 'data-time-keeper-root data-glow data-panel="above"');
  const page = await open('/', { html, scripts: ['time-keeper.js'], now: '2027-01-02T07:29:50Z', before: (w, d) => d.addEventListener('time-keeper:change', (e) => said.push(e.detail.name)) });
  await page.pass(20000);
  assert.deepEqual(said, ['Sunnalow', 'Sunnahigh']);
  assert.match(page.find('.time-keeper__btn').getAttribute('aria-label'), /: Sunnahigh$/);
  await page.press('.time-keeper__btn');
  assert.equal(page.find('.time-keeper__panel').style.position, 'fixed');
});

test('a time asked for before the watch is there waits for it', async () => {
  const html = '<html lang="en"><body><div data-time-keeper-src="/data/time-keeper.html"></div></body></html>';
  const page = await open('/', { html, scripts: [] });
  page.window.fetch = ((was) => async (to) => { await new Promise((r) => page.window.setTimeout(r, 500)); return was(to); })(page.window.fetch);
  page.run('/js/time-keeper.js');
  page.window.TimeKeeper.follow(1080);
  page.window.TimeKeeper.open('Sunnilow');
  assert.equal(page.window.TimeKeeper.now(), null);
  await page.pass(600);
  assert.equal(page.text('[data-tk-name]'), 'Sunnilow');
  assert.equal(page.window.TimeKeeper.now(), 8);
});

/* ---- Vraki and Gregorian side by side */
const cx = (page) => page.find('[data-calendar-match]').calendarMatch;
test('the two calendars agree with the meter on every day of four years', async () => {
  const page = await open('/lore/calendar/', { now: '2027-01-02T10:00Z' });
  await page.pass(50);
  const earth = page.find('[data-cx-earth]');
  assert.equal(page.$$('.calendar-match__day').length, 365);
  for (let t = Date.UTC(2023, 11, 25); t < Date.UTC(2028, 0, 5); t += 86400000 * 3) {
    const date = new Date(t), v = page.window.CastleMood.vraki(date);
    earth.value = date.toISOString().slice(0, 10);
    earth.dispatchEvent(new page.window.Event('input'));
    assert.deepEqual([page.find('[data-cx-year]').value, page.find('[data-cx-month]').value, page.find('[data-cx-day]').value].map(Number), [v.year, v.month - 1, v.day], earth.value);
    assert.ok(page.text('[data-cx-say="vraki"]').startsWith(v.weekday + ', '));
  }
});

test('February 29 is the day before it, and both are said', async () => {
  const page = await open('/lore/calendar/');
  await page.type('[data-cx-earth]', '2024-02-29');
  assert.equal(page.find('.calendar-match__day[aria-pressed]').getAttribute('data-doy'), '59');
  assert.match(page.text('[data-cx-say="earth"]'), /February 29, 2024/);
  assert.ok(!page.find('[data-cx-leap]').hidden);
  await page.type('[data-cx-earth]', '2024-03-01');
  assert.equal(page.find('.calendar-match__day[aria-pressed]').getAttribute('data-doy'), '60');
  assert.ok(page.find('[data-cx-leap]').hidden);
});

test('from Vraki to Earth, also before year 0 and past the end of a month', async () => {
  const page = await open('/lore/calendar/', { now: '2027-01-02T10:00Z' });
  const say = '[data-cx-say="earth"]';
  await page.type('[data-cx-year]', '1039');
  assert.match(page.text(say), /January 2, 1965/);
  await page.pick('[data-cx-month]', '1');
  assert.match(page.text(say), /March 28, 1965/);
  await page.pick('[data-cx-day]', '300');
  assert.equal(page.find('[data-cx-day]').value, '110');
  assert.equal(page.find('[data-cx-day]').max, '110');
  await page.type('[data-cx-year]', '');
  assert.match(page.text(say), /1965/, 'still typing');
  await page.pick('[data-cx-year]', '10');
  await page.pick('[data-cx-era]', '1');
  assert.match(page.text('[data-cx-say="vraki"]'), /10 B\.G\./);
  await page.press('.calendar-match__day[data-doy="365"]');
  assert.match(page.text('[data-cx-say="vraki"]'), /Adrian 85/);
  await page.press('[data-cx-today]');
  assert.match(page.text(say), /January 2, 2027/);
  cx(page).pick(1093, 1);
  assert.match(page.text(say), /January 1, 2019/);
  cx(page).today();
  assert.match(page.text(say), /2027/);
});

/* ---- the Vraki Calendar */
const shownItems = (page) => page.$$('.year-calendar__items > .year-calendar__item').filter((li) => !li.hidden);
test('the Vraki Calendar shows a year, then a day of it', async () => {
  const page = await open('/lore/calendar/', { local: { hoow: '{"mode":"bts"}' } });
  const root = page.find('[data-year-calendar]'), days = page.$$('.year-calendar__day');
  assert.equal(days.length, 365);
  root.yearCalendar.show(1039);
  const all = shownItems(page), busy = days.filter((b) => b.classList.contains('has-items'));
  assert.ok(all.length > 20 && busy.length > 10);
  assert.ok(all.every((li) => li.hasAttribute('data-repeat') || li.getAttribute('data-y') === '1039'));
  await page.press(busy[0]);
  const on = shownItems(page), [m, d] = [busy[0].getAttribute('data-m'), busy[0].getAttribute('data-d')];
  assert.ok(on.length && on.every((li) => li.getAttribute('data-m') === m && li.getAttribute('data-d') === d));
  assert.match(busy[0].getAttribute('aria-label'), new RegExp(`: ${on.length} `));
  assert.match(page.text('[data-yc-title-day]'), /1039 A\.G\.$/);
  assert.ok(page.text('[data-yc-earth-date]'));
  await page.press(days.find((b) => !b.classList.contains('has-items')));
  assert.ok(!page.find('[data-yc-none="day"]').hidden);
  await page.press('[data-yc-whole]');
  assert.equal(shownItems(page).length, all.length);
});

test('the years go by, and someone is in it only after being born', async () => {
  const page = await open('/lore/calendar/', { local: { hoow: '{"mode":"bts"}' } });
  const root = page.find('[data-year-calendar]');
  root.yearCalendar.show(1039);
  await page.press('[data-yc-step="1"]');
  assert.match(page.text('[data-yc-year]'), /^1040 A\.G\./);
  await page.press('[data-yc-step="-1"]');
  const jump = page.find('[data-yc-jump]'), to = [...jump.querySelectorAll('option')].map((o) => o.value).find((y) => y !== '1039' && y);
  await page.pick(jump, to);
  assert.equal(root.getAttribute('data-year'), to);
  const count = (y) => { root.yearCalendar.show(y); return shownItems(page).filter((li) => li.hasAttribute('data-repeat') && li.getAttribute('data-y')).length; };
  assert.ok(count(900) < count(1000) && count(1000) < count(1039));
  root.yearCalendar.show(-3000);
  assert.match(page.text('[data-yc-year]'), /^3,000 B\.G\./);
});

test("a volume's page gets the calendar when its tab comes into sight", async () => {
  const page = await open('/novel/vol-1/', { local: { hoow: '{"mode":"bts"}' } });
  assert.ok(!page.$('.year-calendar__day'));
  await page.pass(50);
  assert.equal(page.$$('.year-calendar__day').length, 365);
  assert.ok(page.fetched.includes('/lore/calendar/'));
});

/* ---- the Story Chronology */
test('the chronology opens on its volume, and its tabs and chapters open', async () => {
  const page = await open('/novel/vol-2/', { local: { hoow: '{"mode":"bts"}' } });
  const grid = page.find('[data-tree-grid]'), tabs = [...grid.querySelectorAll('[role="tab"]')];
  const on = () => tabs.findIndex((t) => t.getAttribute('aria-selected') === 'true');
  const panel = () => [...grid.querySelectorAll('.tree-grid__panel')].filter((p) => !p.hidden);
  assert.equal(on(), 1);
  assert.equal(panel().length, 1);
  await page.press(tabs[0]);
  assert.equal(panel()[0].getAttribute('data-tab'), tabs[0].getAttribute('data-tab'));
  await page.key(tabs[0], 'ArrowLeft');
  assert.ok(on() === tabs.length - 1 && page.document.activeElement === tabs.at(-1));
  await page.key(tabs.at(-1), 'Home');
  await page.key(tabs[0], 'ArrowRight');
  await page.key(tabs[1], 'a');
  assert.equal(on(), 1);
  const groups = [...panel()[0].querySelectorAll('.tree-grid__group')], closed = () => groups.filter((g) => g.hasAttribute('data-closed')).length;
  await page.press('[data-tree-grid-all="open"]');
  assert.equal(closed(), 0);
  await page.press('[data-tree-grid-all="close"], [data-tree-grid-all]:not([data-tree-grid-all="open"])');
  assert.equal(closed(), groups.length);
  await page.press(groups[0].querySelector('.tree-grid__toggle'));
  assert.equal(closed(), groups.length - 1);
  assert.equal(groups[0].querySelector('.tree-grid__toggle').getAttribute('aria-expanded'), 'true');
  assert.ok(groups[0].querySelector('.tree-grid__row td').getAttribute('data-label'), 'a phone shows each cell with its heading');
  const ar = await open('/ar/novel/vol-2/', { local: { hoow: '{"mode":"bts","lang":"ar"}' } });
  const arTabs = ar.$$('[data-tree-grid] [role="tab"]');
  await ar.key(arTabs[1], 'ArrowRight');
  assert.equal(arTabs[0].getAttribute('aria-selected'), 'true', 'right to left');
});
