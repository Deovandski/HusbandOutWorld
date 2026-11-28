// Pixel loader (reusable component): a full-screen "one moment" cover shown while a page finishes loading, so
// visitors never see the half-laid-out page (#149). A picture (here the Forway emblem, turning) or a pixel-art sprite
// stands under a speech bubble. It lifts once
// the page's scripts have run and its fonts are in (at most 1.5 s of waiting for fonts, never more than 8 s in all),
// and at once when you come back with the Back button. Without JavaScript it never shows.
// Ported from Deovandski/Deovandski (src/components/reusable/PixelLoader.astro, #337): same timing and look. A sprite
// is drawn into pixels by pixel_loader_html() in tools/build.py when the site builds (no image file); a picture is an
// <img class="pixel-loader__logo"> (add is-spinning to turn it).
//
// Usage: pixel_loader_html(text, label, image=… , spin=True) or pixel_loader_html(text, label, shapes=…) in
// tools/build.py writes, first thing in <body>,
//   <div class="pixel-loader" role="status" aria-label="Loading" data-pixel-loader>
//     <div class="pixel-loader__stage"><p class="pixel-loader__bubble"><span>Please wait a tiny timehunk</span>…dots…</p>
//       <img class="pixel-loader__logo is-spinning" src="/media/forway-emblem.png" alt="">   (or <svg class="pixel-loader__sprite">…</svg>)
//       <span class="pixel-loader__shadow"></span></div>
//   </div>
//   <script src="/js/pixel-loader.js"></script>   (not deferred: it starts counting right away)
//   <noscript><style>[data-pixel-loader]{display:none!important}</style></noscript>
// and every page loads site/css/pixel-loader.css in <head>. The words are in the page, so the translations reach them.
// Accessible: role="status" with a label while it shows, then removed; the page under it isn't hidden from screen
// readers. The picture turns, the sprite bobs and the dots blink only without prefers-reduced-motion. If this script never runs, the
// stylesheet fades the cover out by itself after 8 s.
// Theme: --loader-bg, --loader-bubble, --loader-ink, --loader-px, --loader-logo, --loader-spin (see pixel-loader.css).
(function () {
  var el = document.querySelector('[data-pixel-loader]');
  if (!el) return;
  var done = false;
  function lift() {
    if (done) return;
    done = true;
    el.classList.add('is-done');
    el.removeAttribute('role');
    setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 400);
  }
  function ready() {
    var fonts = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
    Promise.race([fonts, new Promise(function (r) { setTimeout(r, 1500); })]).then(function () {
      // Two frames: the page's own scripts (deferred, so they've run by now) have laid it out and it has painted once.
      requestAnimationFrame(function () { requestAnimationFrame(lift); });
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready);
  else ready();
  setTimeout(lift, 8000);
  // Coming back with the Back button: nothing to wait for.
  window.addEventListener('pageshow', function (e) { if (e.persisted) lift(); });
})();
