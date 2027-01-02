# The tests of the code

They try the code that makes the website and the scripts on its pages. Whether the content is right (links, citations, the map's data) is checked elsewhere: in the build itself and in the checks of [check.yml](../.github/workflows/check.yml).

```
pip install -r tools/requirements.txt -r tests/requirements.txt
npm ci
npm test                                  # all of them, in two to three minutes
python -m pytest -q tests/test_travel.py  # one file of the Python ones
node --test tests/clocks.test.mjs         # one file of the scripts'
npm run test:report                       # all of them, and how much of the code they run (coverage-*.lcov)
```

**Run the Python ones first.** `test_website.py` builds the real website once, without pictures and in English and Arabic only, into `tests/.site` (never committed), and the scripts' tests open its pages from there. After changing a page or the build, run them again.

| Files | What they try |
|---|---|
| `test_*.py` | `tools/`, one file for each tool or group of tools. What they share is in `conftest.py`, and `small_world.py` has a made-up map for the travel rules. |
| `every-page.test.mjs` | what is on every page: the menu, Settings, the photo viewer, installing and sharing, the loading screen |
| `clocks.test.mjs` | the calendars, the Bahyum-meter and the Time Keeper |
| `pages.test.mjs` | the search, the map, the webcomic, The Writers' Room, Stats for nerds |
| `games.test.mjs` | the Playground's games and the Badge Maker |
| `lib.test.mjs` | `src/lib`, which the pages drawn by Astro share |
| `offline.test.mjs` | `site/sw.js`, which keeps the website working with no signal |

- **A test says what a reader or the author would notice,** not how the code does it, so the code can change without it.
- **The scripts' tests have no browser.** `fake-page.mjs` opens a page, presses, types and lets time pass; its top says how. It knows nothing about how things look.
- **In a `.mjs` test, compare elements with `assert.ok(a === b)`,** never `assert.equal`: a failure would print the whole page.
- **`tools/photos_history_rewrite.py` has no test on purpose.** It rewrites the repository's history, and only Deovandski runs it.
