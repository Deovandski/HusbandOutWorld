/*
 * Nav menu (reusable component, #155): a site's main menu. A row of links on wide screens; at 640px and narrower one
 * button with the current page's name and a ▾ that drops down every link (44px rows). The switch is CSS only.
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
 * It's a <details>, so the drop-down opens and closes without JavaScript. This script only closes it on Esc (focus goes
 * back to the button), on a press outside it, when one of its links is followed, and when the page comes back from the
 * browser's back/forward cache. Each [data-navmenu] on a page gets its own listeners; nothing listens to scroll or resize.
 */
(function () {
  document.querySelectorAll('[data-navmenu]').forEach(function (nav) {
    var drop = nav.querySelector('.navmenu__drop');
    if (!drop) return;
    function close() { drop.open = false; }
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
