/* src/lib: what the pages drawn by Astro share. */
import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { ROOT } from './fake-page.mjs';

process.chdir(ROOT);   // Astro runs there, and these files go by it
const lib = (name) => import(pathToFileURL(path.join(ROOT, 'src', 'lib', name)).href);

test('a file gets its version from what is in it, and a missing one gets none', async () => {
  const { asset } = await lib('site.ts');
  assert.match(asset('/css/site.css'), /^\/css\/site\.css\?v=[0-9a-f]{10}$/);
  assert.equal(asset('/css/site.css'), asset('/css/site.css'));
  assert.notEqual(asset('/js/app.js').split('=')[1], asset('/css/site.css').split('=')[1]);
  assert.equal(asset('/css/nowhere.css'), '/css/nowhere.css');
});

test('the menu is Home, then A to Z, then The Writers\' Room, and the languages are the ones with a folder', async () => {
  const { NAV, LANGUAGES } = await lib('site.ts');
  const middle = NAV.slice(1, -1).map((n) => n.label);
  assert.deepEqual(middle, [...middle].sort((a, b) => a.localeCompare(b, 'en')));
  assert.equal(NAV[0].href, '/');
  assert.ok(NAV.at(-1).asksBts && NAV.slice(0, -1).every((n) => !n.asksBts));
  assert.equal(LANGUAGES[0].code, 'en');
  const folders = fs.readdirSync(path.join(ROOT, 'content/i18n')).filter((d) => fs.existsSync(path.join(ROOT, 'content/i18n', d, 'meta.json')));
  assert.deepEqual(LANGUAGES.slice(1).map((l) => l.code).sort(), folders.sort());
  assert.ok(LANGUAGES.every((l) => l.name && l.htmlLang));
});

test('a sprite is its shapes, later ones on top, with a line around it', async () => {
  const { runsOf } = await lib('pixel-sprite.ts');
  const picture = (shapes, outline) => {
    const grid = Array.from({ length: 32 }, () => Array(32).fill('.'));
    for (const r of runsOf(shapes, outline)) for (let i = 0; i < r.width; i++) grid[r.y][r.x + i] = r.colour;
    return grid.slice(0, 6).map((row) => row.slice(0, 7).join(''));
  };
  assert.deepEqual(picture([{ t: 'rect', c: 'a', x: 2, y: 2, w: 3, h: 2 }, { t: 'px', c: 'b', pts: [[3, 2]] }], '#'),
    ['.......', '..###..', '.#aba#.', '.#aaa#.', '..###..', '.......']);
  assert.deepEqual(picture([{ t: 'poly', c: 'p', pts: [[1, 1], [5, 1], [5, 3], [1, 3]] }], '#'),
    ['.####..', '#pppp#.', '#pppp#.', '.####..', '.......', '.......']);
  assert.deepEqual(picture([{ t: 'ellipse', c: 'e', cx: 3, cy: 3, rx: 1, ry: 1 }], '#').slice(1, 6),
    ['..###..', '.#eee#.', '.#eee#.', '.#eee#.', '..###..']);
});

test('a part of a page shows while its button is pressed', async () => {
  const { shows } = await lib('pick-one.ts');
  assert.deepEqual(shows('version', 'raw'), { 'data-pick-show': 'version:raw', hidden: true });
  assert.equal(shows('version', 'short', true).hidden, false);
});

test('Astro gets the pages that Python read, and says so when they are missing', async () => {
  const { SITE, PAGES } = await lib('handed-over.ts');
  assert.ok(PAGES.length > 100 && PAGES.every((p) => p.url.startsWith('/') && p.title));
  assert.equal(new Set(PAGES.map((p) => p.url)).size, PAGES.length);
  assert.match(SITE.baseUrl, /^https:/);
  const elsewhere = fs.mkdtempSync(path.join(os.tmpdir(), 'empty-'));
  const go = `import(${JSON.stringify(pathToFileURL(path.join(ROOT, 'src/lib/handed-over.ts')).href)}).catch((e) => console.log(e.message))`;
  assert.match(execFileSync(process.execPath, ['--input-type=module', '-e', go], { cwd: elsewhere, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }), /site\.json isn't there\. Run "python tools\/build\.py/);
});
