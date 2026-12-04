// Region map (reusable component): a picture (a map) with outlined regions drawn over it. Press a region, its
// badge or its row in the lists, and the card under the map shows that region's details. A second colouring
// ("bands": each region's place on an ordered scale) can be switched on, with its key. On a narrow screen the map
// stays big enough to press and scrolls sideways; "Fit whole map" shrinks it to the screen and back. Made for the
// Water Regions on the Lands page (#171), after the artifact Deovandski approved (2026-12-04).
//
// Usage: region_map_html(…) in tools/build.py writes
//   <div class="region-map" data-region-map data-start="S2">
//     <p class="region-map__note">…</p>                              (optional: e.g. "Proposed …")
//     <div class="region-map__tools">
//       <div class="region-map__seg" role="group" aria-label="Colour the map by">
//         <button type="button" data-view="regions" aria-pressed="true">Regions</button>
//         <button type="button" data-view="bands" aria-pressed="false">Hash bands</button></div>
//       <button type="button" class="region-map__fit" aria-pressed="false" data-fit="Fit whole map" data-zoom="Zoom in">Fit whole map</button>
//       <ul class="region-map__key">…one <li> per band…</ul></div>
//     <div class="region-map__scroll" tabindex="0"><div class="region-map__inner">
//       <img …the picture… data-no-zoom>
//       <svg viewBox="0 0 W H" aria-hidden="true">
//         <path class="region-map__shape" data-region="S2" data-x="1790" style="--region:#2a9d8f;--band:#f0a13a" d="…"/>…
//         <g class="region-map__badge" data-region="S2" transform="translate(x,y)"><rect …/><text>S2</text></g>…
//       </svg></div></div>
//     <div class="region-map__card" aria-live="polite">
//       <section class="region-map__panel" data-region="S2" style="--region:#2a9d8f">…name, pills, where, lore…</section>…
//     </div>
//     <div class="region-map__lists">…<button type="button" class="region-map__row" data-region="S2">…</button>…</div>
//   </div>
// and the page loads this script and site/css/region-map.css. Several on one page work. Nothing is saved.
//
// Without JavaScript every panel shows, one after another, and the map shows every outline: nothing is hidden.
// Accessible: the rows in the lists are the buttons (Tab, Enter or Space); the outlines on the picture are for
// pointers only (aria-hidden), since each one has a row. The card is announced when it changes (aria-live). Every
// word is in the page, so the translations reach them; region codes (F1, S2) are translate="no".
// Reduced motion: no smooth scrolling.
// Theme: --region-map-card, --region-map-line, --region-map-ink, --region-map-muted, --region-map-accent,
// --region-map-min (the map's smallest width before it scrolls, 940px).
(function () {
  'use strict';
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function setup(root) {
    var all = function (sel) { return Array.prototype.slice.call(root.querySelectorAll(sel)); };
    var scroll = root.querySelector('.region-map__scroll');
    var inner = root.querySelector('.region-map__inner');
    var svg = root.querySelector('svg');
    var panels = all('.region-map__panel');
    if (!panels.length || !svg) return;
    var width = (svg.viewBox && svg.viewBox.baseVal && svg.viewBox.baseVal.width) || 1;
    root.classList.add('is-ready');

    function select(id, fromList) {
      var found = false;
      panels.forEach(function (p) { var on = p.getAttribute('data-region') === id; p.hidden = !on; found = found || on; });
      if (!found) return;
      all('[data-region]').forEach(function (el) {
        var on = el.getAttribute('data-region') === id;
        el.classList.toggle('is-selected', on);
        if (el.classList.contains('region-map__row')) el.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      var shape = root.querySelector('.region-map__badge[data-region="' + id + '"]');
      var x = shape ? parseFloat(shape.getAttribute('data-x')) : NaN;
      if (scroll && inner && !isNaN(x)) {
        var left = x / width * inner.scrollWidth - scroll.clientWidth / 2;
        scroll.scrollLeft = left;
      }
      if (fromList && scroll && scroll.scrollIntoView) {
        scroll.scrollIntoView({ block: 'nearest', behavior: calm ? 'auto' : 'smooth' });
      }
    }

    all('svg [data-region]').forEach(function (el) {
      el.addEventListener('click', function () { select(el.getAttribute('data-region'), false); });
    });
    all('.region-map__row').forEach(function (el) {
      el.addEventListener('click', function () { select(el.getAttribute('data-region'), true); });
    });
    all('[data-view]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var bands = btn.getAttribute('data-view') === 'bands';
        root.classList.toggle('is-bands', bands);
        all('[data-view]').forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
      });
    });
    var fit = root.querySelector('.region-map__fit');
    if (fit) {
      fit.addEventListener('click', function () {
        var on = root.classList.toggle('is-fit');
        fit.setAttribute('aria-pressed', on ? 'true' : 'false');
        fit.textContent = fit.getAttribute(on ? 'data-zoom' : 'data-fit');
      });
    }
    select(root.getAttribute('data-start') || panels[0].getAttribute('data-region'), false);
  }

  function init() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-region-map]'), setup);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
