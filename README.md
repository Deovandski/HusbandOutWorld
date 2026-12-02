# A Husband Out Of This World

![](Legacy/Behind%20The%20Scenes/WorldMapMD.png)

## SPOILER WARNING!

This repo makes everything behind the #HusbandOutWorld series available. EVERYTHING!

Want the reader-friendly version with fewer spoilers? Visit the website: **[HusbandOutWorld.com](https://www.husbandoutworld.com)**. It starts in **Public** mode, with the full light novel and the lore as the blog showed it. Flip the switch to **Behind The Scenes** and every page adds the author's full notes (after a spoiler warning).

Enjoying the story? The eBook is on [Amazon](https://www.amazon.com/dp/B0BT5XM4QC). Please support the series there!

## 

### What's where?

| Folder | What's inside |
|---|---|
| [Legacy](Legacy) | **The originals, made by humans, unchanged.** `Legacy/Public` is the old blog (reader-facing, light on spoilers). `Legacy/Behind The Scenes` is everything else: the light novel manuscripts, the story notes for Arcs #2 to #5, the World Lore docs, the spreadsheets, the fonts, every illustration with its source files, and the webcomic's raw pages (`Webcomic/Vol N/Chapter N/Sub N`). |
| [content](content) | The website's page map, short AI-written summaries and alt text, all built from Legacy. Also `blur.json`: pictures the website shows blurred, without changing Legacy. Also `blog-photos.json`: descriptions (and any missing dates) for the photos on the Blog page. New Blog photos go in [Legacy/Public/Blog Photos](Legacy/Public/Blog%20Photos). |
| [content/i18n](content/i18n) | The website's translations (Chinese, Japanese, Portuguese, Spanish, Arabic, Korean, Malay, Thai, German, Vietnamese, Italian, French, Hindi, Indonesian), written ahead of time by AI. See [tools/i18n.py](tools/i18n.py). |
| [tools](tools), [site](site) | The website's build script, styles and code. |
| [AI-DISCLOSURE.md](AI-DISCLOSURE.md) | What a human made, what an AI made, and how they fit together. |

Everything on the website comes from Legacy. It is shortened, rearranged or labeled, never invented. If the two ever disagree, Legacy wins.

### For AI tools

The website publishes the whole series as plain text: [llms.txt](https://www.husbandoutworld.com/llms.txt) (index), [llms-full.txt](https://www.husbandoutworld.com/llms-full.txt) (Public layer) and [llms-full-bts.txt](https://www.husbandoutworld.com/llms-full-bts.txt) (everything). The same text also comes in smaller files by section (each about 300 KB or less), listed with their sizes in llms.txt, for readers that stop partway through a long file. Every page also has a Markdown copy at its address plus `index.md`; a very long one (Characters) splits its full notes into one file per category. Translated pages that are ready (90% or more) have a Markdown twin in their language too, listed per language in llms.txt. All of these are in the sitemap.

### Build the website yourself

```
pip install -r tools/requirements.txt
python tools/build.py
```

The site lands in `_site/`. GitHub Actions builds and publishes it on every push to `main`. `python tools/check_site.py _site` checks that every page's pictures are in the build and shows the site's size against GitHub Pages' 1 GB limit (the publish run does this too, and shows the sizes on its summary page).

Pictures in `Legacy/` keep no location and are at most 2400px on their long side (#156): run `python tools/strip_gps.py` and `python tools/photos_resize.py` on new photos before committing (`--check` on either changes nothing). The art programs' source files (`.xcf`, `.clip`, `.tif`) aren't kept in the repo; [content/art-sources.json](content/art-sources.json) lists the ones that were here.

`google0c08003a2b869d98.html` at the repo root verifies the site in Google Search Console. The build publishes it unchanged at the site's root. **Never remove it**: Search Console checks it again from time to time, and the site stops being verified without it.

### Reusable components

| Component | Files | What it does |
|---|---|---|
| FastTab (`.fasttab`) | `fast_tab_html()` in [tools/build.py](tools/build.py), [site/js/fast-tab.js](site/js/fast-tab.js), [site/css/fast-tab.css](site/css/fast-tab.css) | A collapsible section in the style of Dynamics 365 F&O FastTabs: the title in bold, live summary fields on the right while it's closed (a game sends them with a `fasttab:summary` event, like its best score) and a chevron. Built on `<details>`, so it works without JavaScript and a game inside pauses while closed. Options: Expand all / Collapse all buttons (`data-fasttabs`), `/page/#id` opens one, and `data-fasttabs-share` keeps `?open=<code>` in the address (a bit per FastTab, by its permanent `data-bit`), so a link opens the same ones. Every game on the [Playground](https://www.husbandoutworld.com/playground/). Ported from Deovandski/Deovandski (`FastTab.astro` and the Playground's share code, #316). |
| Installable app (PWA) | [tools/pwa.py](tools/pwa.py), [site/sw.js](site/sw.js), settings in `"app"` in [content/site.json](content/site.json) | Makes the site installable on phones and computers: writes the manifest (name, colours, home-screen shortcuts), the app icons (made from a logo, including a maskable one for Android) and a service worker. The worker keeps the home page and every page a reader opens readable offline, as text only; pictures are never saved. Pages always come from the server first (`no-cache`), so a reader sees a deploy on the very next visit; only CSS and scripts with a `?v=<hash>` address are served from the saved copy first. The worker registers once the page has loaded and the browser is idle, and its install fetches each file once. Options include `skip_files` (files the worker never touches) and `offline_colors`. Adapted from Deovandski/Deovandski (PR #160). |
| Install app (`.install-app`) | `install_app_html()` in [tools/build.py](tools/build.py), [site/js/install-app.js](site/js/install-app.js), [site/css/install-app.css](site/css/install-app.css) | An "Install app" button, in Settings › App. It shows only when the browser can install the site right now; otherwise one line says how (Android: open the page in Chrome, then ⋮ → Install app; iPhone/iPad: Share, then Add to Home Screen; other browsers: which ones can install it). Inside the installed app it says so. Saves nothing. Ported from Deovandski/Deovandski (`InstallApp.astro`, #292). |
| Iso darts (`.iso-darts`) | `iso_darts_html()` in [tools/build.py](tools/build.py), [site/js/iso-darts.js](site/js/iso-darts.js), [site/css/iso-darts.css](site/css/iso-darts.css), the game in [content/territory-snipping.json](content/territory-snipping.json) | An on-rails darts scene in an isometric room: scripted speech bubbles, then a timed round on a board of coloured territories (claim, cancel, smaller is worth more) with a swaying aim. Next and Throw! are buttons (Space or Enter throws), every line and result is announced, and reduced motion drifts the aim slowly and skips the spin. It pauses while it's off screen, its FastTab is closed or the tab is hidden, and picks up where it left off. All its words are in the page, so the translations reach them. Territory Snipping on the [Playground](https://www.husbandoutworld.com/playground/). Ported from Deovandski/Deovandski (`IsoDarts.astro`). |
| Nav menu (`.navmenu`) | `nav_menu_html()` in [tools/build.py](tools/build.py), [site/js/nav-menu.js](site/js/nav-menu.js), [site/css/nav-menu.css](site/css/nav-menu.css) | The header's main menu: a row of links with the current page marked while they fit; when they don't, one button with the current page's name (or "Menu") and a ▾ that drops down every link as 44px rows. It measures itself (a ResizeObserver on the menu and its links, #165), so it switches for any window width, language or font with no fixed breakpoint; without JavaScript, 640px and narrower get the drop-down. Built on `<details>`, so it works without JavaScript; Esc (focus back to the button), a press outside or following a link closes it. It slides in unless reduced motion is on and lines up with the right edge in Arabic. The current page is marked by the build from each page's URL; every word is in the page. Ported from Deovandski/Deovandski (`NavMenu.astro`, #402), class names as in vraki-windows (#19). |
| Minari (`.minari`) | `minari_html()` in [tools/build.py](tools/build.py), [site/js/minari.js](site/js/minari.js), [site/css/minari.css](site/css/minari.css), the game in [content/minari.json](content/minari.json) (sources and Deo's answers in [content/qa/minari.md](content/qa/minari.md)) | Minari, the series' carved-statue game, as a working prototype against the computer (Nina, Aurora or Neferteri). Statues from Races, Fauna and Beasts, flora bases, terrain squares with type and height, a hidden nari stone, best of three. Names, pictures and lore links come from the World Lore pages through the build. Every control is a button (Tab, arrow keys, Enter), every move and result is announced, and nothing reveals the hidden stone. All its words are in the page, so the translations reach them. On the [Playground](https://www.husbandoutworld.com/playground/#minari). |
| Pixel Bagarisa (`.pixel-bagarisa`) | `pixel_bagarisa_html()` in [tools/build.py](tools/build.py), [site/css/pixel-bagarisa.css](site/css/pixel-bagarisa.css), the shapes in `"bagarisa"` in [content/site.json](content/site.json) | A pixel-art Bagarisa drawn at build time from 32 × 32 shapes (no image file), after the Fauna illustration. `data-awake="true"` opens its eye and lights its tusk; it breathes gently unless reduced motion is on. Its root is a `<span>`, so it fits inside a button. The helper in the Playground's quizzes. |
| Pixel loader (`.pixel-loader`) | `pixel_loader_html()` in [tools/build.py](tools/build.py), [site/js/pixel-loader.js](site/js/pixel-loader.js), [site/css/pixel-loader.css](site/css/pixel-loader.css), the picture and words in `"loader"` in [content/site.json](content/site.json) | A full-screen cover while a page loads: a picture under a speech bubble. Here it's the Forway emblem turning, with "Please wait a tiny timehunk". It also takes a pixel-art sprite drawn at build time from 32 × 32 shapes (no image file), like Peeta on deovandski.com. It lifts once the page's scripts have run and its fonts are in (at most 1.5 s for fonts, 8 s in all), and at once on Back. Never shows without JavaScript; `role="status"`; it only turns, bobs and blinks without reduced motion. Ported from Deovandski/Deovandski (`PixelLoader.astro`, #337). |
| Play sideways (`.play-sideways`) | `play_sideways_html()` in [tools/build.py](tools/build.py), [site/js/play-sideways.js](site/js/play-sideways.js), [site/css/play-sideways.css](site/css/play-sideways.css) | Wraps a game that needs a wide screen: on a phone held upright it asks to turn the phone sideways (with "Play full screen" where the browser can lock the screen, and "Play upright instead"), and shows the game once it's sideways. Adapted from Deovandski/Deovandski (`GimmickPlay.astro`). |
| Photo viewer (`#photo-viewer`) | `photo_viewer_html()` in [tools/build.py](tools/build.py), [site/js/photo-viewer.js](site/js/photo-viewer.js), [site/css/photo-viewer.css](site/css/photo-viewer.css) | Every picture opens bigger when pressed, with its caption and its date when there is one; ‹ › step through a gallery or the pictures on the page. Replaces the old lightbox. Ported from Deovandski/Deovandski (PR #205). |
| Quiz card (`.quiz-card`) | `quiz_card_html()` in [tools/build.py](tools/build.py), [site/js/quiz-card.js](site/js/quiz-card.js), [site/css/quiz-card.css](site/css/quiz-card.css) | A multiple-choice quiz with a score card and a helper beside it: 10 questions a game, one freebie per game (the helper narrows the answers to two), chatter and fun facts in the helper's bubble, and a "Read more" link after each answer. Questions are pictures (answers drawn from a pool of the same kind, from other groups) or text (their own options). The best score is saved in this browser (`data-save`), and `data-track-seen` asks unseen questions first. Every word is in the page. What in the World Is That? and Out of This World Trivia on the [Playground](https://www.husbandoutworld.com/playground/). Ported from Deovandski/Deovandski (`PhotoQuiz.astro`, #290), with the picture made optional. |
| Share page (`.share-page`) | `share_page_html()` in [tools/build.py](tools/build.py), [site/js/share-page.js](site/js/share-page.js), [site/css/share-page.css](site/css/share-page.css) | A "Share this page" button, in Settings › App under Install app, shown only inside the installed app (it has no address bar; `when='always'` shows it everywhere). It opens the device's share sheet with the page's title and its address as it is now (query and hash included); without a share sheet it copies the address and says "Link copied. Paste it anywhere.", and if the clipboard is refused too it shows the address. Closing the share sheet says nothing; it saves and sends nothing. Every word is in the page. Ported from Deovandski/Deovandski (`SharePage.astro`, #452). |
| Stroke practice (`.stroke-practice`) | `vraki_practice_html()` in [tools/build.py](tools/build.py), [site/js/stroke-practice.js](site/js/stroke-practice.js), [site/css/stroke-practice.css](site/css/stroke-practice.css), the strokes in [content/vraki-strokes.json](content/vraki-strokes.json) | Writing practice for a script drawn as lines across a dot grid, like kana drills: pick a character or word, trace the guide (the typeface itself) or write from memory, with a finger, pen or mouse, and get a rating out of 100 for shape, stroke order and direction, one continuous line, and the upper-case circles drawn after the character. A tip names the first thing to fix and a red ring marks where; Show me draws it in order. Best rating per character saved in this browser. Vraki Writing Practice on the [Playground](https://www.husbandoutworld.com/playground/). Drawing surface after Deovandski/Deovandski's `DrawingPad.astro`. |
| Terminal screen (`.terminal`) | `terminal_screen_html()` in [tools/build.py](tools/build.py), [site/js/terminal-screen.js](site/js/terminal-screen.js), [site/css/terminal-screen.css](site/css/terminal-screen.css) | An old-school terminal (green phosphor, amber headings, scan lines, blinking cursor) that types its text out in about 2 seconds; click or any key shows it all, and reduced motion shows it at once. `terminal:start` and `terminal:done` events; always left to right, `translate="no"`. Used by Stats for nerds (`/debug/`). Ported from Deovandski/Deovandski-repo-template (`TerminalScreen.astro`). |
| Video player (`.hv-video`) | `video_figure()` in [tools/build.py](tools/build.py), [site/css/video.css](site/css/video.css) | A captioned, never-autoplaying video. In markdown, `![caption](clip.mp4)` becomes one. |

### Spot something wrong, or want to make a change?

Create an issue or feel free to send a PR!

### Are you a D&D DM and want to have fun with our World Lore?

All D&D content now lives in the [Vraki West March Campaign](https://github.com/Deovandski/Vraki-West-March-Campaign-D-D) repo: an open-table West Marches campaign set in this world, with a World Lore summary, travel rules, quests, stat blocks and ready-made adventurers. If you host a campaign, let us know! Love to see pics!

Monetized videos, streams and social media posts about the series are welcome, and so are streams and 3D prints made from the source files: just credit us. Any other commercial use needs approval first. See [Permissions beyond the license](LICENSE.md#permissions-beyond-the-license).

### Are you an artist, illustrator, etc?

Feel free to peruse. If you have any questions, let us know. We’re open for collabs and crossposts!

### Are you a publisher?

Want to reach out to the author? We’re open to a copyright/trademark transfer for an Omnibus vol or other publishing ideas, including a new version through a ghostwriter. Reach out on [LinkedIn](https://www.linkedin.com/in/deovandski/) or email [Deovandski@outlook.com](mailto:Deovandski@outlook.com) for more info!

### Want to use the Vraki font?

The Vraki typeface in [Logo and Font](Legacy/Behind%20The%20Scenes/Logo%20and%20Font) has its own [license](Legacy/Behind%20The%20Scenes/Logo%20and%20Font/LICENSE.md). Non-commercial use is free with attribution. Commercial use needs approval and a fee, kept small for artists and creators to support the community; ask on [LinkedIn](https://www.linkedin.com/in/deovandski/) or email [Deovandski@outlook.com](mailto:Deovandski@outlook.com). Please don't alter the font without permission.

© Deovandski Skibinski Junior. *A Husband Out of This World* and *#HusbandOutWorld* are trademarks of Deovandski Skibinski Junior. Licensed under CC‑BY‑NC‑SA‑4.0, except the fonts in Logo and Font (see [LICENSE.md](LICENSE.md) for copyright, trademarks and fonts).
