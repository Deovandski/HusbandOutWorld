// FastTab (reusable component): a collapsible section in the style of Dynamics 365 Finance & Operations FastTabs.
// A full-width header with the title in bold on the left, short "summary fields" on the right (shown while it's
// collapsed, like F&O) and a chevron that flips when it opens. A thin divider separates each FastTab from the next.
// Built on <details>/<summary>, so it opens with a click, a tap, Enter or Space, screen readers hear collapsed or
// expanded, and it works without JavaScript. Hidden content is display:none; that alone doesn't stop a script's timers,
// so a game with a loop pauses itself while it can't be seen (iso-darts.js watches with an IntersectionObserver, #155).
// Ported from Deovandski/Deovandski (src/components/reusable/FastTab.astro and the Playground's share code, #316)
// for #151.
//
// Usage: fast_tab_html(title, inner, id=…, summary=…, bit=…) in tools/build.py writes
//   <details class="fasttab" id="minari" data-bit="2">
//     <summary class="fasttab__header"><span class="fasttab__title">Minari</span>
//       <span class="fasttab__summary" data-fasttab-summary></span><svg class="fasttab__chevron">…</svg></summary>
//     <div class="fasttab__body">… the game …</div>
//   </details>
// and the page loads this script and site/css/fast-tab.css. Several on one page work.
//
// Options (data attributes):
//   [data-fasttabs="open" | "close"]  a button: opens or closes every FastTab in the nearest container that has them
//                                     ("Expand all / Collapse all").
//   [data-fasttabs-share="open"]      on a container: the address keeps ?open=<code>, which of its FastTabs are open
//                                     (bit n = the FastTab with data-bit="n", in base 36), so a shared link opens the
//                                     same ones. Never reuse a FastTab's number, or old links open the wrong ones.
//   /page/#id                         opens that FastTab and scrolls to it.
// Summary fields: anything inside a FastTab can set its summary by dispatching a bubbling
//   el.dispatchEvent(new CustomEvent('fasttab:summary', { bubbles: true, detail: 'Best 8 / 10' }));
// (an empty detail clears it). Games use this for their best score, from their save.
// Opening one fires a window resize, so a game drawn while hidden can lay itself out.
// Theme: --fasttab-accent, --fasttab-line, --fasttab-muted, --fasttab-hover (see fast-tab.css).
// Accessible: native <details>; the chevron is aria-hidden. Reduced motion: no chevron animation.
(function () {
  var tabs = Array.prototype.slice.call(document.querySelectorAll('details.fasttab'));
  if (!tabs.length) return;

  tabs.forEach(function (d) {
    d.addEventListener('fasttab:summary', function (e) {
      if (e.target.closest && e.target.closest('details.fasttab') !== d) return;
      var s = d.querySelector('[data-fasttab-summary]');
      if (s) s.textContent = e.detail || '';
    });
    d.addEventListener('toggle', function () {
      if (d.open) window.setTimeout(function () { window.dispatchEvent(new Event('resize')); }, 0);
    });
  });

  Array.prototype.forEach.call(document.querySelectorAll('[data-fasttabs]'), function (btn) {
    btn.addEventListener('click', function () {
      var scope = btn.parentElement;
      while (scope && !scope.querySelector('details.fasttab')) scope = scope.parentElement;
      var open = btn.getAttribute('data-fasttabs') === 'open';
      if (scope) Array.prototype.forEach.call(scope.querySelectorAll('details.fasttab'), function (d) { d.open = open; });
    });
  });

  function openFromHash() {
    var id = decodeURIComponent(location.hash.slice(1));
    if (!id) return;
    var el = document.getElementById(id);
    if (el && el.tagName === 'DETAILS' && el.classList.contains('fasttab')) {
      el.open = true;
      el.scrollIntoView({ block: 'start' });
    }
  }

  // Share code: ?open=<base 36 bit mask> (BigInt where the browser has it, so any number of FastTabs works).
  Array.prototype.forEach.call(document.querySelectorAll('[data-fasttabs-share]'), function (box) {
    var param = box.getAttribute('data-fasttabs-share') || 'open';
    var mine = Array.prototype.slice.call(box.querySelectorAll('details.fasttab[data-bit]'));
    var big = typeof BigInt === 'function';
    function fromCode(code) {
      var mask = big ? BigInt(0) : 0;
      for (var i = 0; i < code.length; i++) {
        var d = parseInt(code[i], 36);
        if (isNaN(d)) return big ? BigInt(0) : 0;
        mask = big ? mask * BigInt(36) + BigInt(d) : mask * 36 + d;
      }
      return mask;
    }
    function has(mask, n) { return big ? ((mask >> BigInt(n)) & BigInt(1)) === BigInt(1) : Math.floor(mask / Math.pow(2, n)) % 2 === 1; }
    var code = new URLSearchParams(location.search).get(param);
    if (code) {
      var mask = fromCode(code.toLowerCase());
      mine.forEach(function (t) { if (has(mask, +t.getAttribute('data-bit'))) t.open = true; });
    }
    var pending = 0;
    function write() {
      var m = big ? BigInt(0) : 0;
      mine.forEach(function (t) {
        if (!t.open) return;
        var n = +t.getAttribute('data-bit');
        m = big ? m | (BigInt(1) << BigInt(n)) : m + Math.pow(2, n);
      });
      var u = new URL(location.href);
      if (big ? m > BigInt(0) : m > 0) u.searchParams.set(param, m.toString(36));
      else u.searchParams.delete(param);
      if (u.href !== location.href) history.replaceState(history.state, '', u);
    }
    // "Expand all" toggles every FastTab at once: write the code once, after the last one.
    mine.forEach(function (t) {
      t.addEventListener('toggle', function () { cancelAnimationFrame(pending); pending = requestAnimationFrame(write); });
    });
  });

  openFromHash();
  window.addEventListener('hashchange', openFromHash);
})();
