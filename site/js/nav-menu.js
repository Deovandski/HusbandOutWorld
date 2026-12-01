/*
 * Nav menu (reusable component, #155, #165): a site's main menu. A row of links while they all fit; when they don't,
 * one button with the current page's name and a ▾ that drops down every link (44px rows). The menu measures itself,
 * so there's no fixed breakpoint: it switches for a narrow window, a long language, a bigger text size or one link
 * too many, and switches back when there's room again.
 * Ported from Deovandski/Deovandski (src/components/reusable/NavMenu.astro, #401/#402), the header standard of
 * Deovandski-repo-template#23, with the same class names as vraki-windows' copy (site/nav-menu.js, its #19) so a fix
 * travels between the three. Here the build writes both copies of the links and marks the current page.
 *
 * The HTML comes from nav_menu_html() in tools/build.py (styles in site/css/nav-menu.css):
 *
 *   <nav class="navmenu" aria-label="Main" data-navmenu>
 *     <ul class="navmenu__row"><li><a href="/novel/" aria-current="page">Novel</a></li>…</ul>
 *     <details class="navmenu__drop">
 *       <summary><span class="navmenu__here">Novel</span><span class="navmenu__caret" aria-hidden="true">▾</span></summary>
 *       <ul class="navmenu__list"><li><a href="/novel/" aria-current="page">Novel</a></li>…</ul>
 *     </details>
 *   </nav>
 *
 * Give the <nav> the width it may use (in a flex row: flex: 1 1 0; min-width: 0). Its width doesn't depend on which
 * copy shows, so the switch never flickers back and forth.
 *
 * What this script does, for each [data-navmenu] on the page:
 * - Fits: adds .navmenu--js, then .navmenu--compact whenever the row's links are wider than the <nav>. A
 *   ResizeObserver re-checks when the <nav> or any link changes size (window, fonts loading, Vraki mode); no scroll
 *   or resize listeners. Without JavaScript, the CSS gives the drop-down at 640px and narrower.
 * - Closes the drop-down on Esc (focus goes back to the button), on a press outside it, when one of its links is
 *   followed, when the page comes back from the browser's back/forward cache, and when the row takes over again.
 * It's a <details>, so the drop-down opens and closes without JavaScript.
 */
(function () {
  document.querySelectorAll('[data-navmenu]').forEach(function (nav) {
    var drop = nav.querySelector('.navmenu__drop');
    var row = nav.querySelector('.navmenu__row');
    if (!drop) return;
    function close() { drop.open = false; }

    // The links' own extent, so the row's clipping and padding don't count; works left to right and right to left.
    function needed() {
      var items = row.children;
      if (!items.length) return 0;
      var a = items[0].getBoundingClientRect(), b = items[items.length - 1].getBoundingClientRect();
      return Math.max(a.right, b.right) - Math.min(a.left, b.left);
    }
    function fit() {
      var compact = needed() > nav.clientWidth + 0.5;
      if (compact !== nav.classList.contains('navmenu--compact')) {
        nav.classList.toggle('navmenu--compact', compact);
        if (!compact) close();
      }
    }
    if (row) {
      nav.classList.add('navmenu--js');
      fit();
      if ('ResizeObserver' in window) {
        var ro = new ResizeObserver(fit);
        ro.observe(nav);
        Array.prototype.forEach.call(row.children, function (li) { ro.observe(li); });
      }
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
    }

    document.addEventListener('pointerdown', function (e) {
      if (drop.open && !drop.contains(e.target)) close();
    });
    drop.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && drop.open) {
        close();
        var s = drop.querySelector('summary');
        if (s) s.focus();
      }
    });
    drop.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', close); });
    window.addEventListener('pageshow', close);
  });
})();
