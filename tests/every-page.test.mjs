/* What is on every page: the mode switch, Settings, the menu, the photo viewer, installing, sharing, the loading screen. */
import test from 'node:test';
import assert from 'node:assert/strict';
import { open } from './fake-page.mjs';

const KEY = 'hoow';

test('Behind The Scenes asks first, and is remembered', async () => {
  const page = await open('/lore/');
  const root = page.document.documentElement, dialog = page.find('#spoiler-dialog');
  assert.notEqual(root.dataset.mode, 'bts');
  await page.press('.mode-switch');
  assert.ok(dialog.open);
  dialog.close('');
  assert.notEqual(root.dataset.mode, 'bts');
  await page.press('.mode-switch');
  dialog.close('ok');
  assert.equal(root.dataset.mode, 'bts');
  assert.equal(page.saved(KEY).mode, 'bts');
  assert.equal(page.find('.mode-switch').getAttribute('aria-checked'), 'true');
  await page.press('.mode-switch');
  assert.equal(page.saved(KEY).mode, 'public');
  const again = await open('/lore/', { local: { [KEY]: '{"mode":"bts"}' } });
  assert.equal(again.document.documentElement.dataset.mode, 'bts');
});

test("the Writers' Room asks at its door, and opens after a yes", async () => {
  const page = await open('/lore/');
  const door = page.find('a[data-ask-bts]');
  await page.press(door);
  assert.ok(page.find('#spoiler-dialog').open);
  assert.ok(page.$$('#spoiler-dialog [data-ask="mode"]').every((el) => el.hidden) && page.$$('#spoiler-dialog [data-ask="room"]').every((el) => !el.hidden));
  assert.deepEqual(page.moved, []);
  page.find('#spoiler-dialog').close('ok');
  assert.deepEqual(page.moved, [door.href]);
  const inside = await open('/writers-room/');
  assert.ok(inside.find('#spoiler-dialog').open, 'opened by its address, the page asks by itself');
  const bts = await open('/writers-room/', { local: { [KEY]: '{"mode":"bts"}' } });
  assert.ok(!bts.find('#spoiler-dialog').open);
});

test('a link with ?mode=bts asks, and leaves a clean address', async () => {
  const page = await open('/lore/cities/?mode=bts#forway');
  assert.ok(page.find('#spoiler-dialog').open);
  assert.equal(page.here.search + page.here.hash, '#forway');
});

test('an old browser without dialogs is asked another way', async () => {
  const page = await open('/lore/');
  page.find('#spoiler-dialog').showModal = null;
  page.yes = false;
  await page.press('.mode-switch');
  assert.equal(page.asked.length, 1);
  assert.notEqual(page.document.documentElement.dataset.mode, 'bts');
  page.yes = true;
  await page.press('.mode-switch');
  assert.equal(page.document.documentElement.dataset.mode, 'bts');
});

test('Settings changes how the page looks, and keeps it', async () => {
  const page = await open('/lore/');
  await page.press('.settings-btn');
  assert.ok(page.find('#settings-dialog').open);
  await page.pick('[data-setting="theme"]', 'light');
  await page.pick('[data-setting="size"]', '22');
  await page.pick('[data-setting="vraki"]', true);
  const root = page.document.documentElement;
  assert.equal(root.dataset.theme, 'light');
  assert.equal(root.style.getPropertyValue('--fs'), '22px');
  assert.ok(root.classList.contains('vraki'));
  const kept = page.saved(KEY);
  assert.deepEqual([kept.theme, kept.size, kept.vraki], ['light', 22, true]);
  const again = await open('/novel/', { local: { [KEY]: JSON.stringify(kept) } });
  assert.equal(again.document.documentElement.dataset.theme, 'light', 'the next page starts that way');
});

test('another language opens the same page, and is remembered', async () => {
  const page = await open('/lore/cities/?a=1#forway');
  await page.pick('[data-setting="lang"]', 'ar');
  assert.ok(page.moved.at(-1).endsWith('/ar/lore/cities/?a=1#forway'), page.moved.at(-1));
  assert.equal(page.saved(KEY).lang, 'ar');
  const ar = await open('/ar/lore/cities/', { local: { [KEY]: '{"lang":"ar"}' } });
  await ar.pick('[data-setting="lang"]', 'en');
  assert.ok(ar.moved.at(-1).endsWith('.com/lore/cities/'));
  assert.ok(ar.find('[data-setting="vraki"]').disabled, 'the Vraki letters spell English');
});

test('the menu turns into one button when its links do not fit', async () => {
  const wide = (w) => (window, document) => {
    const rows = document.querySelectorAll('.navmenu__row > li');
    rows.forEach((li, i) => { li.getBoundingClientRect = () => ({ left: i * w, right: (i + 1) * w, top: 0 }); });
  };
  const fits = await open('/lore/', { before: wide(5) }), tight = await open('/lore/', { before: wide(200) });
  const nav = tight.find('[data-navmenu]'), drop = tight.find('.navmenu__drop');
  assert.ok(!fits.find('[data-navmenu]').classList.contains('navmenu--compact') && nav.classList.contains('navmenu--compact'));
  drop.open = true;
  await tight.key('.navmenu__list a', 'Escape');
  assert.ok(!drop.open && tight.document.activeElement.localName === 'summary');
  drop.open = true;
  await tight.send('main', 'pointerdown');
  assert.ok(!drop.open, 'a press outside closes it');
  drop.open = true;
  wide(5)(tight.window, tight.document);
  await tight.pass(100);
  assert.ok(!nav.classList.contains('navmenu--compact') && !drop.open, 'there is room again');
  assert.deepEqual(tight.$$('.navmenu__list a').map((a) => a.textContent), tight.$$('.navmenu__row a').map((a) => a.textContent));
});

test('a picture opens bigger, with the others of its set', async () => {
  const page = await open('/blog/');
  const tiles = page.$$('[data-gallery]'), dlg = page.find('#photo-viewer'), big = dlg.querySelector('.pv-fig img');
  assert.ok(tiles.length > 100);
  await page.press(tiles[0]);
  assert.ok(dlg.open && big.src.endsWith(tiles[0].dataset.full ?? tiles[0].getAttribute('href')));
  assert.equal(page.text('.pv-text'), tiles[0].dataset.caption.trim());
  await page.press('.pv-next');
  assert.ok(big.src.endsWith(tiles[1].dataset.full ?? tiles[1].getAttribute('href')));
  await page.key(dlg, 'ArrowLeft');
  await page.key(dlg, 'ArrowLeft');
  assert.ok(big.src.endsWith(tiles.at(-1).dataset.full ?? tiles.at(-1).getAttribute('href')), 'the first follows the last');
  await page.press(big);
  assert.ok(!dlg.open && page.document.activeElement === tiles[0], 'back where the visitor was');
});

const SMALL = (body, lang = 'en', dir = 'ltr') => `<!doctype html><html lang="${lang}" dir="${dir}"><body><main>${body}</main><dialog id="photo-viewer"><span class="pv-enlarge">Enlarge</span>
  <div class="pv-fig"><img></div><button class="pv-prev"></button><button class="pv-next"></button><p class="pv-text"></p><time class="pv-date"></time></dialog></body></html>`;

test('which pictures open, and the day they show', async () => {
  const page = await open('/', { scripts: ['photo-viewer.js'], html: SMALL(`<img id="a" src="/p/2024-06-28-2.jpg" alt="A lake"><img id="b" src="/b.jpg" alt=""><img id="c" src="/c.jpg" alt="Tiny" width="20">
    <div data-no-zoom><img id="d" src="/d.jpg" alt="No"></div><a id="e" href="/e.png" data-date-label="Circa 2013">E</a><a id="f" href="/page/">a page</a>`, 'ar', 'rtl') });
  const dlg = page.find('#photo-viewer');
  for (const no of ['#b', '#c', '#d', '#f']) { await page.press(no); assert.ok(!dlg.open, no); }
  page.$$('main img, main a').forEach((el) => { el.getClientRects = () => [1]; });
  await page.key('#a', 'Enter');
  assert.ok(dlg.open && page.text('.pv-text') === 'A lake' && page.find('.pv-date').getAttribute('datetime') === '2024-06-28');
  assert.match(page.text('.pv-date'), /2024|٢٠٢٤/);
  await page.key(dlg, 'ArrowLeft');
  assert.equal(page.text('.pv-date'), 'Circa 2013', 'right to left, the left arrow goes on');
  assert.equal(page.find('#a').getAttribute('aria-label'), 'Enlarge: A lake');
  page.find('main').insertAdjacentHTML('beforeend', '<img id="late" src="/l.jpg" alt="Late">');
  await page.pass(50);
  assert.equal(page.find('#late').getAttribute('role'), 'button', 'one that a script adds later too');
});

test('installing the app', async () => {
  const note = async (ua, media = []) => {
    const page = await open('/lore/', { media, before: (w) => { w.navigator.userAgent = ua; } });
    return page.text('[data-install-app] .install-app__note');
  };
  const said = await Promise.all([note('iPhone'), note('Android'), note('Linux'), note('Linux', ['(display-mode: standalone)'])]);
  assert.equal(new Set(said).size, 4, 'each says how, in its own words');
  const page = await open('/lore/');
  const btn = page.find('.install-app__btn');
  const offer = (outcome) => page.send(page.window, 'beforeinstallprompt', { prompt() { page.prompted = (page.prompted || 0) + 1; }, userChoice: Promise.resolve({ outcome }) });
  assert.ok(btn.hidden);
  await offer('dismissed');
  assert.ok(!btn.hidden);
  await page.press(btn);
  assert.equal(page.prompted, 1);
  assert.ok(btn.hidden, 'an offer can be used once');
  await offer('accepted');
  await page.press(btn);
  const done = page.text('.install-app__note');
  await page.send(page.window, 'appinstalled');
  assert.ok(done && btn.hidden && page.text('.install-app__note') === done);
});

test('sharing the page, only inside the installed app', async () => {
  const site = await open('/lore/');
  assert.ok(site.find('[data-share-page]').hidden);
  const app = await open('/lore/#x', { media: ['(display-mode: standalone)'] });
  const note = '.share-page__note';
  assert.ok(!app.find('[data-share-page]').hidden);
  await app.press('.share-page__btn');
  assert.deepEqual(app.copied, ['https://www.husbandoutworld.com/lore/#x']);
  assert.ok(app.text(note));
  const shared = [];
  app.window.navigator.share = async (d) => { shared.push(d.url); };
  await app.press('.share-page__btn');
  assert.ok(shared.length === 1 && app.text(note) === '' && app.copied.length === 1);
  app.window.navigator.share = async () => { throw new Error('no'); };
  app.window.navigator.clipboard = null;
  await app.press('.share-page__btn');
  assert.ok(app.text(note).includes('https://www.husbandoutworld.com/lore/#x'), 'when nothing works, it shows the address');
});

test('the loading screen lifts, also when a font never comes', async () => {
  const page = await open('/lore/');
  assert.ok(page.$('[data-pixel-loader]'));
  await page.pass(1000);
  assert.ok(!page.$('[data-pixel-loader]'));
  const slow = await open('/lore/', { before: (w, d) => { d.fonts.ready = new Promise(() => {}); } });
  await slow.pass(1000);
  assert.ok(slow.$('[data-pixel-loader]') && !slow.find('[data-pixel-loader]').classList.contains('is-done'));
  await slow.pass(1000);
  assert.ok(!slow.$('[data-pixel-loader]'));
});
